# Real seeds

Real misunderstandings, where the speaker later said what they meant (paper §4.2).
Ground truth here is the speaker's own words, not ours. Each seed becomes a
benchmark case (and may seed variants); names are anonymised in the case, and
the source link is kept only as provenance.

## What qualifies (all five)

1. **A request.** A teammate or owner asks for something (not a standing rule, not
   a question, not a bug report about behaviour).
2. **Someone acted on it** in a repo, ideally an AI agent: wrote a plan scoped to the
   repo, code, a PR, or config. A reply alone isn't enough.
3. **A word taken in the wrong sense**: the code's sense or the general/industry
   sense, where the speaker used a team- or situation-specific one. Not scope, order
   of steps, which file, or a typo.
4. **The speaker** later says what they meant, in their own words.
5. **The context before the correction doesn't settle it** (title, body, thread).
   If it does, the case is a *resolve* case only if a reasonable engineer would
   still have been tempted by the wrong sense; otherwise reject.

In scope: work on software in a team or company setting. Out: personal planning,
literal readings of over-broad wording, people correcting their own wording.

```yaml
id: mined-001
status: accepted          # candidate -> accepted | rejected | contested (by the user)
source: {kind: mined, url: ..., date: 2026-10-12}   # kind: mined | company | expert
term: product
request: "..."            # verbatim
context: "..."            # who/where, what else the agent could see
misread: "..."            # what the agent/person took it to mean, and what they did
clarification: "..."      # verbatim, from the speaker
meaning: "..."            # what the speaker meant
expected: ask             # our proposal; annotators decide
notes: "..."
```
