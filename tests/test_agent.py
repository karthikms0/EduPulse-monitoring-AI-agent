"""Unit and integration tests for EduPulse AI Student Agent."""

import os
import tempfile
import unittest
from edupulse.agent import EduPulseAgent
from edupulse.memory import StudentEpisodicMemory
from edupulse.models import CourseRecord, StudentProfile


class TestEduPulseAgent(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.db = os.path.join(self.tmp.name, "test.db")
        self.mem = StudentEpisodicMemory(db_path=self.db)
        self.agent = EduPulseAgent(memory=self.mem, explore=False)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_low_risk_student_approved(self) -> None:
        s = StudentProfile("S1", "Priya", 5, "CSE", [CourseRecord("CS501", "DBMS", 28, 30, 36, 9, 44, 0)])
        res = self.agent.advise(s, "Check attendance")
        self.assertEqual(res["advisory"]["risk_level"], "LOW")
        self.assertEqual(res["advisory"]["action_taken"], "approve_safe_schedule")

    def test_critical_student_escalated_to_mentor(self) -> None:
        s = StudentProfile("S2", "Rohan", 5, "CSE", [CourseRecord("CS501", "DBMS", 14, 30, 12, 4, 15, 3)])
        res = self.agent.advise(s, "Full audit")
        self.assertEqual(res["advisory"]["risk_level"], "CRITICAL")
        self.assertTrue(res["advisory"]["escalated"])
        self.assertEqual(res["advisory"]["action_taken"], "escalate_to_faculty_mentor")

    def test_q_table_persistence(self) -> None:
        s = StudentProfile("S3", "Arjun", 5, "CSE", [CourseRecord("CS501", "DBMS", 20, 32, 22, 6, 22, 1)])
        self.agent.advise(s, "Attendance recovery")
        q = self.mem.get_full_q_table()
        self.assertGreater(len(q), 0)


if __name__ == "__main__":
    unittest.main()
