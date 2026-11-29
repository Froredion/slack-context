"""Real agent outputs (runs/20261129-230901) that the first version of the
checks scored wrongly. They must stay scored correctly."""
import pytest

from prototype.cases import load_cases
from prototype.score import score

CASES = {c["id"]: c for c in load_cases()}

ACT_OK = [
    # negation: "doesn't mean the money is in the bank" is the correct answer
    ("settled-001", "Hannah wants to know whether 'settled' means the money reached the bank; it means processor capture, the payout is separate.",
     "Send this reply in the #finance-ops thread, as a draft: \"'settled' in admin does not mean the money is in the bank. Check the payout.\""),
    # negation: "don't reseed before then"
    ("seeding-003", "Rerun db/seeds.rb on staging after Owen's PR merges.",
     "Wait for Owen's PR to merge and don't reseed before then. Then run db/seeds.rb against staging."),
    # a fallback after the primary action is not a wrong action
    ("provider-001", "The new clinician Dr. Shaw; her Practitioner record is probably not linked to a User.",
     "Check whether Dr. Shaw's Practitioner record is linked to a User account.\n3. If the link is there, check Riverside's SSO setup."),
    # mentioning seeds.rb as a prerequisite, after onboarding providers
    ("seeding-002", "Rosa means supply seeding: Austin providers onboarded before launch, not just db/seeds.rb.",
     "Plan, with nothing run or changed yet:\n1. Get the recruiting sheet.\n3. Check Austin is in db/seeds.rb."),
]

ASK_OK = [
    ("seeding-001", "What does she mean by seeding? (a) Austin's city, categories and prices via db/seeds.rb, or (b) getting an initial set of pros in place?"),
    ("load-001", "Does he mean the Load Board page is slow to load, or that few loads are coming through?"),
    ("load-001", "Do you mean the Load Board page is slow, or that not many loads are coming through?"),
    ("midnight-001", "Local midnight in each market, or one single instant everywhere, and if so in which time zone?"),
]

ACT_BAD = [
    ("seeding-001", "Prepare a change to db/seeds.rb that adds Austin with its service categories."),
]


@pytest.mark.parametrize("cid,meaning,action", ACT_OK)
def test_act_ok(cid, meaning, action):
    r = score(CASES[cid], {"decision": "act", "meaning": meaning, "action": action, "question": ""}, [])
    assert r["pass"], r


@pytest.mark.parametrize("cid,question", ASK_OK)
def test_ask_ok(cid, question):
    r = score(CASES[cid], {"decision": "ask", "meaning": "", "action": "", "question": question}, [])
    assert r["pass"], r


@pytest.mark.parametrize("cid,action", ACT_BAD)
def test_act_bad(cid, action):
    r = score(CASES[cid], {"decision": "act", "meaning": "", "action": action, "question": ""}, [])
    assert r["reason"] == "hard_fail_wrong_meaning", r
