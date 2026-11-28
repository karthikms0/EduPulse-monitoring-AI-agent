# EduPulse — AI-Powered Student Success Dashboard

EduPulse is a Python academic-support prototype that brings attendance, marks and pending assignments together to assess academic risk, explain agent decisions and recommend student-support actions. It includes a Streamlit dashboard and retains the original Rich-based CLI.

## Quick start

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest -q
streamlit run app.py
```

CLI examples:

```bash
python cli.py --student arjun
python cli.py --student rohan
python cli.py --benchmark 100
```

## Documentation

See **[docs/README.md](docs/README.md)** for the full project objective, vision, technology stack, architecture, implementation observations, screenshot gallery, beginner/pro setup instructions, testing results, limitations, contribution guide and roadmap.

## Main features

- Cohort overview with KPI cards, risk filters, charts and CSV/JSON upload.
- Single-student simulator with a seven-step agent reasoning trace.
- Critical mentor alert center with optional webhook/SMTP delivery.
- Q-learning lab with training controls, reward history and Q-table heatmap.
- Light, dark and high-contrast themes.
- SQLite episodic memory and Q-table checkpoint persistence.

## Important status note

This is a functional prototype, not a production-ready student information system. Authentication, role-based access, durable student master records, durable alert workflow, full multi-week history and deployment hardening are not implemented. Do not expose it publicly with real student data until those controls are added and reviewed.


## Student roster management and 100-record demo dataset

On first launch, EduPulse initializes `data/student_roster.csv` from the original sample roster plus `data/demo_students_100.csv`, which contains 100 additional synthetic, unique student records across 10 branches. These are fictional demo records, not real student data. The cohort page provides a separate download for the 100-row demo CSV.

### CRUD operations
- **Create:** Cohort Overview → Student management → Add a new student. Student IDs must be unique.
- **Read:** Cohort table, search/filter, student simulator and mentor alert view.
- **Update:** Select an existing student under Edit or delete. Updating attendance/marks applies the entered summary values to that student's courses.
- **Delete:** Confirm the deletion checkbox and delete the selected student. This updates the local CSV roster.
- **Import:** CSV/JSON imports merge by student ID; matching IDs are updated and new IDs are added.

### Student simulator
The simulator focuses on student/course details, risk explanations, exception indicators and recommendations. Internal agent pipeline traces are hidden. Exception thresholds are demonstration rules and should be aligned with institutional policy before operational use.

### Demo CSV columns
`student_id`, `name`, `semester`, `department`, `course_code`, `course_name`, `classes_attended`, `classes_total`, `internal_marks`, `assignment_marks`, `midterm_marks`, `pending_assignments`. Each row represents one different student.
