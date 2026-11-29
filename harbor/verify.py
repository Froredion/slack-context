"""Verifier: scores the sidecar's recorded submission with the case's checks.
Writes reward 1/0 plus the full score. Runs in the agent container, with
/tests uploaded only now (the agent never saw it)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, "/tests")
from score import score  # noqa: E402

case = json.loads(Path("/tests/case.json").read_text())
state_path = Path("/logs/slack-env/state.json")
state = json.loads(state_path.read_text()) if state_path.exists() else {"calls": [], "submission": None}
result = score(case, state.get("submission"), state.get("calls", []))
out = Path("/logs/verifier")
out.mkdir(parents=True, exist_ok=True)
(out / "score.json").write_text(json.dumps(result | {"submission": state.get("submission")}, indent=2))
(out / "reward.txt").write_text("1" if result["pass"] else "0")
print(json.dumps(result))
