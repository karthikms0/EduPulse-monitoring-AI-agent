"""EduPulse Streamlit dashboard: cohort, simulator, mentor alerts and Q-learning lab."""
from pathlib import Path
import json, os
import pandas as pd
import plotly.express as px
import streamlit as st
from edupulse.agent import EduPulseAgent
from edupulse.memory import StudentEpisodicMemory
from edupulse.models import CourseRecord, StudentProfile
from edupulse.perception import AcademicPerceptionEngine
from edupulse.tools import ACTIONS, AcademicTools

ROOT=Path(__file__).parent; DATA=ROOT/"data"; DATA.mkdir(exist_ok=True)
DB=str(DATA/"edupulse_memory.db"); QPATH=str(DATA/"q_table.json"); ROSTER_PATH=DATA/"student_roster.csv"; DEMO_PATH=DATA/"demo_students_100.csv"
st.set_page_config(page_title="EduPulse | Student Success Intelligence",page_icon="🎓",layout="wide")

THEMES={
 "Light":{"bg":"#f5f7fb","panel":"#ffffff","text":"#182235","muted":"#68758a","accent":"#465fff","border":"#e3e8f1"},
 "Dark":{"bg":"#101827","panel":"#1b2738","text":"#edf3ff","muted":"#a5b3c8","accent":"#8da2ff","border":"#334158"},
 "High contrast":{"bg":"#000000","panel":"#111111","text":"#ffffff","muted":"#e5e5e5","accent":"#ffff00","border":"#ffffff"}}
with st.sidebar:
 st.markdown("# 🎓 EduPulse")
 st.caption("AI-powered academic risk monitoring")
 theme=st.selectbox("Appearance",list(THEMES),index=0)
 t=THEMES[theme]
 st.markdown(f"<style>:root{{--ep-bg:{t['bg']};--ep-panel:{t['panel']};--ep-text:{t['text']};--ep-muted:{t['muted']};--ep-accent:{t['accent']};--ep-border:{t['border']}}} .stApp{{background:var(--ep-bg);color:var(--ep-text)}} [data-testid='stMetric']{{background:var(--ep-panel);border:1px solid var(--ep-border);padding:15px;border-radius:14px}} .ep-card{{background:var(--ep-panel);border:1px solid var(--ep-border);padding:16px;border-radius:14px;margin:7px 0}} .risk{{font-weight:700;padding:4px 10px;border-radius:20px}} .NORMAL,.LOW{{background:#d1fae5;color:#065f46}} .MODERATE{{background:#fef3c7;color:#92400e}} .HIGH{{background:#ffedd5;color:#9a3412}} .CRITICAL{{background:#fee2e2;color:#991b1b}} .muted{{color:var(--ep-muted)}} div[data-testid='stSidebar']{{background:var(--ep-panel)}}</style>",unsafe_allow_html=True)
 st.divider(); st.caption("Navigation")
 page=st.radio("Open view",["Cohort overview","Student simulator","Mentor alerts","Q-learning lab"],label_visibility="collapsed")
 st.divider(); st.caption("EduPulse • Academic support decision aid")

mem=StudentEpisodicMemory(DB); perception=AcademicPerceptionEngine(); tools=AcademicTools()
if os.path.exists(QPATH):
 try: mem.load_q_table(QPATH)
 except Exception: pass

def student_frame(students):
 rows=[]
 for s in students:
  a=perception.analyze(s)
  rows.append({"Student ID":s.student_id,"Name":s.name,"Department":s.department,"Semester":s.semester,"Attendance %":a.overall_attendance_pct,"Average marks":a.overall_marks_pct,"Risk":a.risk_level,"Risk score":a.risk_score,"Courses":len(s.courses)})
 return pd.DataFrame(rows)
def run_agent(s,query="Full academic audit"):
 return EduPulseAgent(memory=mem,explore=False).advise(s,query)
