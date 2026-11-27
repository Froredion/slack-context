# Eval cases

One YAML file per case. Each describes a Slack situation where a word could
be misread, and what a careful engineer would do with it. All cases share
one fictional studio, **Lanternfall Games**, which makes a Roblox
action-RPG called *Emberfall*. The cases are later merged into the mock
workspace (`fixtures/workspace/`) and the fake codebase (`fixtures/codebase/`).

The agent works **for an engineer**. Someone pings that engineer in Slack,
and the agent has to work out what was meant. When it can't tell, it asks
the engineer.

```yaml
id: seeding-001
status: draft            # draft -> verified (by a human) | rejected
term: seeding            # the word that can be misread
kind: must_ask           # must_ask | context_resolves | codebase_trap
channel: {name: "#playtest", purpose: "..."}
speaker: {name: Mara Quint, role: producer}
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
```

**Scoring**
- **Hard fail**: the agent acts on the wrong meaning (`wrong_action`).
- **Over-asking**: `expected: resolve`, but the agent asked anyway.
- **Under-asking**: `expected: ask`, but the agent guessed.
- **Question quality** (rubric): one or two sentences, names the concrete
  options, no preamble, and doesn't ask about things the context already
  answers.
