"""Data models for EduPulse AI Student Academic Agent."""

from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List, Optional
from datetime import datetime


@dataclass
class CourseRecord:
    course_code: str
    course_name: str
    classes_attended: int
    classes_total: int
    internal_marks: float  # out of 40
    assignment_marks: float  # out of 10
    midterm_marks: float  # out of 50 (scaled)
    pending_assignments: int = 0

    @property
    def attendance_pct(self) -> float:
        return round(100.0 * self.classes_attended / max(1, self.classes_total), 2)

    @property
    def current_score_pct(self) -> float:
        # Weighted current standing out of 100 before final exam
        return round(self.internal_marks + self.assignment_marks + self.midterm_marks, 2)

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d["attendance_pct"] = self.attendance_pct
        d["current_score_pct"] = self.current_score_pct
        return d


@dataclass
class StudentProfile:
    student_id: str
    name: str
    semester: int
    department: str
    courses: List[CourseRecord]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "student_id": self.student_id,
            "name": self.name,
            "semester": self.semester,
            "department": self.department,
            "courses": [c.to_dict() for c in self.courses],
        }


@dataclass
class AcademicAssessment:
    student_id: str
    intent: str  # attendance_check, marks_projection, full_audit, bunk_simulator
    overall_attendance_pct: float
    overall_marks_pct: float
    risk_score: float  # 0.0 to 1.0
    risk_level: str  # LOW, MODERATE, HIGH, CRITICAL
    at_risk_courses: List[str]
    confidence: float
    feature_vector: List[float]

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class AgentStep:
    step_number: int
    phase: str
    thought: str
    action: Optional[str] = None
    action_args: Optional[Dict[str, Any]] = None
    observation: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class AdvisoryResult:
    episode_id: str
    timestamp: str
    student_id: str
    student_name: str
    risk_level: str
    risk_score: float
    action_taken: str
    escalated: bool
    reward: float
    recommendations: List[str]
    steps: List[AgentStep] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d["steps"] = [s.to_dict() for s in self.steps]
        return d
