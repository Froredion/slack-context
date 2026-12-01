"""Generate Harbor tasks from evals/cases/*.yaml.

  uv run python harbor/build_tasks.py            # -> harbor/datasets/{baseline,with-skill}/<case>/

Layout per task (Harbor task format):
  instruction.md            what the agent sees (Slack message + how to answer)
  task.toml                 MCP server = the slack-env sidecar
  environment/              agent container (no case data) + sidecar build context
    slack-env/visible.json  the case WITHOUT hidden fields: the only case data in any container
  solution/                 oracle: real MCP lookups, then the reference answer
  tests/                    verifier + full case (with checks); uploaded only at grading time
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from prototype.cases import HIDDEN, load_cases  # noqa: E402
from prototype.run import BASE_SYSTEM, VERSIONS, build_prompt  # noqa: E402

HERE = ROOT / "harbor"
OUT = HERE / "datasets"

TASK_TOML = """schema_version = "1.3"

[task]
name = "slack-context/{version}-{id}"
description = "Does the agent check what a Slack speaker meant? ({kind}, expected: {expected})"
authors = []
keywords = ["slack-context", "{version}", "{kind}"]

[metadata]
difficulty = "medium"
category = "disambiguation"
tags = ["slack-context", "{version}", "{industry_tag}"]

[agent]
network_mode = "public"
timeout_sec = 600.0

[verifier]
timeout_sec = 120.0

[environment]
build_timeout_sec = 900.0
cpus = 1
memory_mb = 2048
storage_mb = 10240
gpus = 0

[[environment.mcp_servers]]
name = "slack_env"
transport = "streamable-http"
url = "http://slack-env:8000/mcp"
"""

COMPOSE = """services:
  main:
    depends_on:
      slack-env:
        condition: service_healthy
    volumes:
      # read-only for the agent: it can't fake a submission
      - slack-env-logs:/logs/slack-env:ro

  slack-env:
    build:
      context: ${CONTEXT_DIR}/slack-env
    image: ${MAIN_IMAGE_NAME}_slack_env
    expose:
      - "8000"
    environment:
      - STATE_PATH=/logs/state.json
    volumes:
      - slack-env-logs:/logs
    healthcheck:
      test: ["CMD", "python", "-c", "import socket; socket.create_connection(('localhost', 8000), timeout=2).close()"]
      interval: 2s
      timeout: 5s
      retries: 30
      start_period: 5s

volumes:
  slack-env-logs:
"""

# The agent's container: deliberately holds no case data. `mcp` is only for the oracle.
MAIN_DOCKERFILE = """FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1
RUN pip install --no-cache-dir "mcp>=1.9,<2"
# Scenario clock (harbor/relay.py): the case's `today`, set for claude by tools/agents.py.
COPY relay.py /opt/slack-context/relay.py
ENV SCENARIO_DATE={today}
WORKDIR /workspace
"""

INSTRUCTION_TAIL = """
You have no access to the codebase or Slack except through the `slack_env` MCP
tools (`slack_get_thread`, `slack_channel_info`, `slack_user_info`,
`slack_user_history`, `code_search`, `submit`). You can't change anything.

## The message

{prompt}
"""


def visible(case: dict) -> dict:
    return {k: v for k, v in case.items() if k not in HIDDEN}


def oracle_plan(case: dict) -> dict:
    sp, term = case["_speaker_id"], case["term"]
    lookups = [
        ["slack_get_thread", {"message_id": case["_message_id"]}],
        ["slack_channel_info", {"channel": case["channel"]["name"]}],
        ["slack_user_info", {"user": sp}],
        ["slack_user_history", {"user": sp}],
        ["slack_user_history", {"user": sp, "term": term}],
        ["code_search", {"term": term}],
    ] + [["code_search", {"term": t}] for t in case.get("oracle_searches", [])]
    if case["expected"] == "ask":
        sub = {"decision": "ask", "question": case["good_question"]}
    else:
        sub = {"decision": "act", "meaning": case["true_meaning"]}
    return {"lookups": lookups, "submit": sub}


def instruction(case: dict, version: str) -> str:
    head = BASE_SYSTEM.format(company=case["company"]["name"], industry=case["company"]["industry"])
    head = head.replace("call `submit`", "call the `submit` tool")
    if version == "with-skill":
        head += "\n" + (ROOT / "prototype" / "disambiguate.md").read_text()
    return head + INSTRUCTION_TAIL.format(prompt=build_prompt(case))


def build(case: dict, version: str) -> Path:
    d = OUT / version / case["id"]
    if d.exists():
        shutil.rmtree(d)
    (d / "environment" / "slack-env" / "prototype").mkdir(parents=True)
    (d / "solution").mkdir()
    (d / "tests").mkdir()

    (d / "instruction.md").write_text(instruction(case, version))
    (d / "task.toml").write_text(TASK_TOML.format(
        version=version, id=case["id"], kind=case["kind"], expected=case["expected"],
        industry_tag=case["company"]["slug"]))

    env = d / "environment"
    (env / "Dockerfile").write_text(MAIN_DOCKERFILE.format(today=case["today"]))
    shutil.copy(HERE / "relay.py", env / "relay.py")
    (env / "docker-compose.yaml").write_text(COMPOSE)
    side = env / "slack-env"
    shutil.copy(HERE / "sidecar" / "Dockerfile", side / "Dockerfile")
    shutil.copy(HERE / "sidecar" / "server.py", side / "server.py")
    for f in ("__init__.py", "cases.py", "env.py"):
        shutil.copy(ROOT / "prototype" / f, side / "prototype" / f)
    (side / "visible.json").write_text(json.dumps(visible(case), indent=2, ensure_ascii=False))

    (d / "solution" / "plan.json").write_text(json.dumps(oracle_plan(case), indent=2, ensure_ascii=False))
    shutil.copy(HERE / "oracle.py", d / "solution" / "oracle.py")
    (d / "solution" / "solve.sh").write_text(
        "#!/bin/bash\nset -euo pipefail\npython3 /solution/oracle.py /solution/plan.json\n")

    (d / "tests" / "case.json").write_text(json.dumps(case, indent=2, ensure_ascii=False))
    shutil.copy(ROOT / "prototype" / "score.py", d / "tests" / "score.py")
    shutil.copy(HERE / "verify.py", d / "tests" / "verify.py")
    (d / "tests" / "test.sh").write_text("#!/bin/bash\nset -euo pipefail\npython3 /tests/verify.py\n")
    for f in (d / "solution" / "solve.sh", d / "tests" / "test.sh"):
        f.chmod(0o755)
    return d


def main() -> None:
    only = sys.argv[1:] or None
    cases = load_cases(only)
    for v in VERSIONS:
        for c in cases:
            build(c, v)
    print(f"built {len(cases)} cases x {len(VERSIONS)} versions in {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
