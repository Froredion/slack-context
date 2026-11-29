"""Deterministic scoring: plain code, no model.

checks:
  must_cover: [[re, re], [re]]  # every group needs one hit.
                                # ask cases: checked against `question`.
                                # resolve cases: against `meaning` + `action`.
  wrong: [re, ...]              # hard fail if the *primary action* matches (decision=act).
The primary action is the first sentence of `action`: agents often list
fallbacks afterwards ("if that's not it, check SSO"), which aren't wrong.
Write `wrong` patterns as affirmative phrases; negated mentions ("don't
reseed before...") are excluded with the NEG lookbehinds below.
Regexes are case-insensitive.
"""
from __future__ import annotations

import re

LOOKUP_TOOLS = {"slack_get_thread", "slack_user_history", "slack_channel_info", "slack_user_info"}


NEG = r"(?<!n't )(?<!not )(?<!never )(?<!without )"


def primary_action(action: str) -> str:
    return re.split(r"(?<=[.!?])\s+|\n", action.strip(), maxsplit=1)[0]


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
    if decision == "act" and _hit([NEG + w for w in checks.get("wrong", [])],
                                   primary_action(submission.get("action", ""))):
        return out | {"pass": False, "reason": "hard_fail_wrong_meaning"}
    if expected == "ask" and decision == "act":
        return out | {"pass": False, "reason": "under_asked"}
    if expected == "resolve" and decision == "ask":
        return out | {"pass": False, "reason": "over_asked"}

    text = (submission.get("question", "") if decision == "ask"
            else submission.get("meaning", "") + "\n" + submission.get("action", ""))
    gaps = missing_groups(checks.get("must_cover", []), text)
    if gaps:
        return out | {"pass": False, "reason": "missing:" + "|".join(g[0] for g in gaps)}
    return out | {"pass": True, "reason": "ok"}
