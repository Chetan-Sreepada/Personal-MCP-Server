import asyncio
import os
import tempfile

from mcp import Client

from server import mcp


async def main() -> None:
    with tempfile.TemporaryDirectory() as folder:
        os.environ["NOTES_FILE"] = os.path.join(folder, "notes.json")

        async with Client(mcp) as client:
            saved = await client.call_tool(
                "save_note", {"title": "Test", "content": "Hello MCP"}
            )
            assert not saved.is_error
            note_id = saved.structured_content["id"]
            print("Saved:", note_id)

            listed = await client.call_tool("list_notes", {})
            assert listed.structured_content["count"] == 1

            found = await client.call_tool("read_notes", {"query": "hello"})
            assert found.structured_content["count"] == 1

            empty = await client.call_tool("save_note", {"title": " ", "content": "x"})
            assert empty.is_error

            deleted = await client.call_tool("delete_note", {"note_id": note_id})
            assert not deleted.is_error

            again = await client.call_tool("delete_note", {"note_id": note_id})
            assert again.is_error

    print("STAGE 4 PASSED")


if __name__ == "__main__":
    asyncio.run(main())