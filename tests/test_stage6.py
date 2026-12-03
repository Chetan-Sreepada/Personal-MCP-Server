import asyncio

from mcp import Client

from server import mcp


async def main() -> None:
    async with Client(mcp) as client:
        tools = await client.list_tools()
        assert len(tools.tools) == 8

        good = await client.call_tool(
            "search_web", {"query": "Model Context Protocol Python SDK"}
        )
        assert not good.is_error, good.content
        print(good.structured_content["results"])

        bad = await client.call_tool("search_web", {"query": ""})
        assert bad.is_error

    print("STAGE 6 PASSED")


if __name__ == "__main__":
    asyncio.run(main())