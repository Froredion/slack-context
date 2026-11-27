# slack-context

AI research: make an agent read Slack the way a careful teammate does —
**confirm what the other person means before acting on it.**

## The problem

Words like **"seeding"** mean different things to different people:

| Who's talking | What they mean | What the agent assumes |
|---|---|---|
| Marketplace launch lead: "handle the seeding" | signing up providers in a new city | `db/seeds.rb` |
| Clinic manager: "the new provider can't log in" | a newly hired doctor | the SSO identity provider |
| Dispatcher: "loads are slow" | fewer freight shipments | page load time |
| Editor: "kill the piece" | take the story off the site, keep the record | delete it, or flip a kill switch |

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
