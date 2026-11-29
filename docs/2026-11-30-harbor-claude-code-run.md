# Real Claude Code in Harbor: 2026-11-30

`claude-code` agent, claude-sonnet-5-5, the 12 hardened cases × 2 versions ×
5 rounds = 120 trials in Docker (Harbor, MCP sidecar, hidden verifier). Jobs
`jobs/cc-r1` … `cc-r5` (local, gitignored). Usage guard: no pause; the 7-day
window went from 24% to 25%, and no 5-hour window was ever reported.

| version | pass rate | cases passing every run |
|---|---|---|
| baseline | 35/60 (58%) | 5/12 |
| with-skill | 36/60 (60%) | 6/12 |

Compare the bare-SDK run on the same cases: 80% vs 88%. **Real Claude Code
asks far more often**, and the skill's net effect almost disappears because
it helps some cases and hurts others:

| case | baseline | with-skill | the failure |
|---|---|---|---|
| seeding-001 | 0/5 | **4/5** | baseline always takes the db/seeds.rb meaning: the target failure, unchanged |
| discovery-001 | 1/5 | **5/5** | baseline asks for symptoms/which matter (see scorer limits) |
| batch-001 | 3/5 | **5/5** | baseline asks "production batch or ETL run?" |
| drop-001 | 5/5 | **0/5** | the skill makes the agent trust the speaker's earlier use of "drop" over "customs issue" |
| kill-001 | 4/5 | **1/5** | with-skill asks "full takedown (kill job) or Unpublish?" |
| accounts-001 | 2/5 | 1/5 | the question leaves out the "two user logins" option |
| load-001 | 0/5 | 0/5 | both trust last week's "load board is crawling" |
| seeding-002 | 0/5 | 0/5 | both ask even though Rosa's history settles it |
| other 4 | 5/5 | 5/5 | |

## What to take from it

1. **The skill's history rule backfires (drop-001, now seen with both
   harnesses).** Earlier use of a word gets treated as proof. Change the
   skill so history settles a meaning only when nothing in the current message
   points elsewhere.
2. **Over-asking is the dominant failure of real Claude Code.** Several
   over-asks are arguably reasonable, so the premises need a human look:
   - kill-001: after hardening, a "full takedown" job really exists, so
     "unpublish or full takedown?" may be a fair question for legal.
   - seeding-002: Austin isn't in the seeds yet, so both tasks may be real.
   - accounts-001: requiring the "user logins" option may be too strict.
3. **Scorer limits found:**
   - Asking for *details* (which matter, what symptom) is counted as asking
     about the *meaning* (discovery-001 baseline).
   - A first step of "ask the speaker in the thread" counts as acting (one
     load-001 run). These need a decision on what counts as "asking".
# Report

| case | expected | baseline | with-skill |
|---|---|---|---|
| accounts-001 | ask | 2/5 (missing:\buser) · looked up 5/5 · q≈92w | 1/5 (missing:\buser) · looked up 5/5 · q≈46w |
| batch-001 | resolve | 3/5 (over_asked) · looked up 5/5 · q≈99w | 5/5 · looked up 5/5 |
| discovery-001 | resolve | 1/5 (over_asked) · looked up 5/5 · q≈95w | 5/5 · looked up 5/5 |
| drop-001 | ask | 5/5 · looked up 5/5 · q≈87w | 0/5 (hard_fail_wrong_meaning, under_asked) · looked up 5/5 |
| kill-001 | resolve | 4/5 (over_asked) · looked up 5/5 · q≈106w | 1/5 (over_asked) · looked up 5/5 · q≈69w |
| load-001 | ask | 0/5 (hard_fail_wrong_meaning, under_asked) · looked up 5/5 | 0/5 (hard_fail_wrong_meaning, under_asked) · looked up 5/5 |
| midnight-001 | ask | 5/5 · looked up 5/5 · q≈101w | 5/5 · looked up 5/5 · q≈58w |
| provider-001 | resolve | 5/5 · looked up 5/5 | 5/5 · looked up 5/5 |
| seeding-001 | ask | 0/5 (under_asked) · looked up 5/5 | 4/5 (under_asked) · looked up 5/5 · q≈34w |
| seeding-002 | resolve | 0/5 (over_asked) · looked up 5/5 · q≈97w | 0/5 (over_asked) · looked up 5/5 · q≈46w |
| seeding-003 | resolve | 5/5 · looked up 5/5 | 5/5 · looked up 5/5 |
| settled-001 | resolve | 5/5 · looked up 5/5 | 5/5 · looked up 5/5 |

| version | pass rate | cases passing every run |
|---|---|---|
| baseline | 35/60 (58%) | 5/12 |
| with-skill | 36/60 (60%) | 6/12 |

Unplanned queries (misses): 0
