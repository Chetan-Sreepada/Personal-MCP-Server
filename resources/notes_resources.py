import json

from mcp.server import MCPServer

from services import notes_service


def all_notes() -> str:
    """All saved notes as JSON."""
    return json.dumps(notes_service.load_notes(), indent=2, ensure_ascii=False)


def one_note(note_id: str) -> str:
    """A single note by ID."""
    for note in notes_service.load_notes():
        if note["id"] == note_id:
            return json.dumps(note, indent=2, ensure_ascii=False)
    raise ValueError(f"No note found with ID: {note_id}")


def register(mcp: MCPServer) -> None:
    mcp.resource("notes://all", mime_type="application/json")(all_notes)
    mcp.resource("notes://{note_id}", mime_type="application/json")(one_note)