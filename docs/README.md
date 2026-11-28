# EduPulse — AI-Powered Student Success & Academic Risk Monitoring

> **Project documentation** · Python + Streamlit · Academic decision-support prototype

EduPulse is an academic-support application that brings student attendance, assessment marks and pending assignments into one place. It evaluates academic risk, explains the signals behind its assessment, recommends a next step and records the agent's decision history. A Streamlit dashboard is provided alongside the original command-line interface (CLI).

**Project status:** functional prototype / demonstration build. It is suitable for local evaluation, coursework demonstrations and further development. It is **not yet a production-ready student information system**. Read [Limitations and responsible use](#limitations-and-responsible-use) before using real student records.

---

## 1. Project objective

The objective of EduPulse is to demonstrate how an intelligent software agent can help academic teams identify students who may need timely support.

The application aims to:

1. Consolidate attendance, marks and pending-assignment information for a student or cohort.
2. Calculate an academic risk score and assign a risk category.
3. Explain its assessment through a seven-step agent trace.
4. Recommend practical actions such as a study/catch-up plan, attendance recovery plan or faculty-mentor escalation.
5. Keep an episodic record of previous advisories and update a tabular Q-learning policy.
6. Give users a dashboard and a CLI so the same core agent can be explored in two ways.

The goal is early support, not punishment or automated academic decisions.

## 2. Why we built EduPulse

Academic warning signs can be spread across attendance registers, internal assessments and assignment records. When these signals are reviewed separately, a student who needs help may not be noticed early enough. EduPulse was built as a practical prototype to bring those signals together, make the reasoning visible and help a mentor decide what to review next.

The project also provides a learning example for students studying Python, data handling, software engineering, intelligent agents, rule-based reasoning, basic reinforcement learning and dashboard development.

## 3. Intended users and expertise

### Intended users

- **Faculty mentors / academic advisors:** review flagged students and use the recommendations as prompts for a conversation.
- **Course instructors:** inspect course-level attendance and marks patterns.
- **Academic coordinators:** review a cohort and identify cases that may need follow-up.
- **Students (future extension):** understand their own academic signals and suggested study actions, subject to institution policy and access controls.
- **Developers and students:** study the agent workflow, Q-table updates, persistence and UI integration.

### Expertise useful to build and maintain it

- Python programming and object-oriented programming.
- Data handling with CSV/JSON and pandas.
- Streamlit application development and basic UI design.
- Relational database fundamentals and SQL.
- Software testing with pytest and version control with Git.
- Basic understanding of reinforcement learning, reward design and evaluation.
- For deployment: Linux/server administration, networking, HTTPS, secrets management, backups and application monitoring.
- For institutional use: academic policy knowledge, student safeguarding, privacy/data-protection practices and human review.

EduPulse does not replace the judgement of qualified faculty, counsellors or institutional administrators.

## 4. Technology stack

| Layer | Technology | Purpose |
|---|---|---|
| Language | Python 3.10+ (recommended) | Agent, data processing and application logic |
| Web UI | Streamlit | Interactive four-view dashboard |
| Data processing | pandas, NumPy | Roster ingestion and tabular analysis (NumPy is available as a dependency) |
| Visualisation | Plotly | Cohort charts, reward history and Q-table heatmap |
| Persistence | SQLite (`sqlite3`, Python standard library) | Advisory history and Q-table values |
| Agent logic | Custom Python modules | Perception, episodic memory, planning and tool execution |
| Learning | Tabular Q-learning | Update action values by risk state and reward |
| CLI | Rich + argparse | Terminal interface and benchmark runner |
| Testing | pytest + unittest-compatible tests | Regression and integration checks |
| Styling | Streamlit configuration + CSS | Base theme and dashboard styling |

There is no external LLM API or trained neural-network model in this repository. The current risk assessment uses explicit academic heuristics; the planner combines academic priors, stored Q-values and similar historical cases. Q-learning here is a small tabular policy demonstration, not proof of predictive accuracy.

## 5. Implementation overview

### 5.1 Dashboard views

1. **Cohort overview:** KPI metrics, a filterable student roster, attendance/risk charts, CSV/JSON upload and CSV export.
2. **Student simulator:** edit one student's academic inputs, run the agent and inspect its seven-step trace and recommendations. A two-observation week-over-week comparison is available in this view.
3. **Mentor alerts:** list students currently classified as critical, prepare an alert, enter intervention notes, change the alert status and optionally send a webhook or SMTP email.
4. **Q-learning lab:** configure episodes, learning rate (α), discount factor (γ) and exploration (ε); train/reset the policy; inspect reward history and the Q-table heatmap.

### 5.2 Agent pipeline

The core agent in `edupulse/agent.py` follows this sequence:

1. **Perceive** — analyse attendance, marks, assignments and query intent.
2. **Act** — calculate attendance recovery guidance.
3. **Act** — estimate current marks/grade bands and identify pending work.
4. **Reason** — retrieve similar episodes and ask the planner to select an action.
5. **Act** — generate the advisory and recommended interventions.
6. **Verify** — assign a reward based on whether the chosen action matches the configured risk-level prior.
7. **Learn** — update the Q-value and save the advisory episode.

The planner has a safety guardrail: a `CRITICAL` assessment is escalated to the faculty-mentor action rather than allowing Q-learning exploration to select a different action.

### 5.3 Data ingestion and storage

- The sample roster is `data/sample_students.csv`.
- The roster loader accepts CSV and JSON. Use one row per student/course; rows with the same `student_id` are grouped into one student profile.
- Required roster fields: `student_id`, `name`, `classes_attended`, `classes_total`, `internal_marks`, `assignment_marks`, `midterm_marks`.
- Optional fields: `semester`, `department`, `course_code`, `course_name`, `pending_assignments`.
- Dashboard SQLite history is stored at `data/edupulse_memory.db` and the Q-policy checkpoint at `data/q_table.json`.
- The CLI defaults to `edupulse_memory.db` in the current working directory; pass `--db` to select a different database file.

### 5.4 Notifications

Webhook and SMTP delivery are optional. They require environment variables; otherwise the app keeps the prepared message in the dashboard and reports that delivery is not configured. See `.env.example` and [Notifications](#optional-notifications).

---

## 6. Repository structure

```text
EduPulse/
├── app.py                       # Streamlit dashboard
├── cli.py                       # Original CLI and benchmark runner
├── requirements.txt             # Python dependencies
├── README.md                    # Repository entry-point documentation
├── .env.example                 # Optional notification configuration template
├── .streamlit/config.toml        # Streamlit base theme
├── assets/styles.css            # CSS styling helpers
├── data/
│   ├── sample_students.csv      # Demonstration cohort
│   └── q_table.json             # Q-policy checkpoint
├── edupulse/
│   ├── models.py                # Student, course, assessment and agent-step models
│   ├── perception.py            # Risk analysis, CSV/JSON loading and trend helper
│   ├── memory.py                # SQLite history and Q-table persistence
│   ├── planner.py               # Action selection and critical-risk guardrail
│   ├── tools.py                 # Academic calculations and notifications
│   └── agent.py                 # Seven-step agent orchestration
├── tests/
│   ├── test_agent.py            # Core agent regression tests
│   └── test_ui_integration.py   # Roster, persistence and structured trace tests
├── screenshots/                 # Original project demonstration images
└── docs/
    ├── README.md                # This documentation
    └── screenshots/             # Curated screenshot gallery
```

---

## 7. Screenshots and observations

The images below are the demonstration screenshots supplied with the project repository and copied into this documentation folder. They illustrate the agent's academic scenarios and reasoning panels. They are **not newly captured screenshots of every current Streamlit page**; capture fresh screenshots from your running local dashboard before presenting it as a complete UI walkthrough.

### 7.1 Student attendance and marks assessment

![EduPulse student attendance and marks assessment](screenshots/01-student-attendance-and-marks.png)

**Observation:** the example shows an editable course-wise attendance and marks table, attendance recovery guidance, pending-assignment reminders, a seven-step reasoning trace and the learned policy/history panel. The shown Arjun scenario is an example record, not a live student record.

### 7.2 Critical student and mentor escalation

![EduPulse critical mentor alert](screenshots/02-critical-mentor-alert.png)

**Observation:** the example shows a student with low attendance and marks, course-level recommendations and a faculty-mentor escalation. The critical state is protected by a planner guardrail in the current code.

### 7.3 Q-learning and advisory history

![EduPulse Q-learning policy history](screenshots/03-q-learning-policy-history.png)

**Observation:** the example displays repeated advisory records and a Q-policy section. The dashboard's Q-learning page also provides training controls, reward history and a heatmap of state/action values.

---

## 8. Setup and run instructions

### A. Beginner guide — starting from a downloaded ZIP

This path assumes you are new to Python projects and have downloaded `EduPulse_Enhanced.zip`.

1. **Extract the ZIP.** Open the extracted EduPulse folder in VS Code (or another editor).
2. **Open a terminal in that folder.** Confirm that `app.py`, `cli.py`, `requirements.txt`, `edupulse/` and `tests/` are visible.
3. **Check Python.** Install Python 3.10 or newer, then run:

   ```bash
   python --version
   ```

4. **Create a virtual environment:**

   ```bash
   python -m venv .venv
   ```

5. **Activate it:**

   macOS / Linux:

   ```bash
   source .venv/bin/activate
   ```

   Windows PowerShell:

   ```powershell
   .venv\Scripts\Activate.ps1
   ```

   Windows Command Prompt:

   ```bat
   .venv\Scripts\activate.bat
   ```

6. **Install project packages:**

   ```bash
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
   ```

7. **Run the tests:**

   ```bash
   python -m pytest -q
   ```

8. **Start the dashboard:**

   ```bash
   streamlit run app.py
   ```

   Streamlit prints a local URL (normally `http://localhost:8501`). Open that URL in your browser.

9. **Optional — run the CLI:**

   ```bash
   python cli.py --student arjun
   ```

### B. Pro guide — folder already downloaded and dependencies installed

If the project folder is already on your machine and your Python environment is ready:

```bash
cd path/to/EduPulse
# Activate your existing environment if required
python -m pip install -r requirements.txt
python -m pytest -q
streamlit run app.py
```

CLI examples:

```bash
python cli.py
python cli.py --student rohan
python cli.py --student priya --query "Check my attendance and marks risk"
python cli.py --benchmark 100
python cli.py --student rohan --db data/edupulse_memory.db
```

Useful development commands:

```bash
python -m compileall -q app.py cli.py edupulse tests
python -m pytest -q
```

### C. Optional notifications

Copy `.env.example` to `.env` and fill only the values for the integration you intend to use. The application currently reads environment variables; it does not automatically load `.env` by itself. In a local terminal, export the variables before starting Streamlit, or use a secrets manager/process manager on a server.

Webhook:

```bash
export EDUPULSE_WEBHOOK_URL="https://your-approved-webhook-url"
```

SMTP example (replace with your provider's values):

```bash
export EDUPULSE_SMTP_HOST="smtp.example.com"
export EDUPULSE_SMTP_PORT="587"
export EDUPULSE_SMTP_USER="your-user"
export EDUPULSE_SMTP_PASSWORD="your-app-password"
export EDUPULSE_SMTP_FROM="edupulse@example.com"
export EDUPULSE_MENTOR_EMAIL="mentor@example.com"
```

Do not commit `.env`, passwords, tokens, student records or production database files to Git.

---

## 9. Testing and verification

Run tests from the repository root:

```bash
python -m pytest -q
```

**Verification performed while preparing this documentation:** `python -m pytest -q` completed successfully with **6 tests passed** in the available environment. The tests cover low-risk approval, critical-risk escalation, Q-table updates, sample-roster risk classification, CSV loading/Q-table checkpoint round-trip and the structured seven-step agent trace.

The plain `pytest -q` launcher in the documentation build environment did not put the repository root on the import path and failed collection with `ModuleNotFoundError: edupulse`; using `python -m pytest -q` from the project root passed. Use the latter command for the documented test workflow.

A passing unit/integration suite does not prove production readiness. Before a real institutional pilot, add tests for malformed/large uploads, permissions, notification failure paths, database migrations/backups, concurrent users, browser interaction, accessibility and deployment health checks.

---

## 10. Observations from the current build

- The dashboard and CLI share the `edupulse` agent modules, so the agent workflow is not implemented separately in each interface.
- The sample cohort includes Arjun Mehta, Priya Nair and Rohan Verma to demonstrate different academic-risk conditions.
- The seven-step trace makes the agent's inputs, tool observations, selected action, reward and learning update inspectable.
- A critical-risk guardrail forces faculty-mentor escalation, even when exploration is enabled.
- Q-values and advisory history are persisted in SQLite; the dashboard also reads/writes a JSON Q-table checkpoint.
- The cohort upload updates Streamlit session state. The current code does not save an uploaded roster as a durable student master database.
- Mentor alert notes and status are currently stored in Streamlit session state. They are not durable across sessions/restarts.
- Trend comparison currently uses the previous-week and current-week values entered in the simulator. A complete dated multi-week student history pipeline is not yet present.
- The current risk score is a heuristic decision-support score. It has not been validated as a statistically calibrated predictor of academic failure.

---

## 11. Limitations and responsible use

1. **Human review is mandatory.** Never use the risk label or recommendation as the sole basis for grades, disciplinary action, scholarship decisions, progression or access to services.
2. **Check data quality.** Incorrect attendance or marks can produce misleading results. Verify source records before acting.
3. **Protect student privacy.** Use synthetic data for demos. Before using real student data, obtain institutional approval, define lawful purpose and retention, restrict access, encrypt data in transit/at rest and provide appropriate notices.
4. **No authentication/role-based access is implemented in this repository.** Do not expose the current dashboard publicly with real student records.
5. **No production deployment hardening is included.** HTTPS termination, reverse proxy, process supervision, rate limiting, monitoring, backups, restore drills and incident response need to be configured separately.
6. **Learning is not evidence of effectiveness.** Q-values are updated using a reward based on the configured prior action. This is a demonstration policy; it does not learn from verified long-term student outcomes in the current project.
7. **Notification integrations require secure configuration and testing.** Confirm recipients, consent, delivery behaviour and failure handling before enabling real alerts.

---

## 12. Contributions

Contributions are welcome from developers, educators, UI designers, testers and academic-domain reviewers.

### Good first contributions

- Improve dashboard layout, mobile responsiveness and accessibility.
- Add tests for JSON edge cases, invalid values, empty rosters and duplicate course rows.
- Add durable storage for student profiles, alert notes and intervention status.
- Implement dated multi-week trend history and trend visualisations.
- Add role-based access control and institution/department data boundaries.
- Add report exports and clearer audit logs.
- Evaluate risk thresholds with approved, de-identified historical data and document limitations.
- Improve setup instructions, screenshots and deployment examples.

### Contribution workflow

1. Open an issue describing the bug, feature or documentation improvement.
2. Fork the repository and create a focused branch:

   ```bash
   git checkout -b feature/short-description
   ```

3. Keep changes small and explain the reason for the change.
4. Add or update tests for behaviour changes.
5. Run verification before submitting:

   ```bash
   python -m compileall -q app.py cli.py edupulse tests
   python -m pytest -q
   ```

6. Submit a pull request with a summary, screenshots for UI changes, test output and any migration/configuration notes.
7. Never include credentials, real student data, database files or private institutional information in a commit.

### Contribution standards

- Follow readable Python conventions and use clear names/docstrings.
- Keep business logic in `edupulse/` rather than duplicating it in UI callbacks.
- Validate uploaded data and show actionable error messages.
- Preserve CLI compatibility unless a change is explicitly approved.
- Keep secrets in environment variables or a secret manager.
- Document assumptions, risk-threshold changes and any impact on student-facing outcomes.

---

## 13. Roadmap

- [ ] Persistent student/course master data in a production database.
- [ ] Durable mentor alerts, intervention notes and status history.
- [ ] Authentication, roles and institution-level tenant isolation.
- [ ] Complete multi-week trend storage and evaluation.
- [ ] Data import validation, audit logs and downloadable intervention reports.
- [ ] Expanded automated UI, security, performance and accessibility tests.
- [ ] Containerised deployment, HTTPS/reverse proxy, monitoring, backups and rollback.
- [ ] Evaluation of risk thresholds and policy rewards with expert-reviewed, privacy-safe data.

---

## 14. Project disclaimer

EduPulse is an educational software prototype for academic-support decision assistance. It is not a validated clinical, psychological or academic prediction system. Outputs are estimates based on supplied data and configured rules. Qualified institutional staff must review all critical cases and decide what support, if any, is appropriate.


## Latest roster and simulator enhancements

The current application includes 100 additional synthetic demo students across 10 branches in `data/demo_students_100.csv`. Every demo row has a unique student ID and name and is separate from the original sample roster. On first run, the app initializes `data/student_roster.csv` with the original examples plus these 100 demo records.

The Cohort Overview page includes student Create, Read, Update and Delete controls, CSV/JSON merge import, and CSV downloads. The Student Simulator now shows student/course details, threshold explanations, exception reasons and recommendations; the internal agent pipeline is hidden. For existing students, select the student and keep “Use the selected student record exactly as stored” enabled to assess their actual course records.

**Demo-data notice:** all 100 added student profiles are synthetic and intended only for demonstration and testing. They are not real student records.
