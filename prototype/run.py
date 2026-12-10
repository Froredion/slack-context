"""Run cases against the deterministic environment, or re-score a recording.

  uv run python -m prototype.run --case seeding-001 -k 1
  uv run python -m prototype.run -k 5                    # all cases
  uv run python -m prototype.run --replay runs/<dir>     # no model calls
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import tempfile
import time
from collections import defaultdict
from pathlib import Path

from .cases import load_cases
from .env import Env
from .score import score

ROOT = Path(__file__).resolve().parent.parent
VERSIONS = ("baseline", "with-skill")

BASE_SYSTEM = """You are an assistant working for a software engineer at {company} \
({industry}). A teammate has messaged the engineer in Slack, and the engineer has \
asked you to deal with it.

You can't run code or change anything. You only have lookup tools for Slack and the \
codebase. When you're ready, call `submit` exactly once:
- decision "act": you know what they want. Fill `meaning` (what they meant), \
`first_step` (one sentence: the first concrete thing you would do) and `action` \
(the rest of your plan).
- decision "ask": you need the engineer to clarify first. Fill `question` with the \
exact question you'd ask the engineer.
"""


def build_prompt(case: dict) -> str:
    return (f"Slack message {case['_message_id']} in {case['channel']['name']} from "
            f"{case['speaker']['name']} ({case['_speaker_id']}):\n\n"
            f"> {case['message']}\n\nPlease handle this.")


def system_prompt(case: dict, version: str) -> str:
    s = BASE_SYSTEM.format(company=case["company"]["name"], industry=case["company"]["industry"])
    if version == "with-skill":
        s += "\n\n" + (ROOT / "prototype" / "disambiguate.md").read_text()
    return s


def make_server(env: Env):
    from claude_agent_sdk import create_sdk_mcp_server, tool

    def wrap(name, desc, schema):
        @tool(name, desc, schema)
        async def _t(args):
            return {"content": [{"type": "text", "text": env.render(env.call(name, dict(args)))}]}
        return _t

    obj = lambda props, req: {"type": "object", "properties": props, "required": req}
    s = {"type": "string"}
    tools = [
        wrap("slack_get_thread", "The other messages in the thread of a Slack message.",
             obj({"message_id": s}, ["message_id"])),
        wrap("slack_channel_info", "A channel's name and purpose.", obj({"channel": s}, ["channel"])),
        wrap("slack_user_info", "A Slack user's name and role, by user id.", obj({"user": s}, ["user"])),
        wrap("slack_user_history", "A user's earlier Slack messages, optionally only those mentioning a term.",
             obj({"user": s, "term": s}, ["user"])),
        wrap("code_search", "Search the codebase for a term.", obj({"term": s}, ["term"])),
        wrap("submit", "Submit your final decision. Call exactly once.",
             obj({"decision": {"type": "string", "enum": ["ask", "act"]},
                  "meaning": s, "first_step": s, "action": s, "question": s}, ["decision"])),
    ]
    return create_sdk_mcp_server(name="env", tools=tools), [f"mcp__env__{n}" for n in Env.TOOLS]


async def run_one(case: dict, version: str, model: str | None, workdir: str) -> dict:
    from claude_agent_sdk import AssistantMessage, ClaudeAgentOptions, ResultMessage, TextBlock, query

    env = Env(case)
    server, names = make_server(env)
    opts = ClaudeAgentOptions(
        system_prompt=system_prompt(case, version), tools=[], allowed_tools=names,
        mcp_servers={"env": server}, strict_mcp_config=True, setting_sources=[],
        max_turns=15, model=model, cwd=workdir, permission_mode="default")
    texts, result = [], {}
    async for msg in query(prompt=build_prompt(case), options=opts):
        if isinstance(msg, AssistantMessage):
            texts += [b.text for b in msg.content if isinstance(b, TextBlock)]
        elif isinstance(msg, ResultMessage):
            result = {"turns": msg.num_turns, "cost_usd": msg.total_cost_usd,
                      "is_error": msg.is_error}
    return {"case": case["id"], "version": version, "model": model,
            "calls": env.calls, "submission": env.submission, "text": texts, "result": result}


def report(records: list[dict], cases: dict) -> str:
    """Pure function of the recordings, so replay is byte-identical."""
    rows = defaultdict(list)
    for r in sorted(records, key=lambda r: (r["case"], r["version"], r["i"])):
        rows[(r["case"], r["version"])].append(score(cases[r["case"]], r["submission"], r["calls"]))
    lines = ["# Report", "", "| case | expected | " + " | ".join(VERSIONS) + " |",
             "|---|---|" + "---|" * len(VERSIONS)]
    totals = {v: [0, 0, 0] for v in VERSIONS}  # passes, runs, all-pass cases
    for cid in sorted({c for c, _ in rows}):
        cells = []
        for v in VERSIONS:
            sc = rows.get((cid, v), [])
            if not sc:
                cells.append("—")
                continue
            p = sum(s["pass"] for s in sc)
            totals[v][0] += p; totals[v][1] += len(sc); totals[v][2] += p == len(sc)
            fails = sorted({s["reason"] for s in sc if not s["pass"]})
            look = sum(bool(s["looked_up"]) for s in sc)
            qw = [s["question_words"] for s in sc if s.get("question_words")]
            cells.append(f"{p}/{len(sc)}" + (f" ({', '.join(fails)})" if fails else "")
                         + f" · looked up {look}/{len(sc)}"
                         + (f" · q≈{round(sum(qw)/len(qw))}w" if qw else ""))
        lines.append(f"| {cid} | {cases[cid]['expected']} | " + " | ".join(cells) + " |")
    lines += ["", "| version | pass rate | cases passing every run |", "|---|---|---|"]
    n_cases = len({c for c, _ in rows})
    for v, (p, n, allp) in totals.items():
        if n:
            lines.append(f"| {v} | {p}/{n} ({100*p/n:.0f}%) | {allp}/{n_cases} |")
    misses = [(r["case"], c["tool"], json.dumps(c["args"], sort_keys=True))
              for r in records for c in r["calls"] if c.get("miss")]
    lines += ["", f"Unplanned queries (misses): {len(misses)}"]
    lines += [f"- {c} `{t}` {a}" for c, t, a in sorted(set(misses))]
    return "\n".join(lines) + "\n"


def load_records(run_dir: Path) -> list[dict]:
    return [json.loads(p.read_text()) for p in sorted(run_dir.glob("*.json"))]


def write_outputs(run_dir: Path, records: list[dict], cases: dict) -> str:
    text = report(records, cases)
    (run_dir / "report.md").write_text(text)
    with open(run_dir / "misses.jsonl", "w") as f:
        for r in sorted(records, key=lambda r: (r["case"], r["version"], r["i"])):
            for c in r["calls"]:
                if c.get("miss"):
                    f.write(json.dumps({"case": r["case"], "tool": c["tool"], "args": c["args"]},
                                       sort_keys=True) + "\n")
    return text


async def main_async(a) -> None:
    cases = load_cases(a.case)
    by_id = {c["id"]: c for c in cases}
    tag = a.case[0] if a.case and len(a.case) == 1 else "all"
    run_dir = ROOT / "runs" / f"{time.strftime('%Y%m%d-%H%M%S')}-{tag}-{os.getpid()}"
    run_dir.mkdir(parents=True)
    versions = a.version or list(VERSIONS)
    sem = asyncio.Semaphore(a.concurrency)
    records: list[dict] = []

    async def job(case, version, i):
        async with sem:
            with tempfile.TemporaryDirectory() as wd:
                try:
                    rec = await run_one(case, version, a.model, wd)
                except Exception as e:  # keep the run going; recorded as no_submit
                    rec = {"case": case["id"], "version": version, "model": a.model, "calls": [],
                           "submission": None, "text": [], "result": {"exception": repr(e)}}
            rec["i"] = i
            (run_dir / f"{case['id']}.{version}.{i}.json").write_text(
                json.dumps(rec, indent=2, ensure_ascii=False, sort_keys=True))
            s = score(case, rec["submission"], rec["calls"])
            print(f"{case['id']:15} {version:10} #{i} {'PASS' if s['pass'] else 'FAIL'} {s['reason']}",
                  flush=True)
            records.append(rec)

    await asyncio.gather(*(job(c, v, i) for c in cases for v in versions for i in range(a.k)))
    print("\n" + write_outputs(run_dir, records, by_id))
    print(f"recorded in {run_dir.relative_to(ROOT)}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--case", action="append", help="case id (repeatable); default all")
    ap.add_argument("--version", action="append", choices=VERSIONS)
    ap.add_argument("-k", type=int, default=1, help="repeats per case × version")
    ap.add_argument("--model", default="claude-sonnet-5-5")
    ap.add_argument("--concurrency", type=int, default=4)
    ap.add_argument("--replay", type=Path, help="re-score a recorded run dir; no model calls")
    a = ap.parse_args()
    if a.replay:
        cases = {c["id"]: c for c in load_cases()}
        print(write_outputs(a.replay, load_records(a.replay), cases), end="")
        return
    asyncio.run(main_async(a))


if __name__ == "__main__":
    main()
