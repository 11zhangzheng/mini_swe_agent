from __future__ import annotations

from typing import Any

from mini_swe_agent.tools.file_io import FileTools
from mini_swe_agent.tools.patch import PatchTool
from mini_swe_agent.tools.terminal import TerminalTool


class Executor:
    def __init__(self, repo_path: str) -> None:
        self.file_tools = FileTools(repo_path)
        self.terminal_tool = TerminalTool(repo_path)
        self.patch_tool = PatchTool(repo_path)

    def run(self, action: dict[str, Any]) -> str:
        tool = action.get("tool")

        try:
            if tool == "read_file":
                return self.file_tools.read_file(self._required_str(action, "path"))
            if tool == "write_file":
                return self.file_tools.write_file(
                    self._required_str(action, "path"),
                    self._required_str(action, "content"),
                )
            if tool == "search":
                return self.file_tools.search(self._required_str(action, "query"))
            if tool == "run_terminal":
                return self.terminal_tool.run(self._required_str(action, "command"))
            if tool == "apply_patch":
                return self.patch_tool.apply_patch(self._required_str(action, "patch"))
            if tool == "git_diff":
                return self.patch_tool.git_diff()
            if tool == "git_status":
                return self.patch_tool.git_status()
            if tool == "finish":
                return "Finished."
            return f"Unknown tool: {tool!r}"
        except Exception as exc:
            return f"Tool execution error for {tool!r}: {exc}"

    def _required_str(self, action: dict[str, Any], key: str) -> str:
        value = action.get(key)
        if not isinstance(value, str):
            raise ValueError(f"Action field '{key}' must be a string.")
        return value

