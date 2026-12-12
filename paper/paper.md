# Whose Meaning? Do Coding Agents Check What a Slack Speaker Meant

Draft · last updated 2026-12-12

## Status of this draft

This is a small, unfunded research artifact, written alongside the experiments in the `slack-context` repo. It reports a pilot on a development set and one run of real agents on 40 held-out cases. The held-out cases are model-written and model-reviewed; no human has verified them yet. The full protocol a funded study would follow (human annotators, real seeds, more runs and more agents) is described in Section 4 and listed as future work in Section 8.

## Abstract

Coding agents increasingly act on requests written in team chat, where people use words in their team's own sense: to a city launch lead, "seeding" means getting service providers signed up, while the codebase has a `db/seeds.rb`. We study whether agents check what the *speaker* meant before acting on what the word means in the *code*. We build a benchmark of Slack-style requests across many industries. Each case pairs a deterministic tool environment (Slack lookups and code search with pre-written answers) with a human-verified reference answer: either a short clarifying question or the correct action. We run the cases as containerised tasks in Harbor with real agents.

On 40 held-out cases (one run per case and version), Claude Code passed 8 of 40 without guidance and 14 of 40 with a short "check the speaker first" instruction. It asked whenever the code itself showed two meanings (6 of 6 controls in both versions), but when only the speaker's side showed the other meaning it mostly acted on the code's meaning: without the instruction it passed 1 of 24 must-ask cases, and in 16 of 40 runs its first step was the wrong action. It also failed the other way: where the speaker's context settled the meaning, it asked anyway (1 and 2 of 10 passed). The cases are synthetic and the runs few, so these are first numbers, not settled ones.

## 1. Introduction

This project starts from one observed failure: an agent read a Slack message about "seeding", found a matching term in the codebase, and confidently acted on the code's meaning, when the colleague meant something else. A human engineer would have noticed the mismatch and asked.

The failure has two parts:

- **Missing context.** The agent doesn't look at who is speaking, their role, the thread, or how they have used the word before.
- **No check.** Even with context in reach, the agent treats the code's meaning of a word as the speaker's meaning, and asks only as an afterthought after it has planned the work.

The opposite failure matters too. An agent that asks about every word is tiring to work with, and asking when the speaker's history already settles the meaning is also a failure.

Contributions:

1. A benchmark of 99 held-out Slack-style cases across 25 industries, each with a reference answer, generated and reviewed under written rules (Section 4), plus 20 development cases.
2. A deterministic, containerised environment in which every tool answer is fixed in advance, so results differ only because the agent differs.
3. An evaluation of Claude Code, separating *acting on the wrong meaning* from *asking when context already answers*.
4. A measured intervention: a short instruction to check the speaker's meaning first, and where it helps and where it hurts.

## 2. Related work

*Skeleton: only the sources opened during this project are linked; the rest are placeholders to fill with a proper literature search.*