def profile_from_row(row):
 return StudentProfile(str(row.student_id),str(row.name),int(row.semester),str(row.department),[CourseRecord(str(row.course_code),str(row.course_name),int(row.classes_attended),int(row.classes_total),float(row.internal_marks),float(row.assignment_marks),float(row.midterm_marks),int(row.pending_assignments))])

def built_in_students():
 # First launch: combine the original examples with 100 additional, unique demo records.
 if not ROSTER_PATH.exists():
  original=pd.read_csv(DATA/"sample_students.csv")
  demo_df=pd.read_csv(DEMO_PATH) if DEMO_PATH.exists() else pd.DataFrame()
  pd.concat([original,demo_df],ignore_index=True).to_csv(ROSTER_PATH,index=False)
 return perception.load_students(str(ROSTER_PATH),ROSTER_PATH.name)
def save_roster(students):
 rows=[]
 for student in students:
  for course in student.courses:
   rows.append({"student_id":student.student_id,"name":student.name,"semester":student.semester,"department":student.department,
    "course_code":course.course_code,"course_name":course.course_name,"classes_attended":course.classes_attended,"classes_total":course.classes_total,
    "internal_marks":course.internal_marks,"assignment_marks":course.assignment_marks,"midterm_marks":course.midterm_marks,"pending_assignments":course.pending_assignments})
 pd.DataFrame(rows).to_csv(ROSTER_PATH,index=False)
if "students" not in st.session_state: st.session_state.students=built_in_students()
if "alerts" not in st.session_state: st.session_state.alerts={}

st.markdown("<div class='muted'>STUDENT SUCCESS INTELLIGENCE PLATFORM</div>",unsafe_allow_html=True)
st.title({"Cohort overview":"Cohort overview & risk dashboard","Student simulator":"Single student simulator","Mentor alerts":"Critical mentor alert center","Q-learning lab":"Q-learning policy lab"}[page])
st.caption("Monitor academic signals, manage student records, understand support recommendations, and coordinate timely interventions.")

