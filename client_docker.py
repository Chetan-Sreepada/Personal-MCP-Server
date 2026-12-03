import asyncio
from pathlib import Path

from mcp import Client, StdioServerParameters
from mcp.client.stdio import stdio_client

ENV_FILE = Path(__file__).resolve().parent / ".env"


async def main() -> None:
    params = StdioServerParameters(
        command="docker",
        args=["run", "-i", "--rm", "--env-file", str(ENV_FILE),
              "-v", "mcp-notes:/app/data", "personal-mcp-server"],
    )
    async with Client(stdio_client(params)) as client:
        tools = await client.list_tools()
        assert len(tools.tools) == 8

        for name, args in [
            ("calculate", {"expression": "6 * 7"}),
            ("list_notes", {}),
            ("get_weather", {"city": "Hyderabad"}),
            ("search_web", {"query": "Model Context Protocol"}),
        ]:
            result = await client.call_tool(name, args)
            assert not result.is_error, result.content
            print("OK:", name)

    print("DOCKER TEST PASSED")


if __name__ == "__main__":
    asyncio.run(main())