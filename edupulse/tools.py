"""Academic tools, mentor notifications, and export helpers."""
import math, os, smtplib, urllib.request, json
from email.message import EmailMessage
ACTIONS={"approve_safe_schedule":{"cost":.06,"desc":"Student on track; provide safe attendance margin & grade targets"},"generate_study_and_catchup_plan":{"cost":.12,"desc":"Create targeted study & assignment catch-up plan"},"issue_attendance_recovery_plan":{"cost":.14,"desc":"Compute exact consecutive classes needed to reach 75%"},"escalate_to_faculty_mentor":{"cost":.30,"desc":"Alert faculty advisor for CRITICAL attendance/fail risk"}}
class AcademicTools:
 def calculate_attendance_recovery(self,courses):
  out=[]
  for c in courses:
   if c.attendance_pct<75: n=max(1,math.ceil(3*c.classes_total-4*c.classes_attended)); out.append(f"{c.course_code}: {c.attendance_pct:.1f}% (attend next {n} classes consecutively for 75%)")
   else: n=max(0,math.floor((4*c.classes_attended-3*c.classes_total)/3)); out.append(f"{c.course_code}: {c.attendance_pct:.1f}% (safe margin: {n} classes)")
  return " | ".join(out)
 def predict_marks_and_grades(self,courses):
  out=[]
  for c in courses:
   x=c.current_score_pct; grade="A+" if x>=90 else "A" if x>=80 else "B" if x>=70 else "C" if x>=55 else "D" if x>=40 else "F (At Risk)"; out.append(f"{c.course_code}: {x:.1f}/100 ({grade}, pending_hw={c.pending_assignments})")
  return " | ".join(out)
 def execute_advisory(self,action,student,assessment):
  recs=[]
  for c in student.courses:
   if c.attendance_pct<75:
    n=max(1,math.ceil(3*c.classes_total-4*c.classes_attended)); recs.append(f"[{c.course_code}] Attendance is {c.attendance_pct:.1f}% (<75%). Attend the next {n} classes without absence.")
   if c.current_score_pct<50 or c.pending_assignments: recs.append(f"[{c.course_code}] Current marks {c.current_score_pct:.1f}/100 with {c.pending_assignments} pending assignment(s). Prioritize revision + submission this week.")
  if not recs: recs.append(f"All courses meet the 75% attendance rule (avg {assessment.overall_attendance_pct:.1f}%) and passing marks ({assessment.overall_marks_pct:.1f}%).")
  if action=="escalate_to_faculty_mentor": obs=f"CRITICAL academic risk ({assessment.risk_score:.2f}) for {student.name} ({student.student_id}). Mentor alert prepared."; recs.append("Faculty Mentor meeting recommended within 48 hours.")
  elif action=="issue_attendance_recovery_plan": obs=f"Generated attendance recovery schedule for {student.name}."
  elif action=="generate_study_and_catchup_plan": obs=f"Created personalized study & assignment catch-up plan for {student.name}."
  else: obs=f"Approved safe academic standing for {student.name} (Risk={assessment.risk_level})."
  return obs,recs
 def send_webhook(self,message):
  url=os.getenv("EDUPULSE_WEBHOOK_URL")
  if not url: return "Webhook not configured; alert kept in dashboard."
  req=urllib.request.Request(url,data=json.dumps({"text":message}).encode(),headers={"Content-Type":"application/json"})
  with urllib.request.urlopen(req,timeout=8) as r: return f"Webhook delivered (HTTP {r.status})."
 def send_email(self,subject,body):
  host=os.getenv("EDUPULSE_SMTP_HOST"); recipient=os.getenv("EDUPULSE_MENTOR_EMAIL")
  if not host or not recipient: return "Email not configured; alert kept in dashboard."
  msg=EmailMessage(); msg["Subject"]=subject; msg["From"]=os.getenv("EDUPULSE_SMTP_FROM","edupulse@localhost"); msg["To"]=recipient; msg.set_content(body)
  with smtplib.SMTP(host,int(os.getenv("EDUPULSE_SMTP_PORT","587")),timeout=10) as s:
   if os.getenv("EDUPULSE_SMTP_USER"): s.starttls(); s.login(os.getenv("EDUPULSE_SMTP_USER"),os.getenv("EDUPULSE_SMTP_PASSWORD",""))
   s.send_message(msg)
  return "Mentor email sent."
