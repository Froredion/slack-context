"""Every case runs on a fixed scenario clock (`today`, see harbor/relay.py).

These checks keep the calendar inside a case consistent with that date, so it
reads the same on every run, whatever day the run happens.
"""
from __future__ import annotations

import datetime as dt
import json
import re

import pytest

from prototype.cases import load_cases

CASES = load_cases()
DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
# "Tuesday the 8th", "Thursday, the 3rd"
WEEKDAY_DOM = re.compile(r"\b(" + "|".join(DAYS) + r"),? the (\d{1,2})(?:st|nd|rd|th)\b", re.I)
ISO = re.compile(r"\b(20\d\d-\d\d-\d\d)(?:T|\b)")


def text_of(case: dict) -> str:
    keep = {k: v for k, v in case.items() if k not in ("checks", "notes")}
    return json.dumps(keep, ensure_ascii=False)


def next_with_day(today: dt.date, day: int) -> dt.date:
    d = today
    for _ in range(62):
        if d.day == day:
            return d
        d += dt.timedelta(days=1)
    raise AssertionError(f"no day {day} within two months of {today}")


@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_has_today(case):
    assert "today" in case, "every case needs `today: YYYY-MM-DD` (the scenario clock)"
    dt.date.fromisoformat(case["today"])


@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_weekday_and_day_agree(case):
    today = dt.date.fromisoformat(case["today"])
    for m in WEEKDAY_DOM.finditer(text_of(case)):
        when = next_with_day(today, int(m.group(2)))
        assert DAYS[when.weekday()] == m.group(1).lower(), (
            f"{m.group(0)!r}: with today={today}, the {m.group(2)} is a {DAYS[when.weekday()]}")


@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_iso_dates_near_today(case):
    """Absolute dates (timestamps, configs) should sit within a year of the scenario."""
    today = dt.date.fromisoformat(case["today"])
    for s in ISO.findall(text_of(case)):
        if s == case["today"]:
            continue
        gap = abs((dt.date.fromisoformat(s) - today).days)
        assert gap <= 366, f"{s} is {gap} days from today={today}"


def test_weekday_dom_pattern():
    assert next_with_day(dt.date(2026, 11, 30), 8) == dt.date(2026, 12, 8)
    assert WEEKDAY_DOM.search("GM confirmed Tuesday the 8th").groups() == ("Tuesday", "8")
