"""Decision Engine: Q-Learning + Episodic Recall + Academic Safety Guardrail."""

import random
from typing import Dict, List, Tuple
from .memory import StudentEpisodicMemory
from .models import AcademicAssessment
from .tools import ACTIONS


PRIOR_MAP = {
    "LOW": "approve_safe_schedule",
    "MODERATE": "generate_study_and_catchup_plan",
    "HIGH": "issue_attendance_recovery_plan",
    "CRITICAL": "escalate_to_faculty_mentor",
}


class AcademicDecisionEngine:
    def __init__(self, memory: StudentEpisodicMemory, epsilon: float = 0.08, seed: int = 42) -> None:
        self.memory = memory
        self.epsilon = epsilon
        self.rng = random.Random(seed)

    def select_action(
        self, assessment: AcademicAssessment, similar: List[Dict], explore: bool = False
    ) -> Tuple[str, str, Dict[str, float]]:
        state_key = assessment.risk_level

        # Safety Guardrail: CRITICAL risk always escalates to faculty mentor
        if assessment.risk_level == "CRITICAL":
            reason = (
                f"Academic risk score ({assessment.risk_score:.2f}) is CRITICAL. "
                "Safety guardrail requires immediate faculty mentor escalation."
            )
            return "escalate_to_faculty_mentor", reason, {"escalate_to_faculty_mentor": 1.0}

        q_vals = self.memory.get_state_q(state_key, list(ACTIONS.keys()))
        mem_boost: Dict[str, float] = {}
        for c in similar:
            mem_boost[c["action_taken"]] = mem_boost.get(c["action_taken"], 0.0) + 0.25 * c["similarity"] * max(0.0, c["reward"])

        utilities: Dict[str, float] = {}
        for a, meta in ACTIONS.items():
            prior = 0.45 if PRIOR_MAP.get(state_key) == a else 0.0
            utilities[a] = round(prior + q_vals.get(a, 0.0) + mem_boost.get(a, 0.0) - meta["cost"] * 0.35, 4)

        if explore and self.rng.random() < self.epsilon:
            chosen = self.rng.choice(list(ACTIONS.keys()))
            reason = f"Epsilon-greedy exploration selected '{chosen}' for risk level '{state_key}'."
        else:
            chosen = max(utilities, key=utilities.get)
            reason = (
                f"Selected '{chosen}' (utility={utilities[chosen]:.3f}, "
                f"Q={q_vals.get(chosen, 0.0):.3f}) for risk level '{state_key}'."
            )
        return chosen, reason, utilities
