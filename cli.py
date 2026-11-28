"""Rich CLI and benchmark runner for EduPulse AI Student Agent."""

import argparse
import json
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from edupulse.agent import EduPulseAgent
from edupulse.memory import StudentEpisodicMemory
from edupulse.models import CourseRecord, StudentProfile


SAMPLE_STUDENTS = {
    "arjun": StudentProfile(
        "STU-2026-01", "Arjun Mehta", 5, "CSE",
        [
            CourseRecord("CS501", "Database Management Systems", 21, 32, 24.0, 7.0, 26.0, pending_assignments=1),
            CourseRecord("CS502", "Operating Systems", 20, 30, 22.0, 6.0, 21.0, pending_assignments=2),
            CourseRecord("CS503", "Machine Learning", 27, 30, 34.0, 9.0, 41.0, pending_assignments=0),
        ],
    ),
    "priya": StudentProfile(
        "STU-2026-02", "Priya Nair", 5, "CSE",
        [
            CourseRecord("CS501", "Database Management Systems", 29, 32, 36.0, 9.5, 44.0, pending_assignments=0),
            CourseRecord("CS502", "Operating Systems", 28, 30, 35.0, 9.0, 42.0, pending_assignments=0),
            CourseRecord("CS503", "Machine Learning", 28, 30, 37.0, 10.0, 45.0, pending_assignments=0),
        ],
    ),
    "rohan": StudentProfile(
        "STU-2026-03", "Rohan Verma", 5, "CSE",
        [
            CourseRecord("CS501", "Database Management Systems", 16, 32, 14.0, 4.0, 15.0, pending_assignments=3),
            CourseRecord("CS502", "Operating Systems", 17, 30, 16.0, 5.0, 18.0, pending_assignments=2),
            CourseRecord("CS503", "Machine Learning", 19, 30, 18.0, 5.0, 19.0, pending_assignments=2),
        ],
    ),
}

console = Console()


def run_student(key: str, query: str, db_path: str) -> None:
    student = SAMPLE_STUDENTS[key]
    agent = EduPulseAgent(memory=StudentEpisodicMemory(db_path=db_path), explore=False)
    res = agent.advise(student, query)
    adv = res["advisory"]

    table = Table(title=f"Academic Record — {student.name} ({student.student_id})")
    table.add_column("Course", style="bold")
    table.add_column("Attendance", justify="right")
    table.add_column("Marks / 100", justify="right")
    table.add_column("Pending HW", justify="right")
    for c in student.courses:
        att_col = "red" if c.attendance_pct < 75.0 else "green"
        table.add_row(
            f"{c.course_code} ({c.course_name})",
            f"[{att_col}]{c.attendance_pct:.1f}% ({c.classes_attended}/{c.classes_total})[/{att_col}]",
            f"{c.current_score_pct:.1f}",
            str(c.pending_assignments),
        )
    console.print(table)

    console.print("\n[bold magenta]ReAct Agent Reasoning Trace:[/bold magenta]")
    for s in adv["steps"]:
        act = f" -> [cyan]{s['action']}[/cyan]" if s["action"] else ""
        obs = f"\n   [dim]Observation: {s['observation']}[/dim]" if s["observation"] else ""
        console.print(f"  [bold]{s['step_number']}. [{s['phase']}][/bold]{act} {s['thought']}{obs}")

    console.print(
        Panel(
            "\n".join(f"- {r}" for r in adv["recommendations"]),
            title=f"Outcome: {adv['action_taken']} | Risk: {adv['risk_level']} ({adv['risk_score']:.2f}) | Reward: {adv['reward']:+.3f}",
        )
    )


def run_benchmark(episodes: int, db_path: str) -> None:
    mem = StudentEpisodicMemory(db_path=db_path)
    agent = EduPulseAgent(memory=mem, explore=True)
    keys = list(SAMPLE_STUDENTS.keys())
    rewards = []
    for i in range(episodes):
        res = agent.advise(SAMPLE_STUDENTS[keys[i % len(keys)]], "full audit")
        rewards.append(res["advisory"]["reward"])
    console.print(
        Panel.fit(
            json.dumps({"episodes": episodes, "avg_reward": round(sum(rewards) / len(rewards), 4), "q_table": mem.get_full_q_table()}, indent=2),
            title="EduPulse Benchmark",
        )
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="EduPulse AI Student Agent CLI")
    p.add_argument("--student", type=str, default="arjun", choices=list(SAMPLE_STUDENTS.keys()))
    p.add_argument("--query", type=str, default="Check my attendance and marks risk")
    p.add_argument("--benchmark", type=int, default=0)
    p.add_argument("--db", type=str, default="edupulse_memory.db")
    args = p.parse_args()
    if args.benchmark > 0:
        run_benchmark(args.benchmark, args.db)
    else:
        run_student(args.student, args.query, args.db)