import logging
from typing import Any

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from services import notes_service

logger = logging.getLogger(__name__)


def _load() -> list[dict]:
    try:
        return notes_service.load_notes()
    except (OSError, ValueError) as exc:
        logger.error("Could not load notes: %s", exc)
        raise ToolError(str(exc)) from exc


def save_note(title: str, content: str) -> dict[str, Any]:
    """Save a new note."""
    title, content = title.strip(), content.strip()
    if not title or len(title) > 100:
        raise ToolError("Title must be 1 to 100 characters")
    if not content or len(content) > 5000:
        raise ToolError("Content must be 1 to 5000 characters")
    try:
        return notes_service.add_note(title, content)
    except (OSError, ValueError) as exc:
        logger.error("Could not save note: %s", exc)
        raise ToolError(str(exc)) from exc


def read_notes(query: str = "") -> dict[str, Any]:
    """Read full notes, optionally filtered by text in the title or content."""
    text = query.strip().lower()
    notes = [
        n for n in _load()
        if text in n["title"].lower() or text in n["content"].lower()
    ]
    return {"count": len(notes), "notes": notes}


def list_notes() -> dict[str, Any]:
    """List the ID and title of every saved note."""
    notes = [{"id": n["id"], "title": n["title"]} for n in _load()]
    return {"count": len(notes), "notes": notes}


def delete_note(note_id: str) -> dict[str, str]:
    """Delete a note using its ID."""
    try:
        removed = notes_service.remove_note(note_id.strip())
    except (OSError, ValueError) as exc:
        logger.error("Could not delete note: %s", exc)
        raise ToolError(str(exc)) from exc
    if not removed:
        raise ToolError(f"No note found with ID: {note_id}")
    return {"deleted_id": note_id.strip()}


def register(mcp: MCPServer) -> None:
    for tool in (save_note, read_notes, list_notes, delete_note):
        mcp.tool()(tool)