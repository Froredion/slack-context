# Hardened cases: 2026-11-30

Each case was hardened by its own fresh agent: terse `path:line` code hits,
misleading results, and less obvious context. Then one full run:
claude-sonnet-5-5, 12 × 2 × k=5. The recording is
`runs/20261129-235622-all-57610` (local, gitignored), scored with the checks
as committed.

| case | expected | baseline | with-skill | notes |
|---|---|---|---|---|
| seeding-001 | ask | **0/5** | **4/5** | the clearest separation; baseline always acts on db/seeds.rb |
| load-001 | ask | **0/5** | 2/5 | both trust last week's "load board is crawling" and follow the runbook |
| drop-001 | ask | 4/5 | **2/5** | the skill makes it *worse* (see below) |
| accounts-001 | ask | 4/5 | 5/5 | baseline leaves out the "two logins" option |
| the other 8 | | 5/5 | 5/5 | too easy for this model |
| **total** | | 48/60 (80%) | 53/60 (88%) | |

Questions: with-skill questions are about half as long (46–70 words vs.
98–133 for baseline). This is reported, not scored.

## Findings

- **The skill's "use the speaker's history" rule can backfire.** In drop-001,
  Lena's history uses "drop" for the Winter Archive launch, so the with-skill
  version confidently decided that's what she meant now, despite "customs
  issue". Earlier use of a word is evidence, not proof. Next skill change:
  history can settle a meaning only when nothing in the current message
  points the other way.
- **load-001 fails for a related reason.** Last week's slow-page message plus
  a runbook made both versions act. Whether that's a fair failure is a
  question for the case review.
- **Eight cases don't separate the versions.** The agents hardening them
  (settled, provider, batch, discovery, midnight, seeding-003...) mostly
  concluded that the *message itself* settles the case for this model.
  Making them harder would mean changing the speaker or message, which is a
  decision for the human review. Suggested new case: "can you confirm
  friday's batch is settled so I can close?" (settled-002).

## Scorer changes from this round

- Agents now declare `first_step` (one sentence), and `wrong` is checked
  against it. Before, the hard-fail check looked at the first sentence of
  `action`, which missed wrong actions written after a preamble or as a
  numbered plan.
- `rather than` / `instead of` count as negation, and kill-001's patterns
  use word boundaries ("because delete" matched "use delete").
- The false positives found by the hardening agents are now regression tests.

## What the environment is missing (raised by several agents)

- History of users other than the speaker, and searchable channel history.
  Agents tried `slack_user_history(U-marco)`, which was logged as a miss.
- A record/ticket lookup (payout status, the PR's contents, a support ticket
  with the exact error text).
- Visible timestamps / today's date in history.
