from pathlib import Path
import os

APP_NAME = "MeetingMate AI"
DATA_DIR = Path.home() / ".meetingmate_ai"
RECORDINGS_DIR = DATA_DIR / "recordings"
REPORTS_DIR = DATA_DIR / "reports"
DB_PATH = DATA_DIR / "meetingmate.sqlite3"

for folder in (DATA_DIR, RECORDINGS_DIR, REPORTS_DIR):
    folder.mkdir(parents=True, exist_ok=True)

# Optional: set OPENAI_API_KEY in your environment for enhanced summaries and chat.
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
WHISPER_MODEL = os.getenv("MEETINGMATE_WHISPER_MODEL", "small")