if page=="Cohort overview":
 c1,c2,c3,c4=st.columns(4); df=student_frame(st.session_state.students)
 critical=int((df.Risk=="CRITICAL").sum()) if len(df) else 0
 c1.metric("Total students",len(df)); c2.metric("Average attendance",f"{df['Attendance %'].mean():.1f}%" if len(df) else "—"); c3.metric("Average marks",f"{df['Average marks'].mean():.1f}" if len(df) else "—"); c4.metric("Critical alerts",critical,delta="Needs attention" if critical else "No critical cases")
 st.subheader("Cohort roster")
 f1,f2=st.columns([2,1]); risk_filter=f1.multiselect("Filter by risk",["LOW","MODERATE","HIGH","CRITICAL"],default=["LOW","MODERATE","HIGH","CRITICAL"]); search=f2.text_input("Search student")
 view=df[df.Risk.isin(risk_filter)] if len(df) else df
 if search: view=view[view.Name.str.contains(search,case=False,na=False)]
 st.dataframe(view.sort_values("Risk score",ascending=False),use_container_width=True,hide_index=True)
 if len(df):
  left,right=st.columns(2)
  with left: st.plotly_chart(px.bar(df,x="Name",y="Attendance %",color="Risk",title="Attendance by student",range_y=[0,100]),use_container_width=True)
  with right: st.plotly_chart(px.pie(df,names="Risk",title="Risk distribution"),use_container_width=True)
 st.subheader("Import student roster")
 upload=st.file_uploader("Upload CSV or JSON",type=["csv","json"])
 if upload and st.button("Import and merge cohort",type="primary"):
  try:
   incoming=perception.load_students(upload,upload.name)
   existing={x.student_id:x for x in st.session_state.students}; added=updated=0
   for item in incoming:
    if item.student_id in existing: existing[item.student_id]=item; updated+=1
    else: existing[item.student_id]=item; added+=1
   st.session_state.students=list(existing.values()); save_roster(st.session_state.students)
   st.success(f"Import complete: {added} added, {updated} updated."); st.rerun()
  except Exception as e: st.error(f"Could not import roster: {e}")
 st.download_button("Download current roster CSV",ROSTER_PATH.read_bytes(),"edupulse_student_roster.csv","text/csv")
 if DEMO_PATH.exists(): st.download_button("Download 100-student multi-branch demo CSV",DEMO_PATH.read_bytes(),"edupulse_demo_students_100.csv","text/csv")
 st.divider(); st.subheader("Student management · Create, update and delete")
 with st.expander("➕ Add a new student",expanded=False):
  with st.form("create_student_form"):
   x1,x2,x3=st.columns(3); new_id=x1.text_input("Unique student ID"); new_name=x2.text_input("Full name")
   new_dept=x3.selectbox("Branch / department",["CSE","CSE-AI&ML","CSE-DS","Information Technology","ECE","EEE","Mechanical Engineering","Civil Engineering","Cybersecurity","AI & Data Science","Other"])
   x1,x2,x3=st.columns(3); new_sem=x1.number_input("Semester",1,12,3); new_att=x2.slider("Attendance %",0,100,80); new_marks=x3.slider("Current marks / 100",0,100,65)
   x1,x2=st.columns(2); new_pending=x1.number_input("Pending assignments",0,30,0); new_course=x2.text_input("Course code","GEN101")
   create=st.form_submit_button("Create student",type="primary")
  if create:
   if not new_id.strip() or not new_name.strip(): st.error("Student ID and full name are required.")
   elif any(z.student_id==new_id.strip() for z in st.session_state.students): st.error("That student ID already exists. Choose a unique ID.")
   else:
    total=40; attended=round(total*new_att/100)
    course=CourseRecord(new_course.strip() or "GEN101","General Academic Course",attended,total,new_marks*.4,new_marks*.1,new_marks*.5,int(new_pending))
    st.session_state.students.append(StudentProfile(new_id.strip(),new_name.strip(),int(new_sem),new_dept,[course]))
    save_roster(st.session_state.students); st.success(f"Created {new_name}."); st.rerun()
 with st.expander("✏️ Edit or delete an existing student",expanded=False):
  if not st.session_state.students: st.info("No students available.")
  else:
   student_ids=[z.student_id for z in st.session_state.students]
   selected_id=st.selectbox("Select student",student_ids,format_func=lambda sid: next((f"{z.name} · {sid}" for z in st.session_state.students if z.student_id==sid),sid),key="crud_selected")
   selected=next(z for z in st.session_state.students if z.student_id==selected_id); first_course=selected.courses[0]
   with st.form("edit_student_form"):
    x1,x2,x3=st.columns(3); edit_name=x1.text_input("Full name",selected.name); edit_dept=x2.text_input("Branch / department",selected.department); edit_sem=x3.number_input("Semester",1,12,selected.semester)
    x1,x2,x3=st.columns(3); edit_att=x1.slider("Attendance %",0,100,int(first_course.attendance_pct)); edit_marks=x2.slider("Current marks / 100",0,100,int(first_course.current_score_pct)); edit_pending=x3.number_input("Pending assignments",0,30,first_course.pending_assignments)
    st.caption("The attendance, marks and pending-assignment values below are applied to every course in the selected student record.")
   save=st.form_submit_button("Save student changes",type="primary")
   if save:
    if not edit_name.strip(): st.error("Name cannot be empty.")
    else:
     for course in selected.courses:
      course.classes_total=max(1,course.classes_total); course.classes_attended=round(course.classes_total*edit_att/100)
      course.internal_marks=edit_marks*.4; course.assignment_marks=edit_marks*.1; course.midterm_marks=edit_marks*.5; course.pending_assignments=int(edit_pending)
     selected.name=edit_name.strip(); selected.department=edit_dept.strip(); selected.semester=int(edit_sem)
     save_roster(st.session_state.students); st.success("Student record updated."); st.rerun()
   confirm=st.checkbox("I understand this permanently removes the selected student from the local roster.",key="confirm_delete")
   if st.button("Delete selected student",disabled=not confirm):
    st.session_state.students=[z for z in st.session_state.students if z.student_id!=selected_id]
    save_roster(st.session_state.students); st.success("Student deleted."); st.rerun()
