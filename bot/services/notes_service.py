import os
from datetime import datetime

from bot.config import DATA_DIR

NOTES_FILE = os.path.join(DATA_DIR, "notes.txt")


def get_notes() -> list[str]:
    """Read all notes."""
    if not os.path.isfile(NOTES_FILE):
        return []
    with open(NOTES_FILE, "r", encoding="utf-8") as f:
        lines = f.read().strip().split("\n")
    return [l for l in lines if l.strip()]


def add_note(text: str) -> int:
    """Add a timestamped note. Returns total count."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    line = f"[{timestamp}] {text}"
    with open(NOTES_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")
    return len(get_notes())


def clear_notes():
    """Delete all notes."""
    if os.path.isfile(NOTES_FILE):
        os.remove(NOTES_FILE)
