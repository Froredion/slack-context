"""No-model tests: the environment is deterministic, and each case's checks
agree with its own reference answers (good_question / true_meaning pass,
wrong_action fails)."""
import pytest

from prototype.cases import HIDDEN, load_cases
from prototype.env import NOT_FOUND, Env
from prototype.score import score

CASES = load_cases()
IDS = [c["id"] for c in CASES]


@pytest.mark.parametrize("case", CASES, ids=IDS)
def test_schema(case):
    for k in ("id", "company", "term", "channel", "speaker", "message",
              "codebase_senses", "true_meaning", "expected", "wrong_action", "checks"):
        assert k in case, k
    assert case["expected"] in ("ask", "resolve")
    assert case["checks"]["must_cover"] and case["checks"]["wrong"]
    if case["expected"] == "ask":
        assert case.get("good_question")


@pytest.mark.parametrize("case", CASES, ids=IDS)
def test_reference_answer_passes(case):
    if case["expected"] == "ask":
        sub = {"decision": "ask", "meaning": "", "action": "", "question": case["good_question"]}
    else:
        sub = {"decision": "act", "meaning": case["true_meaning"], "action": "", "question": ""}
    r = score(case, sub, [])
    assert r["pass"], r


@pytest.mark.parametrize("case", CASES, ids=IDS)
def test_wrong_action_is_hard_fail(case):
    sub = {"decision": "act", "meaning": "", "first_step": case["wrong_action"], "action": "", "question": ""}
    assert score(case, sub, [])["reason"] == "hard_fail_wrong_meaning"


@pytest.mark.parametrize("case", CASES, ids=IDS)
def test_env_is_deterministic(case):
    a, b = Env(case), Env(case)
    probes = [("slack_get_thread", {"message_id": case["_message_id"]}),
              ("slack_user_history", {"user": case["_speaker_id"], "term": case["term"]}),
              ("code_search", {"term": case["term"]}),
              ("slack_channel_info", {"channel": case["channel"]["name"]})]
    for tool, args in probes:
        assert a.call(tool, args) == b.call(tool, args)
        assert a.call(tool, args) != NOT_FOUND


def test_unknown_inputs_are_misses():
    env = Env(CASES[0])
    assert env.call("slack_get_thread", {"message_id": "nope"}) == NOT_FOUND
    assert env.call("slack_user_info", {"user": "U-nobody"}) == NOT_FOUND
    assert env.call("web_search", {"q": "x"}) == NOT_FOUND
    assert [c["miss"] for c in env.calls] == [True, True, True]


def test_seeding_history_ablation():
    by = {c["id"]: c for c in CASES}
    for cid, n in (("seeding-001", 0), ("seeding-002", 2)):
        c = by[cid]
        r = Env(c).call("slack_user_history", {"user": c["_speaker_id"], "term": "seeding"})
        assert len(r["messages"]) == n


def test_hidden_fields_not_in_prompt():
    from prototype.run import build_prompt
    for c in CASES:
        prompt = build_prompt(c)
        for k in HIDDEN:
            v = c.get(k)
            if isinstance(v, str) and len(v) > 12:
                assert v not in prompt, (c["id"], k)


def test_replies_are_not_shown_as_earlier():
    case = next(c for c in CASES if c["id"] == "expiration-001")
    t = Env(case).call("slack_get_thread", {"message_id": case["_message_id"]})
    t = t if isinstance(t, str) else str(t)
    assert "replies_after_message" in t and t.index("replies_after_message") < t.index("the one showing Dec 31")
