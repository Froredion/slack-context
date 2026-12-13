# slack-context

A small research benchmark: do coding agents check what a Slack **speaker**
meant by a word before acting on what the word means in the **code**?

Write-up: [paper/paper.md](paper/paper.md) (a working draft).

## Results so far

40 held-out cases, Claude Code (claude-sonnet-5-5), one run per case and version
([details](docs/2026-12-11-batch-001-round1.md), paper §6.3):

| | must ask (24) | context resolves (10) | control (6) | total |
|---|---|---|---|---|
| baseline | 1 | 1 | 6 | 8/40 |
| with a "check the speaker first" skill | 6 | 2 | 6 | 14/40 |

When the code itself shows two meanings, the agent asks (controls). When the other
meaning is only on the speaker's side, it usually acts on the code's meaning. Where
the speaker's context settles the meaning, it often asks anyway.

**Limits:** the cases are model-written and model-reviewed (no human has verified the
held-out set), and each case ran once. Treat these as first numbers. Paper §8 lists
what a fuller study would add.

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

The original plan is in [docs/2026-11-27-proposal.md](docs/2026-11-27-proposal.md).

## How it works: a deterministic eval

Everything except the model is deterministic:

- **Environment** (`prototype/env.py`): the agent gets only lookup tools
  (`slack_get_thread`, `slack_channel_info`, `slack_user_info`,
  `slack_user_history`, `code_search`) and `submit`. The answer to every query
  comes from the case file, so the same query always gets the same answer.
  Unknown ids return `not_found` and are logged as **misses**, which show
  queries we didn't plan for.
- **Scoring** (`prototype/score.py`): plain regex checks per case, with no AI
  judge. The checks catch under-asking, over-asking, acting on the wrong
  meaning, and questions that don't cover the options.
- **The model** isn't deterministic, so each case runs `k` times and the
  report shows how often it passes. Each run is saved, and `--replay`
  re-scores the saved runs with no model calls and gives a byte-identical
  report.

```sh
uv sync
uv run pytest                                         # no model; checks env + every case's checks
uv run python -m prototype.run --case seeding-001 -k 1
uv run python -m prototype.run -k 5                   # all cases, baseline vs with-skill
uv run python -m prototype.run --replay runs/<dir>    # re-score a recording
```

Runs sign in through the Claude Code login (claude-agent-sdk) and need no API
key. The default model is `claude-sonnet-5-5` (change it with `--model`).

## Harbor (real agents, containers)

`harbor/build_tasks.py` turns every case into an upstream
[Harbor](https://github.com/harbor-framework/harbor) task, in two versions
(`baseline` and `with-skill`). Each task has:

- an **MCP sidecar** (`slack-env`) serving the deterministic environment. It
  only gets the *visible* case data, so no container the agent can reach ever
  holds `true_meaning` or the checks.
- `tests/`, uploaded only at grading time, with `score.py` and the full case.
  The verifier writes `reward.txt` (1 or 0) and `score.json`.
- `solution/`, the **oracle**: it does the lookups through the real MCP tools,
  then submits the reference answer.
- a shared volume for the call log, mounted **read-only** in the agent's
  container so the agent can't fake a submission.

```sh
uv tool install harbor
uv run python harbor/build_tasks.py                      # -> harbor/datasets/ (gitignored)
harbor run -p harbor/datasets/baseline --agent oracle -e docker -n 6 -o jobs   # must be 1.0
harbor run -p harbor/datasets/baseline --agent nop    -e docker -n 6 -o jobs   # must be 0.0
export CLAUDE_CODE_OAUTH_TOKEN=...                                      # from `claude setup-token`
uv run python tools/harbor_rounds.py --rounds 3                         # Claude Code, usage-guarded
uv run python tools/harbor_rounds.py --rounds 3 --settings sdk          # same, with the bare-SDK settings
uv run python tools/harbor_rounds.py --cases $(uv run python -m tools.review --ids) --rounds 1
```

Real agents run as `tools/agents.py` (not Harbor's stock `claude-code`), for two
reasons:

- **Scenario clock.** Each case has a `today:` date. Claude Code's API traffic goes
  through `harbor/relay.py`, which sets its "Today's date is …" line to that
  date, so a case reads the same on every run whatever day it runs.
  (`claude` hangs under libfaketime, so the OS clock can't be faked.)
  `tests/test_dates.py` keeps each case's calendar consistent with its `today`.
- **Settings.** `--settings sdk` starts the same `claude` with the flags
  `prototype/run.py` used: our system prompt instead of Claude Code's, and no
  built-in tools.

`harbor view jobs` opens the trajectories.

## Layout

- `evals/cases/`: the cases, each with its own `checks:`. 20 development cases
  and 99 held-out cases (`split: heldout`). Status: `draft`, `checked` (mechanical
  checks + an independent model reviewer), `verified` (by a human) or `rejected`.
  The rules for writing a case are in `evals/cases/README.md`.
- `evals/generation/`: the seeded grid the held-out cases were written from, the
  model review's findings, and `batch-001.yaml` (the random 40-case batch)
- `evals/seeds/`: real misunderstandings mined from public threads (a pilot)
- `tools/`: Harbor runner with a usage guard, reports, the case checker, and the
  human review page (`uv run python -m tools.review`: one card per case,
  approve / reject / needs a fix)
- `prototype/`: the environment, runner, scorer and `disambiguate.md` (the
  with-skill instructions)
- `tests/`: no-model tests. Each case's reference answer must pass its checks,
  and its `wrong_action` must count as a hard fail.
- `harbor/`: the task generator, sidecar MCP server, oracle and verifier
- `docs/`: dated lab notes from each step
- `paper/`: the write-up
- `runs/`, `jobs/`: recordings (gitignored)

## License

Code: [MIT](LICENSE). Cases, paper and notes: [CC BY 4.0](LICENSE-DATA.md).
