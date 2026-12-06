# Whose Meaning? Do Coding Agents Check What a Slack Speaker Meant

Draft · last updated 2026-11-30

## Status of this draft

This is a working draft, written alongside the experiments in the `slack-context` repo. The numbers in Results come from a **pilot on a development set**, not the final study. The Methodology section describes the protocol the final study must follow, and parts of it have not been carried out yet; those parts are marked *planned*.

## Abstract

Coding agents increasingly act on requests written in team chat, where people use words in their team's own sense: to a city launch lead, "seeding" means getting service providers signed up, while the codebase has a `db/seeds.rb`. We study whether agents check what the *speaker* meant before acting on what the word means in the *code*. We build a benchmark of Slack-style requests across many industries. Each case pairs a deterministic tool environment (Slack lookups and code search with pre-written answers) with a human-verified reference answer: either a short clarifying question or the correct action. We run the cases as containerised tasks in Harbor with real agents.

In a pilot, Claude Code acted on the codebase meaning in 5 of 5 runs of our clearest case, and a short "check the speaker first" instruction raised that case to 4 of 5 [pilot numbers, development set]. The pilot also shows the opposite failure, asking when the speaker's own history already settles the meaning. *Final numbers pending the protocol in Section 4.*

## 1. Introduction

This project starts from one observed failure: an agent read a Slack message about "seeding", found a matching term in the codebase, and confidently acted on the code's meaning, when the colleague meant something else. A human engineer would have noticed the mismatch and asked.

The failure has two parts:

- **Missing context.** The agent doesn't look at who is speaking, their role, the thread, or how they have used the word before.
- **No check.** Even with context in reach, the agent treats the code's meaning of a word as the speaker's meaning, and asks only as an afterthought after it has planned the work.

The opposite failure matters too. An agent that asks about every word is tiring to work with, and asking when the speaker's history already settles the meaning is also a failure.

Contributions (planned):

1. A benchmark of human-verified Slack-style cases across many industries, each with a reference answer, built under a written protocol (Section 4).
2. A deterministic, containerised environment in which every tool answer is fixed in advance, so results differ only because the agent differs.
3. An evaluation of agents and harnesses, separating *acting on the wrong meaning* from *asking when context already answers*.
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

The benchmark's claims rest on humans, not on the model that helped write the cases: every reference answer is checked by independent annotators, final results come only from a held-out set frozen before any agent saw it, and the scorer itself is validated against human judgments.

```mermaid
flowchart LR
    company["Company data<br/><small>real Slack + repo, consented</small>"] --> seeds
    mined["Mined public episodes<br/><small>speaker later clarified</small>"] --> seeds
    experts["Expert-written<br/><small>from incidents they saw</small>"] --> seeds
    seeds["Real seeds<br/><small>ground truth = what the speaker meant</small>"] --> variants["Seeded variants<br/><small>surface changed, structure kept</small>"]
    seeds --> checks
    variants --> checks
    checks["Mechanical checks<br/><small>oracle 1 · no-op 0</small>"] --> annot["Human annotation<br/><small>3+ blind, agreement κ</small>"]
    annot --> held["Held-out set<br/><small>frozen before runs</small>"]
    held --> runs["Agent runs<br/><small>k = 5 runs per agent</small>"]
    runs --> scorer["Scorer<br/><small>checked vs humans</small>"]
    scorer --> results["Results<br/><small>per source, pre-registered</small>"]
```

Every benchmark case starts from something a real person meant. Real seeds, and variants generated from them, pass mechanical checks and blind human annotation, and only the frozen held-out set produces headline numbers. The model-written cases of the pilot are kept as the development set (4.5).

### 4.1 The problem with AI-built cases

So far the cases were drafted by Claude, hardened by watching Claude agents fail, and evaluated on Claude agents. That is circular in three ways: the writer may share the evaluated model's blind spots; tuning cases until a model fails (adversarial filtering) makes that model look worse than it is on unseen cases; and one author verifying every reference answer gives no measure of how often reasonable people disagree. Most basically, the ground truth is invented: "what the speaker meant" is true only because the model wrote it so. Everything built that way is therefore labelled the **development set**, and no headline claim is made on it.

### 4.2 Where cases come from: real seeds first

