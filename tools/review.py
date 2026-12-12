"""Human review of the first batch: 40 held-out cases, one card at a time.

  uv run python -m tools.review            # serve the page on http://127.0.0.1:8765
  uv run python -m tools.review --tailnet  # serve it on this machine's Tailscale address only
  uv run python -m tools.review --draw     # (once) draw the random order into batch-001.yaml
  uv run python -m tools.review --ids      # approved case ids, for harbor_rounds --cases

The batch keeps the full set's mix (24 ask / 10 resolve / 6 control). Each group
has a fixed random order; a rejected case is replaced by the next in its group.
A decision is written into the case file: `human_review: {...}` and `status`
(approve -> verified, reject -> rejected, fix -> stays checked).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import random
import re
import subprocess
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import yaml

from prototype.cases import CASES_DIR, load_case
from prototype.score import score

BATCH = CASES_DIR.parent / "generation" / "batch-001.yaml"
PAGE = Path(__file__).with_name("review.html")
SEED = 2026121001
TAKE = {"ask": 24, "resolve": 10, "control": 6}
HOSTS: set[str] = set()
STATUS = {"approve": "verified", "reject": "rejected", "fix": "checked"}
CARD = ("id", "company", "today", "term", "channel", "speaker", "message", "thread", "replies",
        "speaker_history", "codebase_senses", "other_senses", "true_meaning", "expected",
        "evidence", "good_question", "wrong_action", "notes", "role", "review", "human_review")


def group(case: dict) -> str:
    return "control" if case["role"] == "control" else case["expected"]


def draw() -> None:
    if BATCH.exists():
        raise SystemExit(f"{BATCH.name} exists; the draw is made once")
    order: dict[str, list[str]] = {g: [] for g in TAKE}
    for p in sorted(CASES_DIR.glob("*.yaml")):
        c = load_case(p)
        if c.get("split") == "heldout" and c["status"] == "checked":
            order[group(c)].append(c["id"])
    rng = random.Random(SEED)
    for ids in order.values():
        rng.shuffle(ids)
    BATCH.write_text("# Drawn by tools/review.py --draw, before any held-out run. Do not reorder.\n"
                     + yaml.safe_dump({"seed": SEED, "take": TAKE, "order": order}, sort_keys=False))


def batch(cases_dir: Path = CASES_DIR) -> list[dict]:
    """Rejected cases stay listed (so they can be undone) but don't count to the total."""
    b = yaml.safe_load(BATCH.read_text())
    out = []
    for g, n in b["take"].items():
        kept = 0
        for cid in b["order"][g]:
            if kept == n:
                break
            c = load_case(cases_dir / f"{cid}.yaml")
            out.append(c)
            kept += c["status"] != "rejected"
    rank = {cid: i / len(ids) for ids in b["order"].values() for i, cid in enumerate(ids)}
    return sorted(out, key=lambda c: (rank[c["id"]], c["id"]))  # mixes the three groups


def scoring(case: dict) -> dict:
    """How the scorer treats this case's own reference answers (no model involved)."""
    ask = case["expected"] == "ask"
    ref = ({"decision": "ask", "question": case["good_question"]} if ask
           else {"decision": "act", "meaning": case["true_meaning"], "action": "", "first_step": ""})
    ck = case["checks"]
    return {"reference": score(case, ref, [])["reason"],
            "wrong_action": score(case, {"decision": "act", "first_step": case["wrong_action"]}, [])["reason"],
            "must_cover": ck["must_cover"], "wrong": ck["wrong"], "trap": ck.get("trap_meaning") or []}


def decide(path: Path, verdict: str | None, note: str = "") -> None:
    """Edit only the `status` and `human_review` lines; verdict None undoes."""
    text = re.sub(r"^human_review: .*\n", "", path.read_text(), flags=re.M)
    status = STATUS[verdict] if verdict else "checked"
    text, n = re.subn(r"^status: \w+", f"status: {status}", text, count=1, flags=re.M)
    if n != 1:
        raise ValueError(f"no status line in {path.name}")
    if verdict:
        rec = {"date": dt.date.today().isoformat(), "verdict": verdict, "note": note}
        text = text.rstrip("\n") + "\nhuman_review: " + json.dumps(rec, ensure_ascii=False) + "\n"
    yaml.safe_load(text)
    path.write_text(text)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, body: bytes, kind: str, code: int = 200) -> None:
        self.send_response(code)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _cases(self) -> None:
        cards = [{k: c.get(k) for k in CARD} | {"scoring": scoring(c)} for c in batch()]
        self._send(json.dumps({"total": sum(TAKE.values()), "cases": cards}).encode(), "application/json")

    def _host_ok(self) -> bool:
        # Answer only to our own address, so a web page can't reach us via DNS rebinding.
        return (self.headers.get("Host") or "").rsplit(":", 1)[0].strip("[]").rstrip(".") in HOSTS

    def do_GET(self):
        if not self._host_ok():
            return self._send(b"refused", "text/plain", 403)
        if self.path == "/":
            self._send(PAGE.read_bytes(), "text/html")
        elif self.path == "/cases":
            self._cases()
        else:
            self._send(b"not found", "text/plain", 404)

    def do_POST(self):
        # The custom header stops other websites from posting here.
        if not self._host_ok() or self.path != "/decide" or self.headers.get("X-Review") != "1":
            return self._send(b"refused", "text/plain", 403)
        d = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        ids = {c["id"] for c in batch()}
        if d["id"] not in ids or d["verdict"] not in (None, *STATUS):
            return self._send(b"bad request", "text/plain", 400)
        decide(CASES_DIR / f"{d['id']}.yaml", d["verdict"], str(d.get("note") or "").strip())
        self._cases()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--draw", action="store_true")
    ap.add_argument("--ids", action="store_true")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--tailnet", action="store_true", help="bind to this machine's Tailscale IP")
    a = ap.parse_args()
    if a.draw:
        draw()
    elif a.ids:
        print(" ".join(c["id"] for c in batch() if c["status"] == "verified"))
    else:
        host = "127.0.0.1"
        HOSTS.update({"127.0.0.1", "localhost"})
        if a.tailnet:
            host = subprocess.run(["tailscale", "ip", "-4"], capture_output=True, text=True,
                                  check=True).stdout.split()[0]
            st = json.loads(subprocess.run(["tailscale", "status", "--json"], capture_output=True,
                                           text=True, check=True).stdout)["Self"]
            name = st["DNSName"].rstrip(".")
            HOSTS.update({host, name, name.split(".")[0]})
            print(f"http://{name}:{a.port}", flush=True)
        print(f"http://{host}:{a.port}", flush=True)
        HTTPServer((host, a.port), Handler).serve_forever()


if __name__ == "__main__":
    main()
