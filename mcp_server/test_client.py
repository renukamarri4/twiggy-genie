import asyncio
import os

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


async def main():
    token = os.getenv("TWIGGY_TEST_TOKEN")

    if not token:
        print("ERROR: TWIGGY_TEST_TOKEN is not set.")
        return

    headers = {"Authorization": f"Bearer {token}"}

    async with streamablehttp_client(
        "http://127.0.0.1:8001/mcp",
        headers=headers,
    ) as (read_stream, write_stream, _):

        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()

            print("\nRegistered MCP tools:")
            result = await session.list_tools()

            for tool in result.tools:
                print(f"- {tool.name}")

            print(f"\nTotal tools registered: {len(result.tools)}")


if __name__ == "__main__":
    asyncio.run(main())