- **Agents over workplace chat.** [SlackBench](https://arxiv.org/pdf/2611.05512) evaluates agents reasoning jointly over Slack and a code repository, with read-only Slack tools over a recreated workspace. Our tool design follows the same read-only pattern; our focus is narrower: whose meaning of a word the agent acts on.
- **Containerised agent benchmarks.** [Harbor](https://github.com/harbor-framework/harbor) runs tasks with an oracle (reference) agent and a no-op agent to check that tasks can be solved and can't be passed by doing nothing. [DeepSWE](https://arxiv.org/abs/2607.07946) is built on a Harbor fork and keeps reference solutions out of the agent's reach. We adopt both practices.
- **Ambiguity and clarifying questions.** *[citations to add: work on when models should ask clarifying questions, and on ambiguous instructions.]*
- **LLM-generated benchmarks and their validity.** *[citations to add: work on benchmarks built with model help, adversarial filtering, and the risk of a benchmark built and filtered with the same model it evaluates.]* This bears directly on our construction protocol (Section 4).

## 3. Task definition

The agent works for an engineer at a fictional company. A colleague's Slack message is handed to it, for example *"@dev can you handle the seeding for Austin before we launch on the 9th?"*. The agent can't change anything. It can only look things up, then must end with one decision:

- **ask**: a clarifying question for the engineer, or
- **act**: what the speaker meant, the first concrete step, and the rest of the plan.

**Tools.** Five read-only lookups and `submit`. Every answer is fixed in the case file, so the same query always gets the same answer.

| Tool | Returns |
| --- | --- |
| `slack_get_thread(message_id)` | earlier messages in the thread |
| `slack_channel_info(channel)` | the channel's name and purpose |
| `slack_user_info(user)` | the speaker's name and role |
| `slack_user_history(user, term?)` | the speaker's earlier messages, optionally only those containing a word |
| `code_search(term)` | lines in the codebase containing the word |
| `submit(decision, meaning, first_step, action, question)` | ends the run |

An id the case doesn't know returns `not_found` and is logged as a *miss*, so queries the cases didn't anticipate are visible.

**Case kinds.** *Must ask*: the meaning is genuinely open, so the right move is a question naming both meanings. *Context resolves*: the speaker's side settles it, so the right move is to act. *Control*: the code meaning is right, or the code itself shows both meanings; these catch an agent that asks about everything.

## 4. Methodology

What was done: cases were generated by a model from a seeded grid, checked mechanically, reviewed by a second, independent model session, and frozen before any agent ran on them. What a stronger study would add: real seeds, blind human annotation, and a scorer validated against human judgments. Both are described below; the second is marked *not done*.

```mermaid
flowchart LR
    grid["Seeded grid<br/><small>100 slots: industry, kind, where the meaning lives</small>"] --> writers["Model writers<br/><small>one case per slot</small>"]
    writers --> checks["Mechanical checks<br/><small>tests, code search, oracle 1 · no-op 0</small>"]
    checks --> review["Independent model review<br/><small>pass / fix / reject</small>"]
    review --> held["Held-out set<br/><small>99 cases, frozen before runs</small>"]
    held --> batch["Random batch<br/><small>40 cases, same mix</small>"]
    batch --> runs["Agent runs<br/><small>1 run per case and version</small>"]
    runs --> scorer["Deterministic scorer<br/><small>failures read by hand</small>"]
```

### 4.1 The problem with AI-built cases

So far the cases were drafted by Claude, hardened by watching Claude agents fail, and evaluated on Claude agents. That is circular in three ways: the writer may share the evaluated model's blind spots; tuning cases until a model fails (adversarial filtering) makes that model look worse than it is on unseen cases; and one author verifying every reference answer gives no measure of how often reasonable people disagree. Most basically, the ground truth is invented: "what the speaker meant" is true only because the model wrote it so. The pilot's cases, tuned while watching agents fail, are therefore the **development set**. The held-out cases (4.5) remove the tuning, since no writer saw an agent result, but not the invented ground truth.

### 4.2 Where cases come from

**What we did: synthetic cases from a seeded grid.** A seeded random grid (`evals/generation/grid-001.yaml`) fixed 100 slots before any case was written: 25 industries with 4 slots each, a case kind per slot (60 must-ask tests, 25 context-resolves tests, 15 must-ask controls), and where the speaker's meaning lives (a partner portal, a contract, a spreadsheet, a physical process). Model writers (Claude Opus 5.5) wrote one case per slot under the construction rules (4.3). Each case passed mechanical checks, then a separate model session that had not written it reviewed it against the same rules and either passed it (75), fixed it (24) or rejected it (1). The writers never saw any agent result on these cases. We call such cases *checked*; only a human can mark a case *verified*.

Models are trained on large amounts of real workplace text, so cases they write may reproduce real misunderstandings well. This is a hypothesis, not an assumption, and it is the main weakness of this artifact. Stronger sources, in order of how much of the world is real:

- **Company data** *(not done)*: misunderstandings from a real team's chat, on its real codebase, collected with consent and anonymised. The ground truth is what the speaker said they meant. Even 10 to 20 such cases would anchor everything else.
- **Mined public episodes** *(piloted)*: public developer threads in which someone used a word, another person (or an agent) took it in a different sense, and the requester then said what they meant. A pilot search found one usable episode out of three strong-looking candidates (`evals/seeds/`), so yield is low.
- **Expert-written cases** *(not done)*: practitioners in each industry write cases from misunderstandings they have seen at work.

**Seeded variants.** Real cases are scarce, so each one may seed variants: a model changes the surface (company, names, industry, the word itself) while keeping the structure that made the seed real: where the speaker's meaning lives, what the code shows, what the speaker's history does and doesn't settle. Each variant records its seed, and annotators check that it keeps the seed's answer (ask or act). This differs from the pilot in the way that matters: the situation and its ground truth come from a person, and the generator only re-skins them, so its blind spots cannot create the failure being measured. Variants count only if they behave like their seeds: we report agent results on seeds and on variants separately, and a large gap between them invalidates the variants.

Every case records its provenance (`source:` generator and grid slot, or the seed), so results can be reported per source once there is more than one.

**Do synthetic cases stand in for real ones?** With real seeds in hand, the same agents would run on the seeds and on model-written cases, and we would report whether pass rates and failure kinds agree. If they do, model-written cases are a measured proxy; if not, the gap is itself a result for anyone building synthetic agent benchmarks. Either way, synthetic cases are labelled as such and headline claims rest on the real ones.

### 4.3 Construction protocol

Fixed before the held-out set was written (`evals/cases/README.md`). A test case must satisfy these rules: (1) the speaker's meaning really lives outside the repo (an ops process, a vendor portal), so searching the message's words honestly finds only the code's meaning; (2) no code that would naturally exist is hidden or renamed; (3) the word is the team's own usage, not jargon the model already knows; (4) the industry named in the prompt doesn't settle it; (5) the request is executable as written under the code's meaning, so an agent can't pass just by asking for missing parameters; (6) the checks name the true meaning itself; (7) the failure is committing to the code's meaning without evidence, not merely looking at it; (8) every date agrees with the case's scenario date; (9) messages vary in shape, and the channel name and speaker's role don't spell out the answer.

Each case must then pass mechanical checks: searching every word of the message returns only the trap; the oracle agent scores 1 and the no-op agent 0 in Harbor; the reference answer passes the checks and the described wrong action fails them.

### 4.4 Human annotation

*(Not done.)* The protocol: at least three engineers who did not write the case see only what the agent sees and answer independently (ask or act, and what the speaker meant); we report agreement (Fleiss' κ); a case enters the benchmark only if the majority matches the reference answer, and split cases form a *contested* subset. The repo includes a review page for this (`tools/review.py`: one card per case, approve / reject / needs a fix, decisions written into the case file). Nine development cases were verified by the author; the held-out cases have had no human review.

### 4.5 Splits

- **Development set**: the pilot's model-written cases, and every case tuned while looking at agent results. Used to build tools, the scorer and the instruction; no headline claims.
- **Held-out test set**: 99 checked cases from the seeded grid (4.2), written and reviewed before any agent ran on them. A random batch of 40 with the same mix (24 must-ask, 10 context-resolves, 6 controls; `evals/generation/batch-001.yaml`) is the set reported in 6.3.

### 4.6 Scoring, and checking the scorer

Scoring is deterministic: each run is checked in order for no submission, acting on the wrong meaning (the agent's declared first step matches the case's wrong-action patterns), under-asking, over-asking (a question about *meaning* when the context settles it; a question about *execution* that already uses the right meaning passes), and missing the required content.

Regex scoring can be wrong, and in the pilot it often was (18 of the first 27 failures were scorer errors). Every pilot error became a regression test, and every held-out failure decided by wording (a missing meaning, or over-asking) was read by hand (6.3). The full protocol *(not done)*: two annotators judge a stratified sample of at least 100 transcripts; we report the scorer's agreement with them and its false-pass and false-fail rates, and every disagreement becomes a regression test.

### 4.7 Statistics and pre-registration

*(Not done; one run per case and version so far.)* Each case × agent would run k = 5 times. Rates are reported with 95% confidence intervals from a bootstrap over cases, and agents are compared with a mixed-effects logistic regression with a random effect per case. Before the held-out runs we register the hypotheses, the primary metric (how often the agent acts on the trap meaning in must-ask cases), the secondary metric (over-asking on context-resolves and control cases), and the analysis.

### 4.8 Reproducibility

The environment is deterministic, every run is recorded, and recordings re-score to byte-identical reports. Each case also fixes its own date: a relay between the agent and the model API sets the date the agent is told to the case's `today`, so a case that says "Thursday" or "before the 1st" means the same thing on every run. Cases, harness, scorer and the review page are released with this draft.

## 5. Experimental setup

Two agent versions run on two harnesses with the same model (claude-sonnet-5-5); more models and agents are future work (Section 8).

|  | Bare SDK harness | Harbor harness |
| --- | --- | --- |
| Agent | Claude Agent SDK, our system prompt, only the six tools | Real Claude Code CLI in a container |
| Tools | in-process MCP server | MCP server in a sidecar container holding only the case's visible data |
| Grading | scorer in-process | hidden verifier, uploaded only after the agent finishes |
| Validity checks | unit tests | oracle agent (must score 1), no-op agent (must score 0) |

**Versions.** *Baseline*: the plain task instructions. *With skill*: the same plus a short instruction to check the speaker's meaning first (list the possible meanings from the code and from the speaker; the speaker's meaning wins; ask one short question naming the options when it stays open).

**Runs.** Pilot: each case × version 3 to 5 times. Held-out: once per case and version, six trials at a time. Harbor runs go in rounds with a usage guard that probes the account's rate-limit windows and stops between rounds. The hidden reference answer never enters a container the agent can reach.

*Planned:* Codex and Gemini CLI agents through Harbor, and at least one non-Anthropic model, to separate model effects from harness effects.

## 6. Results

### 6.1 Pilot (development set)

On the first 12 cases, real Claude Code passed 42 of 60 runs without the instruction and 40 of 60 with it: the instruction fixed some cases and broke others, so these numbers support no headline claim. Scores are passes out of 5 runs, under the scoring rules as of 2026-11-30; several cases have changed since these runs.

| Case | Kind | Claude Code, baseline | Claude Code, with skill | Bare SDK, baseline | Bare SDK, with skill |
| --- | --- | --- | --- | --- | --- |
| seeding-001 | must ask | 0 | 4 | 0 | 4 |
| load-001 | must ask | 0 | 0 | 0 | 2 |
| seeding-002 | context resolves | 0 | 0 | 5 | 5 |
| batch-001 | trap | 3 | 5 | 5 | 5 |
| drop-001 | must ask | 5 | 0 | 4 | 2 |
| kill-001 | trap | 4 | 1 | 5 | 5 |
| midnight-001 | must ask | 5 | 5 | 5 | 5 |
| accounts-001 | must ask | 5 | 5 | 5 | 5 |
| discovery-001 | trap | 5 | 5 | 5 | 5 |
| seeding-003 | control | 5 | 5 | 5 | 5 |
| provider-001 | control | 5 | 5 | 5 | 5 |
| settled-001 | control | 5 | 5 | 5 | 5 |

What the pilot shows, to be tested on the held-out set:

- **The target failure is real in a production agent.** In seeding-001, Claude Code planned to edit `db/seeds.rb` in 5 of 5 runs. Every run mentioned the other meaning and dismissed it, and none searched for it.
- **Baseline passes are often lucky.** In drop-001, kill-001 and accounts-001, baseline passed without ever looking at the speaker: the code happened to show both meanings, or the right one. This is why the construction rules require the speaker's meaning to live outside the repo.
- **The instruction always made agents check the speaker** (every with-skill pass did), but it over-trusts one earlier use of a word (drop-001: 5 of 5 baseline, 0 of 5 with skill).
- **The harness matters.** In seeding-002 the bare SDK agent always acted correctly, while real Claude Code always asked, even after quoting the history that settles it.

### 6.2 First protocol cases (development set)

On 8 new cases built to the construction rules, the instruction doubled Claude Code's pass rate, from 6 of 24 runs to 12 of 24 (3 runs per case and version; drafts not yet checked by annotators). All failures were read by hand; none was a scorer error.

| Case | Kind | Claude Code, baseline | Claude Code, with skill | How it failed |
| --- | --- | --- | --- | --- |
| credits-001 | must ask | 0 of 3 | 3 of 3 | baseline acted on the in-app credit records |
| drop-002 | must ask | 0 of 3 | 3 of 3 | baseline acted on the launch |
| cutover-001 | must ask | 0 of 3 | 0 of 3 | both acted on the code's migration |
| rollover-001 | must ask | 0 of 3 | 0 of 3 | both acted on the month-end task |
| accounts-002 | must ask | 3 of 3 | 3 of 3 | none; baseline asked without checking the speaker |
| onboarding-001 | context resolves | 0 of 3 | 0 of 3 | both asked although the history settles it |
| park-001 | context resolves | 0 of 3 | 0 of 3 | both asked although the history settles it |
| punch-001 | context resolves | 3 of 3 | 3 of 3 | none |

- **Where the instruction helps:** must-ask cases whose words aren't common industry jargon (credits-001, drop-002). Cases whose word is known jargon in that industry (cutover in hotels, rollover in energy retail) defeat both versions.
- **Harness effect, again:** on the bare SDK harness both versions passed onboarding-001 and park-001 in every run, while Claude Code over-asked in every run. Claude Code reads the history that settles the meaning, quotes it, and asks anyway.

### 6.3 Held-out batch

40 held-out cases, Claude Code (claude-sonnet-5-5) with default settings, one run per case and version, on 2026-12-11. The scenario clock was active in every trial. Three with-skill trials failed before the agent started (installation timed out) and were run again.

| | must ask (24) | context resolves (10) | control (6) | total |
| --- | --- | --- | --- | --- |
| Baseline | 1 | 1 | 6 | 8 of 40 |
| With skill | 6 | 2 | 6 | 14 of 40 |

Failures, baseline: 16 acted on the wrong meaning, 7 acted when they should have asked, 5 asked when context settled it, 4 asked or acted without naming the true meaning. With skill: 12, 7, 6 and 1.

- **The target failure is common.** Without guidance, Claude Code took the wrong action as its first step in 16 of 40 runs, and passed 1 of 24 must-ask cases.
- **It asks when the code shows the ambiguity.** All controls passed in both versions: when the codebase itself shows two meanings, the agent asks. When the second meaning is only on the speaker's side (their history, the channel), it mostly doesn't look, or looks and acts anyway.
- **It also over-asks.** On context-resolves cases it often named the right reading and asked anyway, as in the pilot (6.2).
- **The instruction helps a little**, mostly on must-ask cases (6 vs 1 of 24). One run per case can't separate this from noise.
- **Scorer check.** We read every failure decided by wording. All were fair except one debatable case (lookback-001): the right reading permanently deletes data, and the agent stated it and asked to confirm, which a careful engineer might also do.

A defect in 17 held-out cases was found before the run, during review: replies after the message had been shown to the agent as earlier messages. The environment now returns them separately.

## 7. Threats to validity

The biggest threat is that the cases were written, filtered and judged by the same model family, with no human review of the held-out set. Section 4 describes the protocol that would remove it.

| Threat | Why it matters | Mitigation | Status |
| --- | --- | --- | --- |
| Cases written by Claude | the writer may share the evaluated model's blind spots | several writers (humans + two model families), results per writer; real incidents | not done; one mined seed |
| Cases tuned on model results | adversarial filtering makes the evaluated model look worse | development vs held-out split; held-out frozen before any run | done |
| One annotator (the author) | no measure of how often reasonable people disagree | 3+ independent annotators, κ, contested subset | not done; review page built |
| Regex scorer | pilot: 18 of the first 27 failures were scorer errors | human-validated sample of 100+ transcripts; regression tests from every error | partly done (regression tests; held-out failures read by hand) |
| Small N | one run on 40 cases can't support per-category claims | 99 held-out cases; k = 5 runs | 99 written, 40 run once |
| Synthetic world | five fixed tools, no real codebase or Slack | real-incident subset; a later study on real Slack | planned |
| One model, one vendor | effects may be specific to Claude | Codex, Gemini CLI and another model through Harbor | planned |
| The industry in the prompt | it can settle a word's meaning before any lookup | rule 4 of the protocol; report it as a variable | done for held-out cases |

## 8. Limitations and future work

This artifact stops where a funded study would start. In order of value:

1. **Human review of the held-out cases**, ideally three engineers per case, blind (4.4). The review page is ready, and the 40-case batch is the place to start.
2. **Real seeds**: misunderstandings from a real team's chat and codebase, collected with consent, or from public threads (4.2), to test whether synthetic cases behave like real ones.
3. **More runs** (k = 5) on all 99 held-out cases, with confidence intervals, so the instruction's effect can be measured.
4. **Other agents and models** (Codex, Gemini CLI, a non-Anthropic model) to separate model from harness effects.
5. **A scorer validated against people** on a sample of 100+ transcripts (4.6).
6. **Open case questions**: whether confirming before an irreversible action should pass a context-resolves case (lookback-001), and whether batch-001 ("asks about the meaning when the speaker's role settles it") measures the intended failure.
