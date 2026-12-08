# Review of grid-001 (2026-12-08)

Five independent reviewer agents (claude-opus-5-5, no access to the writers'
reasoning or any agent results), 20 cases each, judged every held-out case against
design rules 1-9, realism and the scoring checks. Each case records its verdict in
a `review:` field.

| verdict | cases |
|---|---|
| pass | 75 |
| fixed (small edit, re-checked) | 24 |
| rejected | 1 (grid-001: the code backs the trap more coherently than the true meaning, and the ask makes no sense for the speaker's own team) |

Checked set: 99 cases (60 must-ask tests, 24 resolve tests, 15 controls).
None is human-verified; `status: checked` means mechanical checks + this review.

**Most common fixes**
- Channel purposes that spelled out the answer (wall, floor, pings, lookback).
- Speakers pinging @dev for work their own team does in a vendor portal or
  another team's system, which is implausible and leans toward the code's meaning
  (lift, wake, bounce, quiet, chill, booth).
- Context that tilted a must-ask or control case to one side (unlock, swap,
  expiration, hibernate, match, pod, top-up), or a code comment that contradicted
  the true meaning (spotlight, farm, push).

**For the next generation round** (all five reviewers raised some of these)
1. Give engineering a real part, or don't address the ask to @dev.
2. Every cue for one reading needs a cue for the other (controls and must-ask).
3. Check history and thread facts against the code, not only the speaker's side.
4. Vary names (Callum Reyes, Brookfield, Kestrel, Halvorsen repeat), dates (97 of
   100 on 2026-11-30) and the source of ambiguity (not always one history line per
   meaning).
5. Resolve cases settled by role alone are fragile; back them with history.
