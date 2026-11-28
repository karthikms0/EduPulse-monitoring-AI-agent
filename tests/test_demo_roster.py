from pathlib import Path
import pandas as pd
from edupulse.perception import AcademicPerceptionEngine

def test_demo_roster_has_100_unique_students_across_branches():
    path=Path(__file__).parents[1]/"data"/"demo_students_100.csv"
    df=pd.read_csv(path)
    assert len(df)==100
    assert df.student_id.nunique()==100
    assert df.name.nunique()==100
    assert df.department.nunique()==10
    assert df.student_id.str.startswith("DEMO-").all()
    assert len(AcademicPerceptionEngine().load_students(str(path),path.name))==100

def test_demo_roster_does_not_duplicate_original_ids_or_names():
    root=Path(__file__).parents[1]
    original=pd.read_csv(root/"data"/"sample_students.csv")
    demo=pd.read_csv(root/"data"/"demo_students_100.csv")
    assert set(original.student_id).isdisjoint(set(demo.student_id))
    assert set(original.name).isdisjoint(set(demo.name))
