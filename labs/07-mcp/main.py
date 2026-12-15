"""Discover and call a local MCP tool via a Bedrock agent."""

import asyncio
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from labkit.cli import run
from labkit.model import Model, parser, show
from labkit.tools import run_agent, tool


async def lookup(model, order):
    if model.live:
        # Surface configuration errors before opening the asynchronous MCP session.
        _ = model.client
    server = StdioServerParameters(
        command=sys.executable, args=[str(Path(__file__).with_name("server.py"))]
    )
    async with (
        asyncio.timeout(120),
        stdio_client(server) as (reader, writer),
        ClientSession(reader, writer) as session,
    ):
        await session.initialize()
        discovered = await session.list_tools()
        tools = [
            tool(t.name, t.description or t.name, t.inputSchema)
            for t in discovered.tools
            if t.name == "delivery_status"
        ]
        if not tools:
            raise RuntimeError("Missing delivery_status on MCP server")

        async def dispatch(name, args):
            result = await session.call_tool(name, args)
            if result.isError:
                raise ValueError("MCP call failed")
            return result.structuredContent or {
                "text": [c.text for c in result.content if c.type == "text"]
            }

        result = await run_agent(
            model,
            f"Check delivery status for {order}.",
            tools,
            dispatch,
            ("delivery_status", {"order_id": order}),
        )
        return {"discovered": [t.name for t in discovered.tools], **result}


def main() -> None:
    cli = parser(__doc__)
    cli.add_argument("--order", default="ORD-42")
    args = cli.parse_args()
    model = Model(args.live)
    show({"mode": model.mode, **asyncio.run(lookup(model, args.order))})


if __name__ == "__main__":
    run(main)
