import sqlite3
from datetime import datetime
from .config import DB_PATH

def connect():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with connect() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS meetings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            created_at TEXT NOT NULL,
            source_path TEXT,
            transcript TEXT,
            summary TEXT,
            decisions TEXT,
            action_items TEXT,
            language TEXT
        )""")

def save_meeting(title, source_path, transcript, summary, decisions, action_items, language):
    with connect() as con:
        cur = con.execute("""INSERT INTO meetings
        (title, created_at, source_path, transcript, summary, decisions, action_items, language)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (title, datetime.now().isoformat(timespec="seconds"), str(source_path or ""),
         transcript, summary, decisions, action_items, language))
        return cur.lastrowid

def list_meetings():
    with connect() as con:
        return con.execute("SELECT id,title,created_at FROM meetings ORDER BY id DESC").fetchall()

def get_meeting(meeting_id):
    with connect() as con:
        return con.execute("SELECT * FROM meetings WHERE id=?", (meeting_id,)).fetchone()
