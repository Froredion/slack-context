"""Print the account's rate-limit windows (five_hour / seven_day utilization).

Sends one tiny Haiku message with the same credentials Harbor uses
(run it as `uv run python tools/usage_probe.py`, with CLAUDE_CODE_OAUTH_TOKEN set) and prints the
rate_limit_event the CLI emits. Prints JSON: {"windows": {...}, "status": ...}.
"""
import asyncio
import json
import tempfile

from claude_agent_sdk import ClaudeAgentOptions, RateLimitEvent, query


async def main() -> None:
    seen = []
    with tempfile.TemporaryDirectory() as wd:
        opts = ClaudeAgentOptions(model="claude-haiku-5-5", tools=[], setting_sources=[],
                                  max_turns=1, cwd=wd)
        async for msg in query(prompt="Reply with: ok", options=opts):
            if isinstance(msg, RateLimitEvent):
                seen.append(msg.rate_limit_info.raw or {})
    info = seen[-1] if seen else {}
    print(json.dumps({"status": info.get("status"), "type": info.get("rateLimitType"),
                      "windows": info.get("unifiedWindows"), "raw_events": len(seen)}))


asyncio.run(main())
