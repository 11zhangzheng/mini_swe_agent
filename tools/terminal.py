from __future__ import annotations

import subprocess
from pathlib import Path


BLOCKED_SUBSTRINGS = (
    "rm -rf",
    "sudo",
    "chmod -R",
    "chown -R",
    "git reset --hard",
    "git clean -fd",
    "shutdown",
    "reboot",
    "curl",
    "wget",
    "ssh",
    "scp",
)

TIMEOUT_SECONDS = 60
MAX_OUTPUT_CHARS = 8000


class TerminalTool:
    def __init__(self, repo_path: str) -> None:
        self.repo_path = Path(repo_path).resolve()

    def run(self, command: str) -> str:
        blocked = self._blocked_reason(command)
        if blocked:
            return f"Blocked dangerous command. Reason: command contains '{blocked}'."

        try:
            completed = subprocess.run(
                command,
                cwd=self.repo_path,
                shell=True,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                timeout=TIMEOUT_SECONDS,
            )
            output = completed.stdout or ""
            exit_code: int | str = completed.returncode
        except subprocess.TimeoutExpired as exc:
            output = (exc.stdout or "") + (exc.stderr or "")
            exit_code = "timeout"
            output = f"Command timed out after {TIMEOUT_SECONDS}s.\n{output}"
        except OSError as exc:
            output = f"Failed to run command: {exc}"
            exit_code = "error"

        if len(output) > MAX_OUTPUT_CHARS:
            output = output[-MAX_OUTPUT_CHARS:]
            output = "... [truncated to last 8000 characters]\n" + output

        return f"Command:\n{command}\n\nExit code:\n{exit_code}\n\nOutput:\n{output}"

    def _blocked_reason(self, command: str) -> str | None:
        lowered = command.lower()
        for blocked in BLOCKED_SUBSTRINGS:
            if blocked.lower() in lowered:
                return blocked
        return None

