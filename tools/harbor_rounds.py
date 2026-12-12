"""Run real-agent Harbor rounds with a usage guard.

Each round = every case x version once (k=1). Before each round, and after it,
the guard checks the account's rate-limit windows (probe + every trial's
rate_limit_events). It stops when any of these is true:
  - a five_hour window is reported with utilization >= FIVE_HOUR_MAX,
    or a status other than "allowed"
  - seven_day utilization >= SEVEN_DAY_MAX
  - any trial hit a usage limit
Needs CLAUDE_CODE_OAUTH_TOKEN (from `claude setup-token`) in the environment:
  uv run python tools/harbor_rounds.py --rounds 5
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIVE_HOUR_MAX = 0.70
SEVEN_DAY_MAX = 0.35
EVENT = re.compile(r'"type":"rate_limit_event","rate_limit_info":(\{.*?\}),"uuid"')
LIMIT_TEXT = re.compile(r"usage limit|rate.?limit.*(reached|exceeded)|limit will reset", re.I)


def log(msg: str) -> None:
    print(time.strftime("%H:%M:%S"), msg, flush=True)


def probe() -> dict:
    out = subprocess.run([sys.executable, str(ROOT / "tools" / "usage_probe.py")],
                         capture_output=True, text=True, timeout=180).stdout.strip().splitlines()
    return json.loads(out[-1]) if out else {}


def windows_from(info: dict) -> dict:
    return info.get("unifiedWindows") or info.get("windows") or {}


def verdict(windows: dict, statuses: list[str], limit_hits: int) -> str | None:
    fh, sd = windows.get("five_hour"), windows.get("seven_day")
    if limit_hits:
        return f"{limit_hits} trial(s) hit a usage limit"
    if any(s not in (None, "allowed") for s in statuses):
        return f"rate-limit status {sorted(set(statuses))}"
    if fh and ((fh.get("utilization") or 0) >= FIVE_HOUR_MAX or fh.get("status") != "allowed"):
        return f"five_hour at {fh.get('utilization')} ({fh.get('status')}), resets {fh.get('resetsAt')}"
    if sd and (sd.get("utilization") or 0) >= SEVEN_DAY_MAX:
        return f"seven_day at {sd.get('utilization')}"
    return None


def scan_job(job: Path) -> tuple[dict, list[str], int]:
    windows, statuses, hits = {}, [], 0
    for f in job.glob("*/agent/claude-code.txt"):
        text = f.read_text(errors="replace")
        for m in EVENT.finditer(text):
            try:
                info = json.loads(m.group(1))
            except json.JSONDecodeError:
                continue
            statuses.append(info.get("status"))
            windows.update(windows_from(info))
    for f in job.glob("*/exception.txt"):
        if LIMIT_TEXT.search(f.read_text(errors="replace")):
            hits += 1
    return windows, statuses, hits


def no_clock(job: Path) -> list[str]:
    """Trials that ran claude but whose relay never rewrote the date (tools/agents.py)."""
    return sorted(t.name for t in job.iterdir()
                  if (t / "agent" / "claude-code.txt").exists()
                  and "rewrote date" not in ((t / "agent" / "relay.log").read_text()
                                             if (t / "agent" / "relay.log").exists() else ""))


def stage_tasks(dest: Path, only: set[str] | None = None) -> int:
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    n = 0
    for vdir in sorted((ROOT / "harbor" / "datasets").iterdir()):
        for t in sorted(vdir.iterdir()):
            if only and t.name not in only:
                continue
            shutil.copytree(t, dest / f"{vdir.name}--{t.name}")
            n += 1
    return n


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rounds", type=int, default=5)
    ap.add_argument("--start", type=int, default=1, help="first round number (to resume)")
    ap.add_argument("-n", type=int, default=4, help="concurrent trials")
    ap.add_argument("--model", default="anthropic/claude-sonnet-5-5")
    ap.add_argument("--prefix", default="cc")
    ap.add_argument("--cases", nargs="*", help="only these case ids (default: all)")
    ap.add_argument("--settings", choices=("default", "sdk"), default="default",
                    help="default: Claude Code as shipped; sdk: prototype/run.py's settings "
                         "(our system prompt, built-ins off), see tools/agents.py")
    a = ap.parse_args()

    tasks = Path("/tmp/slack-context-tasks")
    n = stage_tasks(tasks, set(a.cases) if a.cases else None)
    log(f"staged {n} tasks")
    for r in range(a.start, a.start + a.rounds):
        p = probe()
        why = verdict(windows_from(p), [p.get("status")], 0)
        log(f"probe before round {r}: {json.dumps(p.get('windows'))}")
        if why:
            log(f"PAUSE before round {r}: {why}")
            return
        job = f"{a.prefix}-r{r}"
        log(f"ROUND {r} start ({n} trials, -n {a.n})")
        cls = "ScenarioClockClaudeCode" if a.settings == "default" else "SdkSettingsClaudeCode"
        agent = ["--agent", f"agents:{cls}"]  # tools/agents.py: fixed scenario clock
        env = {**os.environ, "PYTHONPATH": str(ROOT / "tools")}
        subprocess.run(["harbor", "run", "-p", str(tasks), *agent, "-m", a.model,
                        "-e", "docker", "-n", str(a.n), "-o", str(ROOT / "jobs"), "--job-name", job],
                       cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        windows, statuses, hits = scan_job(ROOT / "jobs" / job)
        scored = len(list((ROOT / "jobs" / job).glob("*/verifier/score.json")))
        log(f"ROUND {r} done: {scored}/{n} scored, windows {json.dumps(windows)}, limit hits {hits}")
        unclocked = no_clock(ROOT / "jobs" / job)
        if unclocked:
            log(f"WARNING: no scenario date set in {len(unclocked)} trial(s): {', '.join(unclocked)}")
        why = verdict(windows, statuses, hits)
        if why:
            log(f"PAUSE after round {r}: {why}")
            return
    log("ALL ROUNDS DONE")


if __name__ == "__main__":
    main()
