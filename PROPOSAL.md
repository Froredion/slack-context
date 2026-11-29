# Proposal: Slack context + "ask like a human" disambiguation

Status: draft for review (2026-11-27)

## Goal

When an agent reads a Slack message, it should work out what the **speaker**
means, not what the word means in the codebase. When it can't tell, it asks
a short clarifying question, the way a teammate would.

Success = on the eval set, the agent never acts on the wrong meaning and asks
only when it really needs to.

## Prototype first (decided 2026-11-29)

Before building any Slack integration, we test the core behaviour with a
**deterministic** setup, described under "Prototype" in the README. The tools
look like Slack tools, but each answer is written in advance from the case
file. There is no Slack server and no copy of Slack, and the scoring is plain
code. The Slack MCP and backend described below come later, once the
prototype shows the behaviour can be taught.

## Three parts

### 1. Eval set (build first)

20–30 cases in `evals/cases/` (format in that folder's README). They come
from real Slack misunderstandings (with names removed) plus made-up ones,
covering:

- **Must ask**: the message alone is ambiguous ("handle the seeding").
- **Context settles it**: the thread or channel already makes it clear, so
  the agent should *not* ask (otherwise it's just annoying).
- **Codebase trap**: the codebase has a strong matching term but the speaker
  means something else.

We run the current setup against these first to get a baseline, then rerun
after each part below.

### 2. A better Slack MCP server (read-only to start)

Python, built on the official `mcp` SDK. The tools are shaped around
*understanding a message*, not just finding one:

| Tool | Why |
|---|---|
| `read_message(permalink)` | Returns the message **plus** its full thread, ~10 messages either side in the channel, and the channel's name, topic and purpose. One call gives the whole picture. |
| `search(query, …)` | Each hit includes its thread and nearby messages, not a bare snippet. Filters for channel, person and date. |
| `get_thread(channel, ts)` | The full thread, including replies sent back to the channel. |
| `who_is(user)` | Name, title and role, so the agent knows whether a producer, an artist or an engineer is talking. |
| `term_usage(term, user?, channel?)` | **The key tool for this problem**: how *this person* or *this channel* has used the word before. When the launch lead says "seeding" in #launch-ops, her earlier messages show what she means. |

**Backend: a mock Slack, not a real one (decided 2026-11-27).** The MCP
server talks to a `Backend` interface with two implementations:

- `FixtureBackend` (built first): a fake workspace loaded from JSON in
  `fixtures/<company>/workspace/` (channels, users, messages, threads), with
  one small workspace and codebase per fictional company in the eval set, built
  from the eval cases. It is deterministic and has no token, no rate limits and no
  private data. This is also how SlackBench (NeurIPS 2026) does it: read-only
  Slack tools over a recreated workspace.
- `SlackBackend` (later, optional): the same tools against the real Slack Web
  API.

Open-source options checked:
- `ygalblum/slack-server-mock` (Python, 8★, last pushed Feb 2025) mocks
  posting and websockets for bot tests. It has no `search.messages`.
- The npm `slack-mock` packages and Go `slacktest` are request-capture
  stubs where you queue canned responses. That is no better than our own
  fixtures.
- `korotovsky/slack-mcp-server` (1.9k★, Go) is the leading community Slack
  MCP. It can't be pointed at a different API URL (it only supports a proxy),
  so running it on fake data would mean intercepting its traffic. Instead we
  copy its thin tool set (`conversations_search_messages`,
  `conversations_replies`, `conversations_history`) over the same fixtures.
  That gives the **baseline arm** of the A/B: thin tools vs. context-rich
  tools on the same data.

Notes on the later real backend:
- Needs a Slack **user token** (`search.messages` doesn't work with bot
  tokens). Read scopes only: `search:read`, `channels:history`,
  `groups:history`, `users:read`.
- Cache results and respect Slack's rate limits.
- **Check first**: Slack and claude.ai both offer Slack connectors now. Step
  one is to test them against the eval set. If one is good enough at
  search and threads, we skip building and only add `term_usage` and the
  context bundling on top.

### 3. The disambiguation step ("human-like" part)

This is a skill or prompt the agent follows whenever it acts on a Slack
message. No new model is needed:

1. **Spot loaded terms**: words that are jargon, overloaded or carry a
   lot of weight ("seeding", "the build", "migrate", "drop").
2. **List the possible meanings** from three places:
   - the codebase (grep): *what the code means by it*
   - Slack (`term_usage`, the thread, the channel): *what this person means
     by it*
   - a team glossary (`GLOSSARY.md`, grows over time)
3. **Decide**:
   - One meaning clearly wins on the speaker's side → go ahead, and state the
     assumption in one line ("Taking 'seeding' to mean onboarding the Austin providers").
   - Several meanings are still possible → **ask**.
   - **Rule**: when the codebase meaning and the speaker's meaning disagree,
     the speaker wins, or the agent asks.
4. **Ask like a person**: one sentence, the concrete options, no
   preamble. *"By seeding, do you mean onboarding providers in the new city, or
   adding the city to the seeds file?"*
5. **Learn**: each answer becomes a glossary entry, scoped to a person or
   channel, so the same question isn't asked twice.

Who gets asked: **the engineer using the agent**, in the session (decided
2026-11-27). The agent works on behalf of an engineer who pastes or points at
a Slack message. It never posts to Slack.

## Phases

| Phase | Output | Rough size |
|---|---|---|
| P0 | Eval set and deterministic prototype (baseline vs. with-skill) | done (cases still in draft) |
| P1 | Fixture workspace, plus an MCP with both thin (baseline) and rich tool sets | 2–4 days |
| P2 | Disambiguation skill and glossary, rerun the evals | 2–3 days |
| P3 | Glossary that learns from answers; optional real-Slack backend | 2 days |

## Decisions

1. Slack access: **mock workspace from fixtures**; real Slack is optional
   and comes later.
2. Who gets asked: **the engineer**, in the session.
3. Eval cases: **Claude drafts them, the user checks each one** (`status:
   draft` → `verified`).