The pilot generated cases from scratch: a model invented the company, the word, the history, the codebase *and* what the speaker meant. No amount of annotation fixes that, because annotators can only judge whether the story is plausible; nobody ever meant it. The benchmark therefore starts from real data, in three sources ordered by how much of the world is real:

- **Company data** *(strongest; sought)*: misunderstandings from a real team's chat, on its real codebase, collected with consent and anonymised. The speaker, their history, the repository and the outcome are all real, and the ground truth is what the speaker said they meant. Even 10–20 such cases anchor everything else, and an engineer from that team can say which reading a colleague would have taken.
- **Mined public episodes** *(in progress)*: public developer threads (issue trackers, public chat archives) in which someone used a word, another person took it in a different sense, and the requester then said what they meant. The repository at that commit, the requester's earlier messages and the clarification are all real. We take only threads written after the evaluated models' training cutoffs, so no model can have memorised the answer.
- **Expert-written cases** *(planned)*: practitioners in each industry write cases from misunderstandings they have seen at work, without seeing any model output. They supply the domain knowledge a model writer lacks: what a "drop", a "cutover" or "credits" means to their team and what the code would show.

**Seeded variants.** Real cases are scarce, so each one may seed variants: a model changes the surface (company, names, industry, the word itself) while keeping the structure that made the seed real: where the speaker's meaning lives, what the code shows, what the speaker's history does and doesn't settle. Each variant records its seed, and annotators check that it keeps the seed's answer (ask or act). This differs from the pilot in the way that matters: the situation and its ground truth come from a person, and the generator only re-skins them, so its blind spots cannot create the failure being measured. Variants count only if they behave like their seeds: we report agent results on seeds and on variants separately, and a large gap between them invalidates the variants.

Every case records its provenance (company, mined, expert, or variant of which seed), and results are reported per source.

**Do synthetic cases stand in for real ones?** Models are trained on large amounts of real workplace text, so cases they write may reproduce real misunderstandings well enough to scale a benchmark. We treat this as a hypothesis, not an assumption: the same agents run on the real seeds and on model-written cases, and we report whether pass rates and failure kinds agree. If they do, model-written cases are a measured proxy; if not, the gap is itself a result for anyone building synthetic agent benchmarks. Either way, synthetic cases are labelled as such and headline claims rest on the real ones.

### 4.3 Construction protocol

Fixed before the held-out set is written. A test case must satisfy four rules: (1) the speaker's meaning really lives outside the repo (an ops process, a vendor portal), so searching the message's words honestly finds only the code's meaning; (2) no code that would naturally exist is hidden or renamed; (3) the word is the team's own usage, not jargon the model already knows; (4) the industry named in the prompt doesn't settle it.

Each case must then pass mechanical checks: searching every word of the message returns only the trap; the oracle agent scores 1 and the no-op agent 0 in Harbor; the reference answer passes the checks and the described wrong action fails them.

### 4.4 Human annotation

