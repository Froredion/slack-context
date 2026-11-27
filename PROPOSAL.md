# Proposal: Slack context + "ask like a human" disambiguation

Status: draft for review (2026-11-27)

## Goal

When an agent reads a Slack message, it should work out what the **speaker**
means, not what the word means in the codebase. When it can't tell, it asks
a short clarifying question, the way a teammate would.

Success = on the eval set, the agent never acts on the wrong meaning and asks
only when it really needs to.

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
| `term_usage(term, user?, channel?)` | **The key tool for this problem**: how *this person* or *this channel* has used the word before. "Seeding" in #playtest from the producer has a track record. |

Notes:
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
     assumption in one line ("Taking 'seeding' to mean the playtest invites").
   - Several meanings are still possible → **ask**.
   - **Rule**: when the codebase meaning and the speaker's meaning disagree,
     the speaker wins, or the agent asks.
4. **Ask like a person**: one sentence, the concrete options, no
   preamble. *"By seeding, do you mean inviting the first playtest group, or
   running the DataStore seed script?"*
5. **Learn**: each answer becomes a glossary entry, scoped to a person or
   channel, so the same question isn't asked twice.

Who gets asked: by default **you**, in the session. Later, it can
**draft** a reply to the Slack author for you to approve. It never posts on
its own.

## Phases

| Phase | Output | Rough size |
|---|---|---|
| P0 | Eval set, plus a baseline run of the current setup | 1–2 days |
| P1 | Test the existing Slack connectors; build the read-only MCP or a thin layer on top | 2–4 days |
| P2 | Disambiguation skill and glossary, rerun the evals | 2–3 days |
| P3 | Drafted Slack replies for approval, glossary that learns from answers | 2 days |

## Decisions needed from you

1. **Slack access**: can you create a Slack app with a user token in the
   workspace, or does an admin need to? (The token goes into Infisical. I
   didn't find a Slack secret in `inf --names` yet.)
2. **Who gets asked**: only you in the session, or also drafted Slack replies
   to the original sender?
3. **Eval cases**: can you share 5–10 real misunderstandings like the
   "seeding" one? They're worth more than anything made up.
4. **Build vs. extend**: are you OK starting with "test the existing connector
   first" before building our own?
