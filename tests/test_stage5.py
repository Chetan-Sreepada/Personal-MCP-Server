import asyncio

from mcp import Client

from server import mcp


async def main() -> None:
    async with Client(mcp) as client:
        good = await client.call_tool("get_weather", {"city": "Hyderabad"})
        assert not good.is_error, good.content
        print(good.structured_content)

        for city in ["", "zzzzqqqqxxxx"]:
            bad = await client.call_tool("get_weather", {"city": city})
            assert bad.is_error
            print("Rejected:", repr(city))

    print("STAGE 5 PASSED")


if __name__ == "__main__":
    asyncio.run(main())