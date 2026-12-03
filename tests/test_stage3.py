import asyncio

from mcp import Client

from server import mcp


async def main() -> None:
    async with Client(mcp) as client:
        for expression, expected in [
            ("(2 + 3) * 4", 20),
            ("10 / 4", 2.5),
            ("-2 ** 3", -8),
        ]:
            result = await client.call_tool("calculate", {"expression": expression})
            assert not result.is_error
            assert result.structured_content["result"] == expected
            print("OK:", expression, "=", expected)

        for expression in ["1/0", "__import__('os')", "9**999999", "2 +", ""]:
            result = await client.call_tool("calculate", {"expression": expression})
            assert result.is_error
            print("Rejected:", repr(expression))

    print("STAGE 3 PASSED")


if __name__ == "__main__":
    asyncio.run(main())