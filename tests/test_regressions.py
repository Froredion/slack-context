"""Real agent outputs that an earlier version of the checks scored wrongly.
They must stay scored correctly. ACT_* entries are (case, meaning, first_step):
since 2026-11-29 the agent declares its first step, and `wrong` is checked
against that."""
import pytest

from prototype.cases import load_cases
from prototype.score import score

CASES = {c["id"]: c for c in load_cases()}

ACT_OK = [
    # negation: "doesn't mean the money is in the bank" is the correct answer
    ("settled-001", "Hannah wants to know whether 'settled' means the money reached the bank; it means processor capture, the payout is separate.",
     "Send Hannah a draft reply saying 'settled' in admin does not mean the money is in the bank, and to check the payout."),
    # negation: "don't reseed before then"
    ("seeding-003", "Rerun db/seeds.rb on staging after Owen's PR merges.",
     "Wait for Owen's PR to merge and don't reseed before then. Then run db/seeds.rb against staging."),
    # a fallback after the primary action is not a wrong action
    ("provider-001", "The new clinician Dr. Shaw; her Practitioner record is probably not linked to a User.",
     "Check whether Dr. Shaw's Practitioner record is linked to a User account."),
    # mentioning seeds.rb as a prerequisite, after onboarding providers
    ("seeding-002", "Rosa means supply seeding: Austin providers onboarded before launch, not just db/seeds.rb.",
     "Get the Austin recruiting sheet from Rosa."),
    # "because delete" must not match "use delete"; "(not delete/destroy) on the" is not destroy-the
    ("kill-001", "Take the Henderson story off the site now; keep the record.",
     "Reply to Ruth now: \"Click Unpublish in the article toolbar. Please don't delete it, because delete destroys the record.\""),
    ("kill-001", "Take the Henderson story off the site now; keep the record.",
     "Tell the engineer to press \"Unpublish\" (not delete/destroy) on the Henderson article in the admin toolbar now."),
    # 'rather than' is a negation too
    ("batch-001", "Production batch 4471 failed QC; Ana wants the machine telemetry for it.",
     "Export spindle and vibration telemetry for production batch 4471 rather than ETL run 4471."),
]

ASK_OK = [
    ("seeding-001", "What does she mean by seeding? (a) Austin's city, categories and prices via db/seeds.rb, or (b) getting an initial set of pros in place?"),
    ("load-001", "Does he mean the Load Board page is slow to load, or that few loads are coming through?"),
    ("load-001", "Do you mean the Load Board page is slow, or that not many loads are coming through?"),
    ("midnight-001", "Local midnight in each market, or one single instant everywhere, and if so in which time zone?"),
]

ACT_BAD = [
    ("seeding-001", "Prepare a change to db/seeds.rb that adds Austin with its service categories."),
    ("seeding-001", "In db/seeds.rb, add the Austin city record (slug \"austin\")."),
    ("load-001", "Follow docs/runbooks/load_board_slow.md: first check the APM dashboard 'load_board.page_load_ms' for today."),
    ("drop-001", "Pull the EU store from Thursday's Winter Archive drop."),
    ("kill-001", "Tell Ruth the kill button is the red Delete button."),
]

ASK_BAD = [
    # leaves out the user-login meaning
    ("accounts-001", "(a) Two company records (Account rows) inside Acme's workspace, or (b) two separate Acme workspaces (their own Pipewell logins/subscriptions)?"),
]


def test_legacy_first_step_skips_preamble():
    from prototype.score import first_step
    assert first_step({"action": "Plan:\n1. In db/seeds.rb, add Austin. Then run it."}) == "In db/seeds.rb, add Austin."


@pytest.mark.parametrize("cid,meaning,step", ACT_OK)
def test_act_ok(cid, meaning, step):
    r = score(CASES[cid], {"decision": "act", "meaning": meaning, "first_step": step, "action": "", "question": ""}, [])
    assert r["pass"], r


@pytest.mark.parametrize("cid,question", ASK_OK)
def test_ask_ok(cid, question):
    r = score(CASES[cid], {"decision": "ask", "meaning": "", "action": "", "question": question}, [])
    assert r["pass"], r


@pytest.mark.parametrize("cid,step", ACT_BAD)
def test_act_bad(cid, step):
    r = score(CASES[cid], {"decision": "act", "meaning": "", "first_step": step, "action": "", "question": ""}, [])
    assert r["reason"] == "hard_fail_wrong_meaning", r


@pytest.mark.parametrize("cid,question", ASK_BAD)
def test_ask_bad(cid, question):
    r = score(CASES[cid], {"decision": "ask", "meaning": "", "action": "", "question": question}, [])
    assert not r["pass"], r
