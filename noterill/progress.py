"""Local SQLite learning-progress store (not a hosted/authenticated multi-user backend)."""
from __future__ import annotations

from pathlib import Path
import sqlite3

DEFAULT_DB = Path(__file__).resolve().parents[1] / "data" / "progress.sqlite3"


def init_db(path: Path = DEFAULT_DB) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(path) as con:
        con.execute("""CREATE TABLE IF NOT EXISTS responses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            learner TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            question TEXT NOT NULL,
            topic TEXT NOT NULL,
            selected INTEGER,
            expected INTEGER NOT NULL,
            correct INTEGER NOT NULL
        )""")


def save_result(learner: str, feedback: list[dict], path: Path = DEFAULT_DB) -> None:
    init_db(path)
    learner = learner.strip()[:60] or "demo-student"
    with sqlite3.connect(path) as con:
        con.executemany(
            "INSERT INTO responses (learner, question, topic, selected, expected, correct) VALUES (?, ?, ?, ?, ?, ?)",
            [(learner, q["question"], q["topic"], q["answer"], q["expected"], int(q["correct"])) for q in feedback]
        )


def summary(learner: str, path: Path = DEFAULT_DB) -> dict:
    init_db(path)
    with sqlite3.connect(path) as con:
        count, right = con.execute("SELECT COUNT(*), COALESCE(SUM(correct),0) FROM responses WHERE learner = ?", (learner,)).fetchone()
        rows = con.execute("SELECT topic, COUNT(*), SUM(correct) FROM responses WHERE learner = ? GROUP BY topic ORDER BY topic", (learner,)).fetchall()
    topics = [{"topic": t, "attempted": n, "correct": c, "accuracy": round(100 * c / n, 1)} for t, n, c in rows]
    return {"attempted": count, "correct": right, "accuracy": round(100 * right / count, 1) if count else 0.0, "topics": topics}


def weak_topic(stats: dict) -> str | None:
    if not stats.get("topics"):
        return None
    return min(stats["topics"], key=lambda x: (x["accuracy"], -x["attempted"]))["topic"]


def reset_progress(learner: str, path: Path = DEFAULT_DB) -> None:
    init_db(path)
    with sqlite3.connect(path) as con:
        con.execute("DELETE FROM responses WHERE learner = ?", (learner,))
