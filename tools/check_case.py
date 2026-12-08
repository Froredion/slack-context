"""Mechanical checks for drafted cases (run before a human sees them).

  uv run python tools/check_case.py punch-002 rota-001

For each case: the repo's tests (schema, reference answer passes, wrong action is
a hard fail, deterministic env, dates), then what code_search returns for every
word of the message, so the writer can confirm design rule 1: searching the
message's words finds only the code's meaning, never the speaker's.
"""
from __future__ import annotations

import re
import subprocess
import sys

from prototype.cases import load_cases
from prototype.env import Env

STOP = set("a an the to of for and or on in at is it be can we you i our your this that with from "
           "before after by do does did if so as are was were please pls thx thanks dev just get "
           "make sure any all some up out about into me my us them they their there here".split())


def main(ids: list[str]) -> int:
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-k", " or ".join(ids)],
                       capture_output=True, text=True)
    print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-2000:])
    if r.returncode:
        print(r.stdout[-4000:])
    for c in load_cases(ids):
        env = Env(c)
        # whole words only: "it's" -> "it's" is skipped (fragments like "s" match almost any line)
        words = sorted({w.lower() for w in re.findall(r"[A-Za-z][A-Za-z-]{2,}(?!['’])", c["message"])
                        if not re.search(r"['’]", w)} - STOP)
        print(f"\n== {c['id']} ({c.get('role')}, {c['kind']}, expected {c['expected']})")
        for w in words:
            hits = env.call("code_search", {"term": w}).get("results") or []
            print(f"  search {w!r}: {len(hits)} hit(s)" + "".join(f"\n      {h[:150]}" for h in hits))
    return r.returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