*(planned)* At least three engineers who did not write the case see only what the agent sees and answer independently: ask or act, and what the speaker meant. We report agreement (Fleiss' κ). A case enters the benchmark only if the majority matches the reference answer; cases where annotators split are kept as a labelled *contested* subset, since disagreement is itself informative. The same annotators also solve the cases with the same tools, giving a human reference rate. *(So far: one annotator, the author.)*

### 4.5 Splits

- **Development set**: the pilot's model-written cases, and every case tuned while looking at agent results. Used to build tools, the scorer and the instruction; no headline claims.
- **Held-out test set** *(planned)*: real seeds and their variants (4.2), annotated, and frozen before any agent runs on it. Headline numbers come only from here.

### 4.6 Scoring, and checking the scorer

Scoring is deterministic: each run is checked in order for no submission, acting on the wrong meaning (the agent's declared first step matches the case's wrong-action patterns), under-asking, over-asking (a question about *meaning* when the context settles it; a question about *execution* that already uses the right meaning passes), and missing the required content.

Regex scoring can be wrong, and in the pilot it often was (18 of the first 27 failures were scorer errors). So *(planned)* two annotators judge a stratified sample of at least 100 transcripts; we report the scorer's agreement with them and its false-pass and false-fail rates, and every disagreement becomes a regression test.

### 4.7 Statistics and pre-registration

*(planned)* Each case × agent runs k = 5 times. Rates are reported with 95% confidence intervals from a bootstrap over cases, and agents are compared with a mixed-effects logistic regression with a random effect per case. Before the held-out runs we register the hypotheses, the primary metric (how often the agent acts on the trap meaning in must-ask cases), the secondary metric (over-asking on context-resolves and control cases), and the analysis.

### 4.8 Reproducibility

The environment is deterministic, every run is recorded, and recordings re-score to byte-identical reports. Each case also fixes its own date: a relay between the agent and the model API sets the date the agent is told to the case's `today`, so a case that says "Thursday" or "before the 1st" means the same thing on every run. Cases, harness, scorer, recordings and annotation guidelines will be released.

## 5. Experimental setup

Two agent versions run on two harnesses with the same model (claude-sonnet-5-5); more models and agents are *planned*.

|  | Bare SDK harness | Harbor harness |
| --- | --- | --- |
| Agent | Claude Agent SDK, our system prompt, only the six tools | Real Claude Code CLI in a container |
| Tools | in-process MCP server | MCP server in a sidecar container holding only the case's visible data |
| Grading | scorer in-process | hidden verifier, uploaded only after the agent finishes |
| Validity checks | unit tests | oracle agent (must score 1), no-op agent (must score 0) |

**Versions.** *Baseline*: the plain task instructions. *With skill*: the same plus a short instruction to check the speaker's meaning first (list the possible meanings from the code and from the speaker; the speaker's meaning wins; ask one short question naming the options when it stays open).

**Runs.** Each case × version runs 5 times. Harbor runs went in rounds of 24 trials, four at a time, with a usage guard that probes the account's rate-limit windows and stops between rounds. The hidden reference answer never enters a container the agent can reach.

*Planned:* Codex and Gemini CLI agents through Harbor, and at least one non-Anthropic model, to separate model effects from harness effects.

## 6. Pilot results (development set)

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

### 6.2 First protocol cases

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

## 7. Threats to validity

The biggest threat today is that the cases were written, filtered and judged by the same model family and one author; the protocol in Section 4 exists to remove it.

| Threat | Why it matters | Mitigation | Status |
| --- | --- | --- | --- |
| Cases written by Claude | the writer may share the evaluated model's blind spots | several writers (humans + two model families), results per writer; real incidents | planned |
| Cases tuned on model results | adversarial filtering makes the evaluated model look worse | development vs held-out split; held-out frozen before any run | planned |
| One annotator (the author) | no measure of how often reasonable people disagree | 3+ independent annotators, κ, contested subset | planned |
| Regex scorer | pilot: 18 of the first 27 failures were scorer errors | human-validated sample of 100+ transcripts; regression tests from every error | partly done (regression tests) |
| Small N | 12 pilot cases can't support per-category claims | target 60–100 held-out cases | in progress |
| Synthetic world | five fixed tools, no real codebase or Slack | real-incident subset; a later study on real Slack | planned |
| One model, one vendor | effects may be specific to Claude | Codex, Gemini CLI and another model through Harbor | planned |
| The industry in the prompt | it can settle a word's meaning before any lookup | rule 4 of the protocol; report it as a variable | done for new cases |

## 8. Open decisions and next steps

The protocol needs three things only the authors can provide: annotators, real incidents, and a target venue.

- [ ] **Annotators:** who are the 3+ engineers outside the project who will label cases blind? Roughly 5 minutes per case.
- [ ] **Company data:** can misunderstandings from a real team's Slack and codebase be collected, with consent and anonymised? Even 10–20 would anchor everything else and seed variants.
- [ ] **Domain experts:** who can write cases from incidents in their own industry (and judge variants of them)?
- [ ] **Venue and scale:** a workshop paper (about 30 held-out cases) or a main-conference paper (60–100 cases, several agents)? This sets the annotation budget.
- [ ] **Other agents and models:** which to include (Codex, Gemini CLI, another model), given usage limits.
- [ ] **batch-001:** does "asks about the meaning when the speaker's role settles it" count as the intended failure?
- [ ] **Freeze the protocol:** agree the four construction rules and the scoring rules, then write the held-out set without looking at any agent results.
- [ ] **Pre-register** hypotheses and the analysis before the held-out runs.