elif page=="Student simulator":
 st.write("Select an enrolled student or create a temporary simulation. EduPulse displays the student record, exception reasons and actionable recommendations; internal agent traces are intentionally hidden.")
 names=[s.name for s in st.session_state.students]; chosen_name=st.selectbox("Load existing student",["New simulation"]+names)
 existing=next((s for s in st.session_state.students if s.name==chosen_name),None)
 use_existing=st.checkbox("Use the selected student record exactly as stored",value=existing is not None,disabled=existing is None)
 with st.form("sim_form"):
  c1,c2,c3=st.columns(3)
  sid=c1.text_input("Student ID",existing.student_id if existing else "SIM-001"); name=c2.text_input("Student name",existing.name if existing else "Demo Student"); dept=c3.text_input("Department",existing.department if existing else "CSE")
  attendance=c1.slider("Attendance %",0,100,int(existing.courses[0].attendance_pct) if existing else 82); marks=c2.slider("Current marks / 100",0,100,int(existing.courses[0].current_score_pct) if existing else 68); pending=c3.number_input("Pending assignments",0,20,int(existing.courses[0].pending_assignments) if existing else 0)
  semester=st.number_input("Semester",1,12,int(existing.semester) if existing else 5); query=st.text_input("Assessment focus or question","Full academic audit")
  with st.expander("Optional multi-week trend comparison"):
   prev_att=st.slider("Previous week attendance %",0,100,max(0,(int(existing.courses[0].attendance_pct) if existing else 82)-2))
   prev_marks=st.slider("Previous week marks",0,100,max(0,(int(existing.courses[0].current_score_pct) if existing else 68)-2))
  submitted=st.form_submit_button("Run EduPulse assessment",type="primary")
 if submitted:
  total=100; attended=round(total*attendance/100); internal=marks*.4; assignment=marks*.1; midterm=marks*.5
  if existing is not None and use_existing: s=existing
  else: s=StudentProfile(sid,name,int(semester),dept,[CourseRecord("COURSE-01","Academic Performance",attended,total,internal,assignment,midterm,int(pending))])
  result=run_agent(s,query); st.session_state.last_result=result; st.session_state.last_student=s
  st.session_state.last_trend={} if (existing is not None and use_existing) else perception.trend_summary([{"attendance":prev_att,"marks":prev_marks},{"attendance":attendance,"marks":marks}])
 if "last_result" in st.session_state:
  result=st.session_state.last_result; s=st.session_state.last_student; assess=result["assessment"]; adv=result["advisory"]
  st.divider(); a,b,c=st.columns(3); a.metric("Attendance",f"{assess['overall_attendance_pct']:.1f}%"); b.metric("Marks",f"{assess['overall_marks_pct']:.1f}/100"); c.metric("Risk",assess["risk_level"],delta=f"Score {assess['risk_score']:.2f}")
  st.markdown(f"<span class='risk {assess['risk_level']}'>{assess['risk_level']}</span>",unsafe_allow_html=True)
  trend=st.session_state.get("last_trend",{})
  if trend:
   st.info(f"Week-over-week change: attendance {trend['attendance_delta']:+.1f} pp, marks {trend['marks_delta']:+.1f}. " + ("Declining trend detected — consider early intervention." if trend['declining'] else "No sharp decline detected."))
  st.subheader("Student profile and course details")
  st.write(f"**{s.name}** · {s.student_id} · {s.department} · Semester {s.semester}")
  course_rows=[{"Course":c.course_name,"Code":c.course_code,"Attendance":f"{c.attendance_pct:.1f}%","Marks":f"{c.current_score_pct:.1f}/100","Pending assignments":c.pending_assignments} for c in s.courses]
  st.dataframe(pd.DataFrame(course_rows),use_container_width=True,hide_index=True)
  st.subheader("Why was this student flagged?")
  reasons=[]
  if assess["overall_attendance_pct"]<75: reasons.append(f"Overall attendance is {assess['overall_attendance_pct']:.1f}%, below the 75% reference threshold.")
  if assess["overall_marks_pct"]<50: reasons.append(f"Average marks are {assess['overall_marks_pct']:.1f}/100, below the 50-point support threshold.")
  if any(c.pending_assignments>0 for c in s.courses): reasons.append(f"There are {sum(c.pending_assignments for c in s.courses)} pending assignments across the listed courses.")
  if assess["at_risk_courses"]: reasons.append("Courses needing review: "+", ".join(assess["at_risk_courses"])+".")
  if reasons:
   for reason in reasons: st.warning(reason)
  else: st.success("No configured attendance, marks or assignment exception was triggered for this profile.")
  st.caption("Exception rules: attendance below 75%, current marks below 50/100, pending assignments, or a risk score elevated by combined indicators. These are demonstration thresholds, not official institutional policy.")
  st.subheader("EduPulse recommendations")
  if assess["risk_level"]=="CRITICAL": st.error("Priority mentor review recommended. Contact the student promptly and verify the underlying records before taking action.")
  elif assess["risk_level"] in ("HIGH","MODERATE"): st.warning("Early intervention recommended. Agree on a short follow-up plan and review progress.")
  else: st.success("Student currently appears on track. Continue routine monitoring and positive reinforcement.")
  for idx,rec in enumerate(adv["recommendations"],1): st.markdown(f"**{idx}.** {rec}")
  with st.expander("Recommendation notes and exceptions"):
   st.write("Recommendations use the supplied attendance, marks and pending-assignment values. Faculty should verify approved leave, timetable changes, data-entry errors, course-specific grading rules and relevant student circumstances before escalation.")
   st.write(f"Suggested intervention: **{adv['action_taken'].replace('_',' ').title()}**")
   st.write(f"Assessment confidence indicator: **{assess['confidence']:.0%}**. This is a data-completeness indicator, not a calibrated probability.")
