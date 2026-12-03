import json
import os
import threading
import uuid
from datetime import datetime
from pathlib import Path

DEFAULT_FILE = Path(__file__).resolve().parent.parent / "data" / "notes.json"
_lock = threading.Lock()


def _path() -> Path:
    return Path(os.getenv("NOTES_FILE") or DEFAULT_FILE)


def load_notes() -> list[dict]:
    path = _path()
    if not path.exists():
        return []
    try:
        notes = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError("Notes file is corrupted") from exc
    if not isinstance(notes, list):
        raise ValueError("Notes file has an invalid format")
    return notes


def _write(notes: list[dict]) -> None:
    path = _path()
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(notes, indent=2, ensure_ascii=False), encoding="utf-8")
    temp.replace(path)  # avoids a half-written notes file


def add_note(title: str, content: str) -> dict:
    with _lock:
        notes = load_notes()
        note = {
            "id": uuid.uuid4().hex[:8],
            "title": title,
            "content": content,
            "created_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        }
        notes.append(note)
        _write(notes)
    return note


def remove_note(note_id: str) -> bool:
    with _lock:
        notes = load_notes()
        remaining = [n for n in notes if n["id"] != note_id]
        if len(remaining) == len(notes):
            return False
        _write(remaining)
    return True