import asyncio
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVER = Path(__file__).resolve().parent / "server.py"


async def main() -> None:
    params = StdioServerParameters(command=sys.executable, args=[str(SERVER)])

    async with Client(stdio_client(params)) as client:
        tools = await client.list_tools()
        print("Tools:", [t.name for t in tools.tools])

        resources = await client.list_resources()
        print("Resources:", [str(r.uri) for r in resources.resources])

        prompts = await client.list_prompts()
        print("Prompts:", [p.name for p in prompts.prompts])

        result = await client.call_tool("calculate", {"expression": "6 * 7"})
        assert result.structured_content["result"] == 42
        print("6 * 7 =", result.structured_content["result"])

    print("STAGE 8 CLIENT PASSED")


if __name__ == "__main__":
    asyncio.run(main())