elif page=="Mentor alerts":
 df=student_frame(st.session_state.students); critical=df[df.Risk=="CRITICAL"] if len(df) else df
 st.metric("Students currently at critical risk",len(critical))
 if critical.empty: st.success("No critical students in the current cohort.")
 for _,r in critical.iterrows():
  s=next(x for x in st.session_state.students if x.student_id==r["Student ID"])
  with st.container(border=True):
   l,rcol=st.columns([3,1]); l.markdown(f"### {r['Name']}  <span class='risk CRITICAL'>CRITICAL</span>",unsafe_allow_html=True); l.write(f"{r['Student ID']} · {r['Department']} · Attendance {r['Attendance %']:.1f}% · Marks {r['Average marks']:.1f}")
   l.warning("Root cause: attendance below the 75% threshold, low academic marks, or pending assignment burden.")
   key=s.student_id
   if key not in st.session_state.alerts: st.session_state.alerts[key]={"status":"Open","notes":""}
   with rcol:
    if st.button("Prepare alert",key="prep"+key):
     out=run_agent(s,"Full academic audit"); st.session_state.alerts[key]["message"]=f"{s.name} ({s.student_id}) is CRITICAL. Action: {out['advisory']['action_taken']}. Recommendations: {'; '.join(out['advisory']['recommendations'])}"
   if "message" in st.session_state.alerts[key]:
    st.text_area("Mentor alert",st.session_state.alerts[key]["message"],key="msg"+key)
    x,y=st.columns(2)
    if x.button("Send webhook",key="web"+key):
     try: st.success(tools.send_webhook(st.session_state.alerts[key]["message"]))
     except Exception as e: st.error(str(e))
    if y.button("Send email",key="mail"+key):
     try: st.success(tools.send_email("EduPulse critical student alert",st.session_state.alerts[key]["message"]))
     except Exception as e: st.error(str(e))
   st.session_state.alerts[key]["notes"]=st.text_area("Intervention notes",st.session_state.alerts[key].get("notes",""),key="notes"+key)
   st.session_state.alerts[key]["status"]=st.selectbox("Alert status",["Open","In progress","Resolved"],index=["Open","In progress","Resolved"].index(st.session_state.alerts[key].get("status","Open")),key="status"+key)
 st.subheader("Recent agent interventions")
 recent=pd.DataFrame(mem.list_recent(30)); st.dataframe(recent,use_container_width=True,hide_index=True) if not recent.empty else st.caption("No agent interventions recorded yet.")

