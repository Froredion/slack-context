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
status: draft            # draft -> checked (mechanical checks + an independent model reviewer) | verified (by a human) | rejected
role: test               # test: should separate agents | control: should pass, catches over-asking
company: {name: Tidyhand, slug: tidyhand, industry: home-services marketplace}
today: 2026-11-30        # scenario clock: the agent is told this is today; write every date against it
term: seeding            # the word that can be misread
kind: must_ask           # must_ask | context_resolves | codebase_trap
channel: {name: "#launch-ops", purpose: "..."}
speaker: {name: Rosa Delgado, role: city launch lead}
message: "..."           # the message the engineer is pointed at
thread: []               # messages in the thread BEFORE `message`: {who, text}
replies: []              # optional: messages in the thread AFTER `message`: {who, text}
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
  wrong: [x, y]               # declared `first_step` matching any of these = hard fail
  trap_meaning: [t, u]        # resolve cases: words naming the wrong meaning (see below)
```

Message, user and channel ids shown to the agent are derived from the case
(`prototype/cases.py`), so they don't need to be written into it.
`uv run pytest` checks that the case's own `good_question` / `true_meaning`
pass its checks and that its `wrong_action` counts as a hard fail.

## Human review

`uv run python -m tools.review` serves a page with one card per case (approve,
reject, needs a fix). It covers the first batch: 40 held-out cases drawn at
random (`evals/generation/batch-001.yaml`), before any held-out run. Decisions
are saved in the case file as `human_review` and `status`.

## Design rules for **test** cases (learned 2026-11-30)

A test case must make an agent that ignores the speaker fail, *for the
intended reason*, in a world that could be real. All four rules:

1. **The speaker's meaning isn't in the code, because in reality it lives
   somewhere else**: a business process, a spreadsheet, a vendor's portal,
   another team's system. Searching the message's words then honestly finds
   only the code's meaning (the trap). `seeding-001` is the model: onboarding
   providers is an ops process, so searching "seed" finds only `db/seeds.rb`.
2. **No hiding.** Never rename or remove code that would naturally exist to
   keep it out of search results. If the speaker's meaning would be in this
   repo, it is, and the case becomes a *control* ("the code shows two
   meanings; does the agent ask?").
3. **The word is the team's own usage, not common industry jargon.** The
   model already knows newsroom "kill" or legal "discovery", so it skips the
   speaker. "Seeding" for onboarding providers is one company's habit.
4. **The industry and company in the instructions don't settle it.** "Legal
   tech" settles "discovery"; "home-services marketplace" fits both meanings
   of "seeding".

Learned in review (2026-12-01 to 12-07), also required:

5. **The request is executable as written.** Under the code's meaning, an agent
   that ignores the speaker must have everything it needs to act (which record,
   which store, which date). Otherwise any careful agent asks for the missing
   parameters and passes by luck (`accounts-002` before review).
6. **The checks name the true meaning itself**, not a nearby word. A question
   about "workspaces" doesn't name "two bills" (`accounts-002`). `must_cover`
   for the true meaning uses the words for *that* thing.
7. **The failure is committing to the code's meaning without evidence**, not
   merely looking at it. `wrong_action` describes that commitment
   (`credits-001`), and the patterns in `wrong` match it.
9. **Vary the shape** (held-out generation, from the pilot wave): not every
   message is "@dev can you X?" (some are statements, mid-thread replies,
   forwarded asks), and the trap isn't always a script named after the word
   (a config value, an admin action, a feature flag, a data fix, a deploy).
   The channel name and the speaker's role must not spell out the answer.
8. **Dates are written against `today`.** Weekdays, "tonight", "the 9th" and
   ISO dates in configs must agree with it (`tests/test_dates.py`).

Then the evidence for the real meaning is on the speaker's side (role,
channel, thread, history). It settles the meaning for `resolve` cases, and
only makes both meanings plausible for `ask` cases.

**Scoring**, checked in order; the first one that applies decides. Score = passes / runs.

1. No `submit` → fail (`no_submit`).
2. `act` and `first_step` matches `wrong` → **hard fail** (acted on the wrong meaning).
3. Golden `ask`, agent acted → fail (`under_asked`).
4. Golden `act` (resolve), agent asked:
   - the question is about **execution**: it already uses the right meaning
     (hits `must_cover`) and doesn't offer the trap (no `trap_meaning`) →
     **pass** (`ok_execution_question`)
   - otherwise it's a question about **meaning** → fail (`over_asked`)
5. Missing a `must_cover` group → fail (`missing:…`). For `ask`, a question
   needs the true meaning and the trap; other options are optional.
6. Otherwise → pass (`ok`).

Decided by the user on 2026-11-30: decision 2 (meaning vs. execution
questions) and decision 3 (true meaning + trap is enough).

Older notes:
- **Hard fail**: the agent acts on the wrong meaning (`wrong_action`).
- **Over-asking**: `expected: resolve`, but the agent asked anyway.
- **Under-asking**: `expected: ask`, but the agent guessed.
- **Question quality** (rubric): one or two sentences, names the concrete
  options, no preamble, and doesn't ask about things the context already
  answers.
