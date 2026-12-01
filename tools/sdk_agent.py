"""Harbor agent: Claude Code started with the settings prototype/run.py used.

`prototype/run.py` (the "bare SDK" runs) is the same `claude` program as Harbor's
claude-code agent; the Agent SDK only passes different flags. This agent applies
those flags inside the same Docker trial, so the two configurations differ in
settings only, not in where they run:

  - the instruction's head (our system prompt, plus the skill in with-skill)
    becomes `--system-prompt`, replacing Claude Code's default one;
  - only the rest (tool note + the Slack message) is sent as the user message;
  - `--tools ""` turns every built-in tool off (MCP tools stay);
  - no `--setting-sources=`: unlike the SDK's, it would also skip ~/.claude.json,
    where Harbor registers the slack_env MCP server. The trial's config dir is
    fresh, so there are no user settings to load anyway.

  harbor run ... --agent-import-path sdk_agent:SdkSettingsClaudeCode   (PYTHONPATH=tools)
"""
from __future__ import annotations

import shlex

from harbor.agents.installed.claude_code import ClaudeCode

# Start of harbor/build_tasks.py INSTRUCTION_TAIL: everything before it is the system prompt.
SPLIT = "\nYou have no access to the codebase or Slack except through"


def split_instruction(instruction: str) -> tuple[str, str]:
    head, sep, tail = instruction.partition(SPLIT)
    if not sep:
        raise ValueError("instruction has no INSTRUCTION_TAIL marker; rebuild the tasks")
    return head.rstrip() + "\n", (sep + tail).lstrip()


class SdkSettingsClaudeCode(ClaudeCode):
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
