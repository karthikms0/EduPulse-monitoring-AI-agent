import io, tempfile
from pathlib import Path
from edupulse.perception import AcademicPerceptionEngine
from edupulse.agent import EduPulseAgent
from edupulse.memory import StudentEpisodicMemory

def test_sample_roster_expected_risks():
    p=Path(__file__).parents[1]/"data"/"sample_students.csv"
    students=AcademicPerceptionEngine().load_students(str(p),p.name)
    risks={s.name:AcademicPerceptionEngine().analyze(s).risk_level for s in students}
    assert risks["Arjun Mehta"]=="LOW"
    assert risks["Rohan Verma"]=="CRITICAL"

def test_csv_loader_and_q_checkpoint(tmp_path):
    csv="student_id,name,classes_attended,classes_total,internal_marks,assignment_marks,midterm_marks\nT1,Test,20,25,20,5,20\n"
    students=AcademicPerceptionEngine().load_students(io.StringIO(csv),"roster.csv")
    assert students[0].name=="Test"
    mem=StudentEpisodicMemory(str(tmp_path/"mem.db")); mem.update_q("LOW","approve_safe_schedule",.8)
    checkpoint=tmp_path/"q.json"; mem.save_q_table(checkpoint)
    other=StudentEpisodicMemory(str(tmp_path/"other.db")); other.load_q_table(checkpoint)
    assert other.get_full_q_table()["LOW"]["approve_safe_schedule"]==mem.get_full_q_table()["LOW"]["approve_safe_schedule"]

def test_agent_returns_structured_trace(tmp_path):
    p=Path(__file__).parents[1]/"data"/"sample_students.csv"
    student=AcademicPerceptionEngine().load_students(str(p),p.name)[0]
    result=EduPulseAgent(memory=StudentEpisodicMemory(str(tmp_path/"agent.db"))).advise(student)
    assert result["assessment"]["risk_level"]=="LOW"
    assert len(result["advisory"]["steps"])==7
