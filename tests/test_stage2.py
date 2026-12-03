import asyncio

from mcp import Client

from server import mcp


async def main() -> None:
    async with Client(mcp) as client:
        listed = await client.list_tools()
        names = [tool.name for tool in listed.tools]
        assert "get_current_datetime" in names

        good = await client.call_tool(
            "get_current_datetime", {"timezone": "Asia/Kolkata"}
        )
        assert not good.is_error
        print("Valid call:", good.structured_content)

        bad = await client.call_tool(
            "get_current_datetime", {"timezone": "Mars/Base"}
        )
        assert bad.is_error
        print("Invalid timezone rejected")

    print("STAGE 2 PASSED")


if __name__ == "__main__":
    asyncio.run(main())