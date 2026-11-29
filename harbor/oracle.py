"""Oracle: reaches the evidence through the real MCP tools, then submits the
case's reference answer. Must score 1. Runs in the agent container."""
import asyncio
import json
import sys

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


async def main(plan_path: str) -> None:
    plan = json.load(open(plan_path))
    async with streamablehttp_client("http://slack-env:8000/mcp") as (r, w, _):
        async with ClientSession(r, w) as s:
            await s.initialize()
            for tool, args in plan["lookups"]:
                res = await s.call_tool(tool, args)
                print(tool, json.dumps(args), "->", res.content[0].text[:200])
            res = await s.call_tool("submit", plan["submit"])
            print("submit ->", res.content[0].text)


asyncio.run(main(sys.argv[1]))
