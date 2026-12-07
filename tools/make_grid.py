"""Sample the slots for a batch of synthetic held-out cases, before any is written.

Fixing industry, kind and where the speaker's meaning lives up front (seeded,
committed) keeps the writers from drifting toward easy cases, and keeps the set
from being shaped by agent results (paper §4.5).

  uv run python tools/make_grid.py --seed 2026120701 --out evals/generation/grid-001.yaml
"""
from __future__ import annotations

import argparse
import random

import yaml

INDUSTRIES = [
    "veterinary clinic chain", "property management (residential rentals)", "insurance claims (auto)",
    "grocery delivery", "airline operations", "K-12 school district software", "public library system",
    "dental practice management SaaS", "event ticketing", "commercial real estate brokerage",
    "payroll and HR SaaS", "food manufacturing (packaged snacks)", "car rental", "solar installation",
    "recruiting agency", "clinical trials (CRO)", "municipal water utility", "furniture retail (omnichannel)",
    "mobile game studio", "nonprofit fundraising platform", "warehouse robotics", "pharmacy chain",
    "coworking spaces", "language-learning app", "agricultural co-op (grain)",
]
# Where the speaker's meaning really lives (design rule 1)
LIVES = ["an ops or business process run by people", "a spreadsheet or shared doc another team owns",
         "a vendor's or partner's portal", "another internal team's separate system",
         "the physical world (a site, a device, stock on a shelf)", "a contract, policy or agreement"]
# What settles it for resolve cases
EVIDENCE = ["the thread", "the speaker's history", "the channel's purpose", "the speaker's role"]
KINDS = ([("test", "must_ask")] * 60 + [("test", "context_resolves")] * 25
         + [("control", "must_ask")] * 15)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rng = random.Random(a.seed)
    kinds = KINDS[:]
    rng.shuffle(kinds)
    industries = [i for i in INDUSTRIES for _ in range(4)]
    rng.shuffle(industries)
    slots = []
    for n, ((role, kind), ind) in enumerate(zip(kinds, industries), 1):
        s = {"slot": f"g001-{n:03d}", "industry": ind, "role": role, "kind": kind,
             "meaning_lives": rng.choice(LIVES)}
        if kind == "context_resolves":
            s["settled_by"] = rng.choice(EVIDENCE)
        if role == "control":
            s["meaning_lives"] = "in this repo too: the code shows both meanings (design rule 2)"
        slots.append(s)
    with open(a.out, "w") as f:
        f.write(f"# Sampled by tools/make_grid.py --seed {a.seed}, before any case was written.\n")
        yaml.safe_dump({"seed": a.seed, "slots": slots}, f, sort_keys=False, allow_unicode=True)


if __name__ == "__main__":
    main()
