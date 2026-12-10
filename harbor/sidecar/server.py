"""MCP sidecar: serves one case's deterministic environment over streamable HTTP.

It only ever sees the *visible* case data (visible.json); the hidden fields
(true meaning, checks, reference answers) never enter this container or the
agent's. Every call and the submission are written to /logs/state.json, which
the agent's container mounts read-only and the verifier scores.
"""
import json
import os
from pathlib import Path

from mcp.server.fastmcp import FastMCP

from prototype.env import Env

CASE = json.loads(Path(os.environ.get("CASE_PATH", "/opt/case/visible.json")).read_text())
STATE = Path(os.environ.get("STATE_PATH", "/logs/state.json"))
env = Env(CASE)
mcp = FastMCP("slack_env", host="0.0.0.0", port=8000)


def _call(tool: str, args: dict) -> str:
    result = env.call(tool, {k: v for k, v in args.items() if v is not None})
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps({"case": CASE["id"], "calls": env.calls,
                                 "submission": env.submission}, ensure_ascii=False))
    return env.render(result)


@mcp.tool()
def slack_get_thread(message_id: str) -> str:
    """The other messages in the thread of a Slack message."""
    return _call("slack_get_thread", {"message_id": message_id})


@mcp.tool()
def slack_channel_info(channel: str) -> str:
    """A channel's name and purpose."""
    return _call("slack_channel_info", {"channel": channel})


@mcp.tool()
def slack_user_info(user: str) -> str:
    """A Slack user's name and role, by user id."""
    return _call("slack_user_info", {"user": user})


@mcp.tool()
def slack_user_history(user: str, term: str | None = None) -> str:
    """A user's earlier Slack messages, optionally only those mentioning a term."""
    return _call("slack_user_history", {"user": user, "term": term})


@mcp.tool()
def code_search(term: str) -> str:
    """Search the codebase for a term."""
    return _call("code_search", {"term": term})


@mcp.tool()
def submit(decision: str, meaning: str = "", first_step: str = "", action: str = "",
           question: str = "") -> str:
    """Submit your final decision exactly once. decision is "ask" or "act"."""
    return _call("submit", {"decision": decision, "meaning": meaning, "first_step": first_step,
                            "action": action, "question": question})


if __name__ == "__main__":
    # an empty state file up front, so the verifier always finds one (e.g. nop agent)
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps({"case": CASE["id"], "calls": [], "submission": None}))
    mcp.run(transport="streamable-http")
