"""Main EduPulseAgent orchestrating the Perceive -> Act -> Reason -> Verify -> Learn loop."""

import uuid
from datetime import datetime
from typing import Dict, List
from .memory import StudentEpisodicMemory
from .models import AdvisoryResult, AgentStep, StudentProfile
from .perception import AcademicPerceptionEngine
from .planner import AcademicDecisionEngine, PRIOR_MAP
from .tools import ACTIONS, AcademicTools


class EduPulseAgent:
    def __init__(self, memory: StudentEpisodicMemory | None = None, explore: bool = False, q_alpha: float = 0.35, q_gamma: float = 0.0) -> None:
        self.memory = memory or StudentEpisodicMemory()
        self.perception = AcademicPerceptionEngine()
        self.tools = AcademicTools()
        self.planner = AcademicDecisionEngine(self.memory)
        self.explore = explore
        self.q_alpha = q_alpha
        self.q_gamma = q_gamma

    def advise(self, student: StudentProfile, query: str = "") -> Dict:
        assess = self.perception.analyze(student, query)
        steps: List[AgentStep] = []

        # 1. PERCEIVE
        steps.append(
            AgentStep(
                step_number=1,
                phase="PERCEIVE",
                thought=(
                    f"Analyzed {student.name} ({student.student_id}, Sem {student.semester}): "
                    f"Overall Attendance={assess.overall_attendance_pct:.1f}%, Avg Marks={assess.overall_marks_pct:.1f}%, "
                    f"Risk={assess.risk_level} ({assess.risk_score:.2f}), Intent='{assess.intent}'."
                ),
            )
        )

        # 2. ACT (Attendance Recovery Calculator)
        att_obs = self.tools.calculate_attendance_recovery(student.courses)
        steps.append(
            AgentStep(
                step_number=2,
                phase="ACT",
                thought="Computing 75% attendance threshold margins and consecutive classes needed.",
                action="calculate_attendance_recovery",
                action_args={"student_id": student.student_id},
                observation=att_obs,
            )
        )

        # 3. ACT (Marks & Grade Predictor)
        marks_obs = self.tools.predict_marks_and_grades(student.courses)
        steps.append(
            AgentStep(
                step_number=3,
                phase="ACT",
                thought="Evaluating current internal/midterm marks and pending homework impact.",
                action="predict_marks_and_grades",
                action_args={"student_id": student.student_id},
                observation=marks_obs,
            )
        )

        # 4. REASON (Episodic Memory + Planner)
        similar = self.memory.recall_similar(assess.feature_vector, top_k=3)
        chosen, rationale, utilities = self.planner.select_action(assess, similar, explore=self.explore)
        mem_note = (
            f"Recalled {len(similar)} similar student case(s) from episodic memory."
            if similar
            else "No close historical match; using Q-policy + academic priors."
        )
        steps.append(AgentStep(step_number=4, phase="REASON", thought=f"{mem_note} {rationale}"))

        # 5. ACT (Execute Advisory / Alert)
        adv_obs, recs = self.tools.execute_advisory(chosen, student, assess)
        steps.append(
            AgentStep(
                step_number=5,
                phase="ACT",
                thought=f"Executing '{chosen}' for {student.name}.",
                action=chosen,
                action_args={"student_id": student.student_id},
                observation=adv_obs,
            )
        )

        # 6. VERIFY & Reward
        optimal = PRIOR_MAP[assess.risk_level]
        escalated = chosen == "escalate_to_faculty_mentor"
        reward = round(1.0 - ACTIONS[chosen]["cost"], 3) if chosen == optimal else -0.60
        steps.append(
            AgentStep(
                step_number=6,
                phase="VERIFY",
                thought=f"Generated {len(recs)} actionable student recommendation(s) aligned with {assess.risk_level} risk.",
                observation=f"Reward={reward:+.3f}",
            )
        )

        # 7. LEARN
        new_q = self.memory.update_q(assess.risk_level, chosen, reward, alpha=self.q_alpha, gamma=self.q_gamma, next_state=assess.risk_level, actions=list(ACTIONS))
        ep_id = f"EDU-{uuid.uuid4().hex[:6].upper()}"
        steps.append(
            AgentStep(
                step_number=7,
                phase="LEARN",
                thought=f"Updated Q({assess.risk_level}, {chosen}) -> {new_q:.3f} and saved {ep_id} to SQLite.",
            )
        )

        result = AdvisoryResult(
            episode_id=ep_id,
            timestamp=datetime.now().isoformat(timespec="seconds"),
            student_id=student.student_id,
            student_name=student.name,
            risk_level=assess.risk_level,
            risk_score=assess.risk_score,
            action_taken=chosen,
            escalated=escalated,
            reward=reward,
            recommendations=recs,
            steps=steps,
        )
        self.memory.save_advisory(result, assess.feature_vector)

        return {
            "student": student.to_dict(),
            "assessment": assess.to_dict(),
            "utilities": utilities,
            "advisory": result.to_dict(),
        }