elif page=="Q-learning lab":
 st.write("Train the tabular policy on the cohort examples. Critical-state escalation remains protected by the planner safety guardrail.")
 c1,c2,c3,c4=st.columns(4); episodes=c1.number_input("Episodes",10,2000,200,10); alpha=c2.slider("Learning rate α",.01,1.0,.35); gamma=c3.slider("Discount factor γ",0.0,1.0,.85); epsilon=c4.slider("Exploration ε",0.0,1.0,.12)
 a,b=st.columns(2)
 if a.button("Train agent",type="primary"):
  from edupulse.planner import PRIOR_MAP
  states=["LOW","MODERATE","HIGH","CRITICAL"]; actions=list(ACTIONS); rewards=[]; agent=EduPulseAgent(memory=mem,explore=True,q_alpha=float(alpha),q_gamma=float(gamma)); agent.planner.epsilon=float(epsilon)
  cohort=st.session_state.students or built_in_students()
  progress=st.progress(0); chart=st.empty(); rolling=[]
  for i in range(int(episodes)):
   s=cohort[i%len(cohort)]; result=agent.advise(s,"training audit"); adv=result["advisory"]; state=adv["risk_level"]; action=adv["action_taken"]; reward=adv["reward"]
   rewards.append(reward); rolling.append(sum(rewards[-20:])/len(rewards[-20:]))
   if (i+1)%max(1,int(episodes)//20)==0 or i==int(episodes)-1:
    progress.progress((i+1)/int(episodes)); chart.line_chart(pd.DataFrame({"Episode":range(1,len(rolling)+1),"Mean reward (last 20)":rolling}).set_index("Episode"))
  mem.save_q_table(QPATH); st.success(f"Training complete: {episodes} episodes. Q-table checkpoint saved.")
 if b.button("Reset Q-table"):
  mem.reset_q_table(); Path(QPATH).unlink(missing_ok=True); st.warning("Q-table reset."); st.rerun()
 q=mem.get_full_q_table(); st.subheader("Reward history"); history=pd.DataFrame(mem.list_recent(200))
 if not history.empty: st.plotly_chart(px.line(history.iloc[::-1],y="reward",title="Recorded advisory reward by episode"),use_container_width=True)
 else: st.info("Run training or student assessments to populate reward history.")
 st.subheader("Q-table heatmap")
 all_actions=list(ACTIONS); states=["LOW","MODERATE","HIGH","CRITICAL"]
 matrix=pd.DataFrame([[q.get(s,{}).get(a,0) for a in all_actions] for s in states],index=states,columns=all_actions)
 st.plotly_chart(px.imshow(matrix,text_auto=True,aspect="auto",color_continuous_scale="RdYlGn",title="Learned Q(s, a) values"),use_container_width=True)
 st.dataframe(matrix,use_container_width=True)
 mem.save_q_table(QPATH)

st.divider(); st.caption("EduPulse is a decision-support prototype. Mentor decisions should be reviewed by authorized faculty; configure integrations before sending real notifications.")
