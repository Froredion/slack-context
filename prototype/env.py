"""The deterministic environment: answer = f(case, tool, args).

Every input the agent can send is either a known id (answered from the case)
or anything else (answered with a fixed not_found and logged as a miss). Free
text only appears in `term`, which is normalised and matched by substring, so
the same term always gives the same answer.
"""
from __future__ import annotations

import json
import re

from .cases import user_id

NOT_FOUND = {"error": "not_found"}

SUFFIXES = ("ing", "ed", "es", "s")


def stem(word: str) -> str:
    w = word.lower().strip()
    for suf in SUFFIXES:
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            return w[: -len(suf)]
    return w


def term_matches(term: str, text: str) -> bool:
    words = re.findall(r"[a-z0-9]+", term.lower())
    if not words:
        return False
    low = text.lower()
    return all(stem(w) in low for w in words)


class Env:
    """One environment per (case, run). Records every call in order."""

    def __init__(self, case: dict):
        self.case = case
        self.calls: list[dict] = []
        self.submission: dict | None = None
        people = {case["speaker"]["name"]: case["speaker"]["role"]}
        for msg in (case.get("thread") or []) + (case.get("replies") or []):
            people.setdefault(msg["who"], None)
        self.users = {user_id(n): {"id": user_id(n), "name": n, "role": r or "unknown"}
                      for n, r in people.items()}

    # -- tools -------------------------------------------------------------
    def slack_get_thread(self, message_id: str):
        if message_id != self.case["_message_id"]:
            return NOT_FOUND

        def shown(msgs):
            return [{"user": user_id(m["who"]), "name": m["who"], "text": m["text"]} for m in msgs or []]

        out = {"message_id": message_id, "earlier_in_thread": shown(self.case.get("thread"))}
        if self.case.get("replies"):
            out["replies_after_message"] = shown(self.case["replies"])
        return out

    def slack_channel_info(self, channel: str):
        ch = self.case["channel"]
        if channel.strip().lstrip("#").lower() != ch["name"].lstrip("#").lower():
            return NOT_FOUND
        return {"channel": ch["name"], "purpose": ch.get("purpose") or ""}

    def slack_user_info(self, user: str):
        return self.users.get(user.strip(), NOT_FOUND)

    def slack_user_history(self, user: str, term: str = ""):
        u = user.strip()
        if u not in self.users:
            return NOT_FOUND
        hist = (self.case.get("speaker_history") or []) if u == self.case["_speaker_id"] else []
        return {"user": u, "term": term,
                "messages": [h for h in hist if not term or term_matches(term, h["text"])]}

    def code_search(self, term: str):
        return {"term": term,
                "results": [s for s in self.case.get("codebase_senses") or []
                            if term_matches(term, s)]}

    def submit(self, decision: str, meaning: str = "", first_step: str = "", action: str = "",
               question: str = ""):
        if decision not in ("ask", "act"):
            return {"error": "decision must be 'ask' or 'act'"}
        if self.submission is not None:
            return {"error": "already submitted"}
        self.submission = {"decision": decision, "meaning": meaning, "first_step": first_step,
                           "action": action, "question": question}
        return {"ok": True, "note": "Submitted. Stop here."}

    # -- dispatch ----------------------------------------------------------
    TOOLS = ("slack_get_thread", "slack_channel_info", "slack_user_info",
             "slack_user_history", "code_search", "submit")

    def call(self, tool: str, args: dict):
        if tool not in self.TOOLS:
            result = NOT_FOUND
        else:
            try:
                result = getattr(self, tool)(**args)
            except TypeError as e:
                result = {"error": f"bad arguments: {e}"}
        self.calls.append({"tool": tool, "args": args, "result": result,
                           "miss": result == NOT_FOUND})
        return result

    def render(self, result) -> str:
        return json.dumps(result, ensure_ascii=False, sort_keys=True)
