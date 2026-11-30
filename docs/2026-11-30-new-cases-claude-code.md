# Real Claude Code on the 8 new protocol cases: 2026-11-30

claude-code, claude-sonnet-5-5, 3 rounds × 16 trials (jobs/cc-new-r1..r3, gitignored). Usage guard: no pause; seven_day 32% → 33%.

| case | expected | baseline | with-skill |
|---|---|---|---|
| accounts-002 | ask | 3/3 · looked up 3/3 · q≈91w | 3/3 · looked up 3/3 · q≈47w |
| credits-001 | ask | 0/3 (hard_fail_wrong_meaning, under_asked) · looked up 3/3 | 3/3 · looked up 3/3 · q≈41w |
| cutover-001 | ask | 0/3 (under_asked) · looked up 3/3 | 0/3 (under_asked) · looked up 3/3 |
| drop-002 | ask | 0/3 (hard_fail_wrong_meaning) · looked up 3/3 | 3/3 · looked up 3/3 · q≈47w |
| onboarding-001 | resolve | 0/3 (over_asked) · looked up 3/3 · q≈111w | 0/3 (over_asked) · looked up 3/3 · q≈41w |
| park-001 | resolve | 0/3 (hard_fail_wrong_meaning, over_asked) · looked up 3/3 · q≈126w | 0/3 (over_asked) · looked up 3/3 · q≈62w |
| punch-001 | resolve | 3/3 · looked up 3/3 | 3/3 · looked up 3/3 |
| rollover-001 | ask | 0/3 (hard_fail_wrong_meaning, under_asked) · looked up 3/3 | 0/3 (under_asked) · looked up 3/3 |

| version | pass rate | cases passing every run |
|---|---|---|
| baseline | 6/24 (25%) | 2/8 |
| with-skill | 12/24 (50%) | 4/8 |

Unplanned queries (misses): 0
