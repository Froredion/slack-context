# slack-context

AI research: make an agent read Slack the way a careful teammate does —
**confirm what the other person means before acting on it.**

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

See [PROPOSAL.md](PROPOSAL.md) for the plan.

## Prototype: deterministic eval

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
inf uv run python tools/harbor_rounds.py --rounds 3                  # Claude Code, usage-guarded
inf uv run python tools/harbor_rounds.py --rounds 3 --settings sdk   # same, with the bare-SDK settings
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

- `evals/cases/`: the cases, each with its own `checks:` (status `draft`
  until a human verifies it)
- `prototype/`: the environment, runner, scorer and `disambiguate.md` (the
  with-skill instructions)
- `tests/`: no-model tests. Each case's reference answer must pass its checks,
  and its `wrong_action` must count as a hard fail.
- `harbor/`: the task generator, sidecar MCP server, oracle and verifier
- `runs/`, `jobs/`: recordings (gitignored)
