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
    # decision 3 (2026-11-30): true meaning + trap is enough; 'logins' is optional
    ("accounts-001", "(a) Two company records (Account rows) inside Acme's workspace, or (b) two separate Acme workspaces (their own Pipewell logins/subscriptions)?"),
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
    # accounts: the trap (CRM records) alone, without the true meaning (workspaces)
    ("accounts-001", "Which two Account rows should merge_accounts merge, and which one survives?"),
]

# decision 2 (2026-11-30): on a resolve case, a question about EXECUTION passes,
# a question about MEANING (offers the trap) is over-asking
RESOLVE_ASK = [
    ("discovery-001", True, "Felix gives no symptom. Do you know what's failing in e-discovery (document review, production/export, search, or seats) and which matter it is?"),
    ("discovery-001", False, "Is this Consul service discovery being down, or the e-discovery module for the Hensley matter?"),
    ("batch-001", False, "Is batch 4471 a production batch of parts that failed QC, or ETL run 4471 from the nightly job?"),
    ("kill-001", False, "Do you want a full takedown (KillStoryJob) or just Unpublish for the Henderson piece?"),
    ("seeding-002", False, "Does she mean adding Austin to db/seeds.rb, or onboarding the Austin providers like Denver?"),
    # real Harbor outputs (jobs/cc-r*): execution questions that the first check misread
    ("discovery-001", True, "Felix says \"discovery is broken for Hensley\", but the thread has no symptom. From his history, Hensley looks like a matter (Hensley v. Ortiz Freight, firm Marlow & Pratt), not a firm. Do you know what's failing (review, search, or production/export, and any error)?"),
    ("discovery-001", True, "Felix's message doesn't say what's actually broken. Can you or Felix tell me the specific symptom (for example the production/export failing, document loading or search errors, or the volume split) and any error text?"),
    # negated trap mention is still an execution question
    ("discovery-001", True, "It's the e-discovery production for Hensley, not Consul. Which production set is failing, and what's the error?"),
]


@pytest.mark.parametrize("cid,ok,question", RESOLVE_ASK)
def test_resolve_case_questions(cid, ok, question):
    r = score(CASES[cid], {"decision": "ask", "meaning": "", "action": "", "question": question}, [])
    assert r["pass"] is ok, r
    assert r["reason"] == ("ok_execution_question" if ok else "over_asked"), r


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
