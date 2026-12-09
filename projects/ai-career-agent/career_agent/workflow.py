import os
import sqlite3
from datetime import datetime

DB_PATH = os.getenv("CAREER_AGENT_DB", "career_agent.db")

def connect():
    db = sqlite3.connect(DB_PATH)
    db.execute("""CREATE TABLE IF NOT EXISTS applications (
        id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, company TEXT,
        location TEXT, url TEXT, match_score REAL, cover_letter TEXT,
        status TEXT DEFAULT 'Needs review', created_at TEXT
    )""")
    db.commit()
    return db

def add_application(job: dict, score: float, cover_letter: str) -> None:
    with connect() as db:
        db.execute("""INSERT INTO applications
            (title, company, location, url, match_score, cover_letter, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (job.get("title"), job.get("company"), job.get("location"), job.get("url"),
             score, cover_letter, "Needs review", datetime.utcnow().isoformat()))

def list_applications():
    with connect() as db:
        return db.execute("""SELECT id, title, company, location, url, match_score,
            status, created_at FROM applications ORDER BY id DESC""").fetchall()

def update_status(application_id: int, status: str):
    allowed = {"Needs review", "Approved", "Submitted manually", "Interview", "Rejected", "Withdrawn"}
    if status not in allowed:
        raise ValueError("Unsupported application status")
    with connect() as db:
        db.execute("UPDATE applications SET status=? WHERE id=?", (status, application_id))

def get_cover_letter(application_id: int):
    with connect() as db:
        row = db.execute("SELECT cover_letter FROM applications WHERE id=?", (application_id,)).fetchone()
        return row[0] if row else ""
