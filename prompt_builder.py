from __future__ import annotations

import json

from mini_swe_agent.state import AgentState, StepRecord
from mini_swe_agent.tool_spec import TOOL_SPEC


class PromptBuilder:
    def __init__(
        self,
        max_history_rounds: int = 8,
        max_observation_chars: int = 3000,
        max_history_chars: int = 12000,
    ) -> None:
        self.max_history_rounds = max_history_rounds
        self.max_observation_chars = max_observation_chars
        self.max_history_chars = max_history_chars

    def build(self, state: AgentState) -> list[dict[str, str]]:
        system_prompt = (
            "You are a careful minimal SWE coding agent. Work inside the target "
            "repository only. Inspect files before editing, make small targeted "
            "changes, validate after modifications, and avoid secrets or dangerous "
            "commands.\n\n"
            f"{TOOL_SPEC}"
        )

        user_prompt = (
            f"Task:\n{state.task}\n\n"
            f"Repository path:\n{state.repo_path}\n\n"
            f"Current step: {state.step}\n"
            f"Touched files: {sorted(state.touched_files)}\n\n"
            "Recent history:\n"
            f"{self._format_history(state)}\n\n"
            "Choose the next single tool call. Remember: output JSON only."
        )

        return [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

    def _format_history(self, state: AgentState) -> str:
        if not state.history:
            return "(no previous steps)"

        chunks: list[str] = []
        total_chars = 0
        for record in state.history[-self.max_history_rounds :]:
            chunk = self._format_record(record)
            total_chars += len(chunk)
            chunks.append(chunk)

        while chunks and total_chars > self.max_history_chars:
            removed = chunks.pop(0)
            total_chars -= len(removed)

        return "\n\n".join(chunks) if chunks else "(history truncated)"

    def _format_record(self, record: StepRecord) -> str:
        observation = record.observation
        if len(observation) > self.max_observation_chars:
            observation = observation[: self.max_observation_chars] + "\n... [truncated]"

        return (
            f"Step {record.step}\n"
            f"Action: {json.dumps(record.action, ensure_ascii=False)}\n"
            f"Observation:\n{observation}"
        )

