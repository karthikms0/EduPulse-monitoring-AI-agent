"""Academic risk perception, roster ingestion, and trend detection."""
import json
import pandas as pd
from .models import AcademicAssessment, CourseRecord, StudentProfile

class AcademicPerceptionEngine:
    def analyze(self, student: StudentProfile, query: str = "") -> AcademicAssessment:
        q=query.lower()
        if any(w in q for w in ("skip","bunk","miss","leave")): intent="bunk_simulator"
        elif any(w in q for w in ("attendance","75%","shortage","classes")): intent="attendance_check"
        elif any(w in q for w in ("mark","grade","cgpa","pass","score","exam")): intent="marks_projection"
        else: intent="full_audit"
        total_att=sum(c.classes_attended for c in student.courses); total_cls=sum(c.classes_total for c in student.courses)
        overall_att=round(100*total_att/max(1,total_cls),2)
        overall_marks=round(sum(c.current_score_pct for c in student.courses)/max(1,len(student.courses)),2)
        at_risk=[]; max_risk=0.0
        for c in student.courses:
            att_def=max(0,(75-c.attendance_pct)/25); marks_def=max(0,(50-c.current_score_pct)/40)
            risk=min(1,.55*att_def+.40*marks_def+min(.3,c.pending_assignments*.1))
            if c.attendance_pct<75 or c.current_score_pct<45: at_risk.append(c.course_code)
            max_risk=max(max_risk,risk)
        raw=max(max_risk,(75-overall_att)/30 if overall_att<75 else .1)
        score=round(min(1,max(.05,raw)),3)
        level="CRITICAL" if score>=.72 else "HIGH" if score>=.45 else "MODERATE" if score>=.25 else "LOW"
        vec=[round(overall_att/100,3),round(overall_marks/100,3),score,round(len(at_risk)/max(1,len(student.courses)),3)]
        return AcademicAssessment(student.student_id,intent,overall_att,overall_marks,score,level,at_risk,.92 if student.courses else .35,vec)

    def load_students(self, file, filename=None):
        """Load CSV/JSON roster, allowing one row per student/course."""
        name=(filename or getattr(file,"name","" )).lower()
        if name.endswith(".json"):
            raw=json.load(file) if hasattr(file,"read") else json.load(open(file,encoding="utf-8"))
            df=pd.DataFrame(raw if isinstance(raw,list) else raw.get("students",[]))
        else: df=pd.read_csv(file)
        aliases={"id":"student_id","student":"name","student_name":"name","attended":"classes_attended","total":"classes_total","internal":"internal_marks","assignment":"assignment_marks","midterm":"midterm_marks","pending":"pending_assignments"}
        df=df.rename(columns={c:aliases.get(c.lower(),c.lower()) for c in df.columns})
        required={"student_id","name","classes_attended","classes_total","internal_marks","assignment_marks","midterm_marks"}
        missing=required-set(df.columns)
        if missing: raise ValueError("Missing required columns: "+", ".join(sorted(missing)))
        students=[]
        for sid,g in df.groupby("student_id",sort=False):
            courses=[]
            for i,r in g.iterrows():
                courses.append(CourseRecord(str(r.get("course_code",f"COURSE{i+1}")),str(r.get("course_name","Academic Course")),int(r.classes_attended),int(r.classes_total),float(r.internal_marks),float(r.assignment_marks),float(r.midterm_marks),int(r.get("pending_assignments",0) or 0)))
            first=g.iloc[0]
            students.append(StudentProfile(str(sid),str(first["name"]),int(first.get("semester",1)),str(first.get("department","General")),courses))
        return students

    def trend_summary(self, weekly_history):
        if len(weekly_history)<2: return {"attendance_delta":0.0,"marks_delta":0.0,"declining":False}
        a,b=weekly_history[-2:]; da=round(float(b.get("attendance",0))-float(a.get("attendance",0)),2); dm=round(float(b.get("marks",0))-float(a.get("marks",0)),2)
        return {"attendance_delta":da,"marks_delta":dm,"declining":da<=-5 or dm<=-5}
