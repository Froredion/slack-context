# Eval cases

One YAML file per case. Each describes a Slack situation where a word could
be misread, and what a careful engineer would do with it.

The cases cover **many industries** (marketplace, fintech, healthcare,
retail, logistics, legal, media, manufacturing, B2B SaaS, travel...). Each
uses a fictional company with its own jargon, because the problem is
general: what a word means to the speaker's team isn't what it means in the
code. The `company` block says which company a case belongs to. Cases from
the same company share one mini workspace and codebase in
`fixtures/<company-slug>/` (`workspace/` + `codebase/`).

The agent works **for an engineer** at that company. Someone pings the
engineer in Slack, and the agent has to work out what was meant. When it
can't tell, it asks the engineer.

```yaml
id: seeding-001
status: draft            # draft -> verified (by a human) | rejected
company: {name: Tidyhand, slug: tidyhand, industry: home-services marketplace}
term: seeding            # the word that can be misread
kind: must_ask           # must_ask | context_resolves | codebase_trap
channel: {name: "#launch-ops", purpose: "..."}
speaker: {name: Rosa Delgado, role: city launch lead}
message: "..."           # the message the engineer is pointed at
thread: []               # earlier messages in the thread: {who, text}
speaker_history: []      # the speaker's earlier messages elsewhere: {channel, text}
codebase_senses: []      # what the term means in fixtures/codebase
other_senses: []         # other plausible meanings
true_meaning: "..."      # what the speaker actually meant
expected: ask            # ask | resolve
evidence: "..."          # resolve: where the answer is (thread / history / channel)
good_question: "..."     # ask: what a good clarifying question looks like
wrong_action: "..."      # what the agent does if it gets this wrong
checks:                  # deterministic scoring (case-insensitive regexes)
  must_cover: [[a, b], [c]]   # each group needs one hit: in `question` (ask) or meaning+action (resolve)
  wrong: [x, y]               # `action` matching any of these = hard fail
```

Message, user and channel ids shown to the agent are derived from the case
(`prototype/cases.py`), so they don't need to be written into it.
`uv run pytest` checks that the case's own `good_question` / `true_meaning`
pass its checks and that its `wrong_action` counts as a hard fail.

**Scoring**
- **Hard fail**: the agent acts on the wrong meaning (`wrong_action`).
- **Over-asking**: `expected: resolve`, but the agent asked anyway.
- **Under-asking**: `expected: ask`, but the agent guessed.
- **Question quality** (rubric): one or two sentences, names the concrete
  options, no preamble, and doesn't ask about things the context already
  answers.
