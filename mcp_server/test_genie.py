
import asyncio
import os

from app.services.genie_agent import GenieAgent


async def main():

    token = os.getenv("TWIGGY_TEST_TOKEN")

    if not token:
        print("ERROR: TWIGGY_TEST_TOKEN is not set.")
        return

    agent = GenieAgent()

    print("\nTesting Twiggy Genie AI Agent...")
    print("User request: Find vegetarian restaurants in Bengaluru.")

    try:
        response = await agent.chat(
            message="Find vegetarian restaurants in Bengaluru. Show me some options.",
            token=token,
            history=[]
        )

        print("\nTwiggy Genie response:")
        print(response)

        print("\nGemini + MCP integration test completed!")

    except Exception as error:
        print("\nTest failed:")
        print(str(error))


if __name__ == "__main__":
    asyncio.run(main())
