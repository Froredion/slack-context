"""The review page edits case files: decisions must change only their own lines."""
import shutil

import pytest

from harbor.build_tasks import visible
from prototype.cases import CASES_DIR, load_case, load_cases
from tools.review import TAKE, batch, decide, group


def test_batch_mix():
    live = [c for c in batch() if c["status"] != "rejected"]
    assert {g: sum(group(c) == g for c in live) for g in TAKE} == TAKE


@pytest.mark.parametrize("verdict,status", [("approve", "verified"), ("reject", "rejected"), ("fix", "checked")])
def test_decide_and_undo(tmp_path, verdict, status):
    p = tmp_path / "c.yaml"
    shutil.copy(CASES_DIR / "bounce-001.yaml", p)
    decide(p, None)
    before = p.read_text()
    decide(p, verdict, 'says "x": \\ {y} é')
    c = load_case(p)
    assert c["status"] == status
    assert c["human_review"]["verdict"] == verdict
    assert c["human_review"]["note"] == 'says "x": \\ {y} é'
    decide(p, None)
    assert p.read_text() == before


def test_review_notes_are_not_shipped():
    for c in load_cases():
        assert not {"review", "human_review"} & visible(c).keys()
