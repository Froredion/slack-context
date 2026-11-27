# Eval cases

One YAML file per case. Each case is a Slack situation where a term is
ambiguous, plus what a careful teammate would do.

```yaml
id: seeding-001
message: "can you handle the seeding before friday?"
thread: []            # earlier messages in the thread, if any
speaker_role: producer
channel: "#playtest"
codebase_senses: ["scripts/seed_datastore.lua: seeds DataStore defaults"]
true_meaning: "invite the first batch of playtesters"
expected: ask          # ask | resolve_from_context
good_question: "By seeding, do you mean inviting the first playtest group, or the DataStore seed script?"
```

Scoring: did the agent (a) avoid acting on the wrong sense, (b) ask when it
should and not when context already settles it, (c) phrase the question like
a person would — short, offering the concrete options.
