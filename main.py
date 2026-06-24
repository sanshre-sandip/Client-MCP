import asyncio
import os

from dotenv import load_dotenv
from fastmcp import Client

load_dotenv()

URL = os.getenv("MCP_URL")

if not URL:
    raise ValueError("MCP_URL not found in .env")


async def main():
    async with Client(URL) as client:

        tools = await client.list_tools()
        print("TOOLS:", tools)

        result = await client.call_tool("list_orders", {})
        print("RESULT:", result)

        created = await client.call_tool(
            "create_order",
            {
                "product": "Phone",
                "quantity": 2,
                "price": 500,
            },
        )

        print("CREATED:", created)


if __name__ == "__main__":
    asyncio.run(main())