"""Load eval cases and derive the stable ids the agent is shown."""
from __future__ import annotations

import hashlib
import re
from pathlib import Path

import yaml

CASES_DIR = Path(__file__).resolve().parent.parent / "evals" / "cases"

# Fields the agent must never see.
HIDDEN = {"true_meaning", "expected", "evidence", "good_question", "wrong_action",
          "notes", "checks", "kind", "other_senses", "status", "split", "source", "role",
          "review", "human_review"}


def user_id(name: str) -> str:
    return "U-" + re.sub(r"[^a-z]+", ".", name.lower()).strip(".")


def message_id(case_id: str) -> str:
    return "M" + hashlib.sha1(case_id.encode()).hexdigest()[:8].upper()


def load_case(path: Path) -> dict:
    case = yaml.safe_load(path.read_text())
    if "today" in case:  # YAML reads a bare date as datetime.date; keep the ISO string
        case["today"] = str(case["today"])
    case["_message_id"] = message_id(case["id"])
    case["_speaker_id"] = user_id(case["speaker"]["name"])
    return case


def load_cases(only: list[str] | None = None) -> list[dict]:
    cases = [load_case(p) for p in sorted(CASES_DIR.glob("*.yaml"))]
    if only:
        missing = set(only) - {c["id"] for c in cases}
        if missing:
            raise SystemExit(f"unknown case(s): {', '.join(sorted(missing))}")
        cases = [c for c in cases if c["id"] in only]
    return cases
