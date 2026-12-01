"""Harbor agents for slack-context: Claude Code on a fixed scenario clock.

ScenarioClockClaudeCode: Claude Code as shipped, except that its API traffic goes
through harbor/relay.py, which sets "Today's date is ..." to the case's `today`
(SCENARIO_DATE, baked into the agent image by harbor/build_tasks.py). Every run of
a case then sees the same date, whatever day it runs.

SdkSettingsClaudeCode: the same, started with the settings prototype/run.py used
(the "bare SDK" runs are the same `claude` program with different flags):
  - the instruction's head (our system prompt, plus the skill in with-skill)
    becomes `--system-prompt`, replacing Claude Code's default one;
  - only the rest (tool note + the Slack message) is sent as the user message;
  - `--tools ""` turns every built-in tool off (MCP tools stay);
  - no `--setting-sources=`: unlike the SDK's, it would also skip ~/.claude.json,
    where Harbor registers the slack_env MCP server. The trial's config dir is
    fresh, so there are no user settings to load anyway.

  harbor run ... --agent agents:ScenarioClockClaudeCode   (PYTHONPATH=tools)
"""
from __future__ import annotations

import shlex

from harbor.agents.installed.claude_code import ClaudeCode

RELAY_PORT = 8099
RELAY = "/opt/slack-context/relay.py"

# Start of harbor/build_tasks.py INSTRUCTION_TAIL: everything before it is the system prompt.
SPLIT = "\nYou have no access to the codebase or Slack except through"


def split_instruction(instruction: str) -> tuple[str, str]:
    head, sep, tail = instruction.partition(SPLIT)
    if not sep:
        raise ValueError("instruction has no INSTRUCTION_TAIL marker; rebuild the tasks")
    return head.rstrip() + "\n", (sep + tail).lstrip()


class ScenarioClockClaudeCode(ClaudeCode):
    _relay_up = False

    @staticmethod
    def name() -> str:
        return "claude-code-scenario-clock"

    async def run(self, instruction, environment, context) -> None:
        log = shlex.quote((self.environment_logs_dir / "relay.log").as_posix())
        await self.exec_as_agent(environment, command=(
            f"test -n \"$SCENARIO_DATE\" || {{ echo 'no SCENARIO_DATE: rebuild the tasks' >&2; exit 1; }}; "
            f"setsid nohup python3 {RELAY} {RELAY_PORT} {log} > /tmp/relay.out 2>&1 < /dev/null & "
            f"for i in $(seq 50); do python3 -c 'import socket; "
            f"socket.create_connection((\"127.0.0.1\", {RELAY_PORT}), 1)' 2>/dev/null && exit 0; "
            f"sleep 0.2; done; cat /tmp/relay.out >&2; exit 1"))
        self._relay_up = True
        await super().run(instruction, environment, context)

    async def exec_as_agent(self, environment, command, env=None, **kw):
        # Only the claude command goes through the relay; setup and installs don't need it.
        if self._relay_up and "claude --verbose" in command:
            env = {**(env or {}), "ANTHROPIC_BASE_URL": f"http://127.0.0.1:{RELAY_PORT}"}
        return await super().exec_as_agent(environment, command, env=env, **kw)


class SdkSettingsClaudeCode(ScenarioClockClaudeCode):
    _system_prompt: str = ""

    @staticmethod
    def name() -> str:
        return "claude-code-sdk-settings"

    def build_cli_flags(self) -> str:
        base = super().build_cli_flags()
        ours = (f"--system-prompt {shlex.quote(self._system_prompt)} "
                f'--tools ""')
        return f"{base} {ours}".strip()

    async def run(self, instruction, environment, context) -> None:
        self._system_prompt, message = split_instruction(instruction)
        await super().run(message, environment, context)
