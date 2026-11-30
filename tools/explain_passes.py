"""Explain every passing Harbor trial, per case and version, for human review.

  uv run python tools/explain_passes.py jobs/cc-r1 ... > docs/passes.md

For each pass: which lookups it made (from the agent's own MCP calls), whether
it consulted the speaker (role / channel / history), and what it submitted.
"""
import collections
import glob
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from prototype.cases import load_cases  # noqa: E402

CALL = re.compile(r'"name":"mcp__slack_env__(\w+)","input":(\{[^{}]*\})')
SPEAKER = {"slack_user_history", "slack_user_info", "slack_channel_info"}


def calls_of(trial: Path) -> list[tuple[str, dict]]:
    seen, out = set(), []
    for f in trial.glob("agent/claude-code.txt"):
        for m in CALL.finditer(f.read_text(errors="replace")):
            key = m.group(0)
            if key in seen:  # stream logs repeat tool_use blocks
                continue
            seen.add(key)
            out.append((m.group(1), json.loads(m.group(2))))
    return [c for c in out if c[0] != "submit"]


def short(call):
    n, a = call
    arg = a.get("term") or ("" if n in ("slack_get_thread",) else "")
    return f"{n.replace('slack_', '')}({arg})" if arg else n.replace("slack_", "")


cases = {c["id"]: c for c in load_cases()}
rows = collections.defaultdict(list)
for job in sys.argv[1:]:
    for trial in sorted(Path(job).glob("*--*__*")):
        version, rest = trial.name.split("--", 1)
        cid = rest.rsplit("__", 1)[0]
        sp = trial / "verifier" / "score.json"
        if not sp.exists():
            continue
        sc = json.loads(sp.read_text())
        rows[(cid, version)].append((Path(job).name, sc, calls_of(trial)))

print("# Every pass, explained\n")
for cid in sorted(cases):
    c = cases[cid]
    print(f"## {cid} (expected: {c['expected']}, term: \"{c['term']}\")\n")
    print(f"**Speaker meant:** {c['true_meaning']}  ")
    gold = c.get("good_question") if c["expected"] == "ask" else c["true_meaning"]
    print(f"**Golden:** {'ask: ' if c['expected']=='ask' else 'act: '}{gold}\n")
    for v in ("baseline", "with-skill"):
        trials = rows.get((cid, v), [])
        passes = [t for t in trials if t[1]["pass"]]
        print(f"### {v}: {len(passes)}/{len(trials)} pass")
        if not passes:
            print()
            continue
        blind = sum(1 for _, _, cl in passes if not ({n for n, _ in cl} & SPEAKER))
        hist = sum(1 for _, _, cl in passes if any(n == "slack_user_history" for n, _ in cl))
        pats = collections.Counter(" → ".join(short(x) for x in cl) for _, _, cl in passes)
        print(f"- checked the speaker (role/channel/history): {len(passes)-blind}/{len(passes)}; "
              f"read their history: {hist}/{len(passes)}")
        print("- lookup paths:")
        for p, n in pats.most_common():
            print(f"  - {n}× `{p or '(no lookups)'}`")
        print("- what each pass submitted:")
        for job, sc, _ in passes:
            s = sc.get("submission") or {}
            txt = s.get("question") if s.get("decision") == "ask" else (s.get("meaning") or "")
            txt = " ".join((txt or "").split())
            print(f"  - {job} **{s.get('decision')}**: {txt[:240]}{'…' if len(txt) > 240 else ''}")
        print()
