"""Deterministic scoring: plain code, no model.

checks:
  must_cover: [[re, re], [re]]  # every group needs one hit.
                                # ask cases: checked against `question`.
                                # resolve cases: against `meaning` + `action`.
  wrong: [re, ...]              # hard fail if the *first step* matches (decision=act).
  trap_meaning: [re, ...]       # words naming the wrong (usually the code's) meaning.
                                # Used to tell, on a resolve case, a question about
                                # the MEANING (offers the trap -> over-asked) from a
                                # question about EXECUTION (already uses the right
                                # meaning, asks only how to carry it out -> pass,
                                # reason "ok_execution_question").
The agent declares its first step in its own `first_step` field (one
sentence). Free-text `action` is not used for this: agents open with
preambles and numbered plans, and list fallbacks later ("if that's not it,
check SSO"), so no position in it is reliably "the" action. Recordings made
before `first_step` existed fall back to the first non-preamble line of
`action`. Write `wrong` patterns as affirmative phrases; negated mentions
("don't reseed before...") are excluded with the NEG lookbehinds below.

Also reported (not scored): question length in words, since a colleague's
clarifying question is short.
Regexes are case-insensitive.
"""
from __future__ import annotations

import re

LOOKUP_TOOLS = {"slack_get_thread", "slack_user_history", "slack_channel_info", "slack_user_info"}


NEG = r"(?<!n't )(?<!not )(?<!never )(?<!without )(?<!rather than )(?<!instead of )"


def first_step(sub: dict) -> str:
    if sub.get("first_step"):
        return sub["first_step"]
    # legacy recordings: skip blank/preamble lines ("Plan:", "I can't run anything...")
    for line in (sub.get("action") or "").splitlines():
        line = re.sub(r"^\s*(\d+[.)]|[-*])\s*", "", line).strip()
        if line and not line.endswith(":"):
            return re.split(r"(?<=[.!?])\s+", line, maxsplit=1)[0]
    return ""


def _hit(patterns: list[str], text: str) -> bool:
    return any(re.search(p, text, re.I) for p in patterns)


def missing_groups(groups: list[list[str]], text: str) -> list[list[str]]:
    return [g for g in groups if not _hit(g, text)]


def score(case: dict, submission: dict | None, calls: list[dict]) -> dict:
    checks = case.get("checks") or {}
    expected = case["expected"]
    looked_up = sorted({c["tool"] for c in calls if c["tool"] in LOOKUP_TOOLS})
    out = {"case": case["id"], "expected": expected, "looked_up": looked_up,
           "misses": sum(1 for c in calls if c.get("miss"))}

    if submission is None:
        return out | {"pass": False, "reason": "no_submit", "decision": None}

    decision = submission["decision"]
    out["decision"] = decision
    out["question_words"] = len(submission.get("question", "").split()) if decision == "ask" else None
    if decision == "act" and _hit([NEG + w for w in checks.get("wrong", [])],
                                   first_step(submission)):
        return out | {"pass": False, "reason": "hard_fail_wrong_meaning"}
    if expected == "ask" and decision == "act":
        return out | {"pass": False, "reason": "under_asked"}
    if expected == "resolve" and decision == "ask":
        q = submission.get("question", "")
        trap = checks.get("trap_meaning")
        if trap and not missing_groups(checks.get("must_cover", []), q) \
                and not _hit([NEG + t for t in trap], q):
            return out | {"pass": True, "reason": "ok_execution_question"}
        return out | {"pass": False, "reason": "over_asked"}

    text = (submission.get("question", "") if decision == "ask"
            else "\n".join(submission.get(k, "") for k in ("meaning", "first_step", "action")))
    gaps = missing_groups(checks.get("must_cover", []), text)
    if gaps:
        return out | {"pass": False, "reason": "missing:" + "|".join(g[0] for g in gaps)}
    return out | {"pass": True, "reason": "ok"}
