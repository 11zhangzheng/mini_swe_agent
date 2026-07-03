from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from mini_swe_agent.executor import Executor
from mini_swe_agent.llm import call_llm
from mini_swe_agent.parser import OutputParser
from mini_swe_agent.prompt_builder import PromptBuilder
from mini_swe_agent.state import AgentState, StepRecord


class MiniSWEAgent:
    def __init__(self, repo_path: str, max_steps: int = 20) -> None:
        self.repo_path = str(Path(repo_path).resolve())
        self.max_steps = max_steps
        self.prompt_builder = PromptBuilder()
        self.parser = OutputParser()
        self.executor = Executor(self.repo_path)

    def run(self, task: str) -> str:
        state = AgentState(task=task, repo_path=self.repo_path)

        while state.step < self.max_steps and not state.done:
            state.step += 1
            print(f"\n=== Step {state.step}/{self.max_steps} ===")

            try:
                messages = self.prompt_builder.build(state)
                raw_output = call_llm(messages)
                action = self.parser.parse(raw_output)
            except Exception as exc:
                action = {"tool": "parser_error"}
                observation = f"Parser/LLM error: {exc}"
                print(f"Action: {json.dumps(action, ensure_ascii=False)}")
                print(f"Observation:\n{observation[:1000]}")
                self._record_step(state, action, observation)
                continue

            print(f"Action: {json.dumps(action, ensure_ascii=False)}")

            if action.get("tool") == "finish":
                answer = action.get("answer", "")
                if not isinstance(answer, str):
                    answer = str(answer)
                state.done = True
                state.final_answer = answer
                observation = "Finished."
                print(f"Observation:\n{observation}")
                self._record_step(state, action, observation)
                return self._build_final_summary(state)

            observation = self.executor.run(action)
            self._track_touched_files(state, action)
            print(f"Observation:\n{observation[:1000]}")
            self._record_step(state, action, observation)

        if not state.done:
            state.final_answer = "Reached max steps without finish."
        return self._build_final_summary(state)

    def _record_step(
        self, state: AgentState, action: dict[str, Any], observation: str
    ) -> None:
        state.last_observation = observation
        state.history.append(
            StepRecord(step=state.step, action=action, observation=observation)
        )

    def _track_touched_files(self, state: AgentState, action: dict[str, Any]) -> None:
        tool = action.get("tool")
        if tool == "write_file" and isinstance(action.get("path"), str):
            state.touched_files.add(action["path"])
        elif tool == "apply_patch":
            state.touched_files.update(self._extract_patch_paths(action.get("patch", "")))

    def _extract_patch_paths(self, patch: Any) -> set[str]:
        if not isinstance(patch, str):
            return set()

        paths: set[str] = set()
        for line in patch.splitlines():
            if line.startswith("+++ b/"):
                paths.add(line[len("+++ b/") :])
            elif line.startswith("--- a/"):
                paths.add(line[len("--- a/") :])
        paths.discard("/dev/null")
        return paths

    def _build_final_summary(self, state: AgentState) -> str:
        diff_summary = self.executor.patch_tool.git_diff()
        status_summary = self.executor.patch_tool.git_status()
        touched = sorted(state.touched_files)

        return (
            "Final answer:\n"
            f"{state.final_answer or ''}\n\n"
            f"Steps run: {len(state.history)}\n"
            f"Touched files: {touched if touched else '(none recorded)'}\n\n"
            "Git status:\n"
            f"{status_summary}\n\n"
            "Git diff summary:\n"
            f"{diff_summary[:12000]}"
        )

