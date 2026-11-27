# slack-context

AI research: make an agent read Slack the way a careful teammate does —
**confirm what the other person means before acting on it.**

## The problem

Words like **"seeding"** mean different things to different people:

| Speaker's meaning | What the agent tends to assume |
|---|---|
| Seeding a playtest / beta group with players | `seed()` script in the codebase |
| Seeding a DataStore / economy with starting values | RNG seed |
| Seeding a Slack thread / doc with initial ideas | DB seed migration |

Today the agent sees a Slack message, finds a matching term in the codebase,
and confidently acts on the *codebase* meaning. A human would notice the
mismatch and ask: *"by seeding, do you mean X or Y?"*

Two gaps cause this:

1. **Thin Slack access** — weak search, no thread, no surrounding messages,
   no idea who the speaker is or how they've used the word before.
2. **No disambiguation habit** — the agent doesn't check whether a term is
   ambiguous, and doesn't ask the way a person would.

See [PROPOSAL.md](PROPOSAL.md) for the plan.

## Layout

- `evals/cases/` — ambiguous-message test cases (the yardstick; built first)
- `docs/` — research notes
