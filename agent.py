import os
import asyncio

from dotenv import load_dotenv
from fastmcp import Client

from langchain_ollama import ChatOllama
from langgraph.graph import StateGraph, END

load_dotenv()

MCP_URL = os.getenv("MCP_URL")
MODEL = os.getenv("OLLAMA_MODEL")

llm = ChatOllama(model=MODEL)


class State(dict):
    pass


async def decide(state):

    prompt = f"""
You are an order assistant.

User: {state["user_input"]}

Available tools:

1. create_order(product, quantity, price)
2. list_orders()

Return ONLY:

create_order
or
list_orders
or
chat
"""

    response = await llm.ainvoke(prompt)

    state["action"] = response.content.strip().lower()

    return state


async def run_tool(state):

    async with Client(MCP_URL) as client:

        if "list" in state["action"]:

            result = await client.call_tool(
                "list_orders",
                {}
            )

            state["result"] = result

        elif "create" in state["action"]:

            prompt = f"""
Extract:

product
quantity
price

from:

{state["user_input"]}

Return JSON only.
"""

            data = await llm.ainvoke(prompt)

            import json

            values = json.loads(data.content)

            result = await client.call_tool(
                "create_order",
                values
            )

            state["result"] = result

    return state


async def chat_response(state):

    reply = await llm.ainvoke(
        state["user_input"]
    )

    state["result"] = reply.content

    return state


def router(state):

    if "create" in state["action"]:
        return "tool"

    if "list" in state["action"]:
        return "tool"

    return "chat"


builder = StateGraph(State)

builder.add_node("decide", decide)
builder.add_node("tool", run_tool)
builder.add_node("chat", chat_response)

builder.set_entry_point("decide")

builder.add_conditional_edges(
    "decide",
    router,
    {
        "tool": "tool",
        "chat": "chat"
    }
)

builder.add_edge("tool", END)
builder.add_edge("chat", END)

graph = builder.compile()