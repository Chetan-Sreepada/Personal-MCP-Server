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
                "save_note", {"title": "Resource test", "content": "Hello"}
            )
            note_id = saved.structured_content["id"]

            for uri in ["notes://all", f"notes://{note_id}"]:
                result = await client.read_resource(uri)
                assert "Resource test" in result.contents[0].text
                print("Resource OK:", uri)

            listed = await client.list_prompts()
            names = {p.name for p in listed.prompts}
            assert {"summarize_notes", "research_topic"} <= names

            prompt = await client.get_prompt("research_topic", {"topic": "MCP"})
            assert "MCP" in prompt.messages[0].content.text
            print("Prompts OK")

    print("STAGE 7 PASSED")


if __name__ == "__main__":
    asyncio.run(main())