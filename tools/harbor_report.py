"""Aggregate Harbor jobs into the same report as prototype/run.py.

  uv run python tools/harbor_report.py jobs/cc-r1 jobs/cc-r2 ...
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from prototype.cases import load_cases  # noqa: E402
from prototype.run import report  # noqa: E402

cases = {c["id"]: c for c in load_cases()}
records = []
for i, job in enumerate(sys.argv[1:]):
    for trial in sorted(Path(job).glob("*--*__*")):
        version, rest = trial.name.split("--", 1)
        case = rest.rsplit("__", 1)[0]
        sp = trial / "verifier" / "score.json"
        sc = json.loads(sp.read_text()) if sp.exists() else {}
        st = trial / "verifier" / "score.json"
        records.append({"case": case, "version": version, "i": i,
                        "submission": sc.get("submission"), "calls": [], "_looked": sc.get("looked_up", [])})
# score() needs calls for 'looked_up'; rebuild minimal calls from the verifier's record
for r in records:
    r["calls"] = [{"tool": t, "args": {}, "miss": False} for t in r.pop("_looked")]
print(report(records, cases), end="")
