from __future__ import annotations

import subprocess
from pathlib import Path


MAX_DIFF_CHARS = 12000


class PatchTool:
    def __init__(self, repo_path: str) -> None:
        self.repo_path = Path(repo_path).resolve()

    def apply_patch(self, patch: str) -> str:
        try:
            completed = subprocess.run(
                ["git", "apply", "--whitespace=nowarn"],
                input=patch,
                cwd=self.repo_path,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                timeout=60,
            )
        except subprocess.TimeoutExpired as exc:
            output = (exc.stdout or "") + (exc.stderr or "")
            return f"git apply timed out after 60s.\n{output}"
        except OSError as exc:
            return f"Failed to run git apply: {exc}"

        if completed.returncode != 0:
            return (
                "Patch failed.\n"
                f"Exit code: {completed.returncode}\n"
                f"Output:\n{completed.stdout}"
            )
        return f"Patch applied successfully.\n{completed.stdout}"

    def git_diff(self) -> str:
        if not self._is_git_repo():
            return f"Not a git repository: {self.repo_path}"
        return self._run_git(["git", "diff"], max_chars=MAX_DIFF_CHARS)

    def git_status(self) -> str:
        if not self._is_git_repo():
            return f"Not a git repository: {self.repo_path}"
        return self._run_git(["git", "status", "--short"], max_chars=MAX_DIFF_CHARS)

    def _is_git_repo(self) -> bool:
        try:
            completed = subprocess.run(
                ["git", "rev-parse", "--is-inside-work-tree"],
                cwd=self.repo_path,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                timeout=10,
            )
        except (OSError, subprocess.TimeoutExpired):
            return False
        return completed.returncode == 0 and completed.stdout.strip() == "true"

    def _run_git(self, command: list[str], max_chars: int) -> str:
        try:
            completed = subprocess.run(
                command,
                cwd=self.repo_path,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                timeout=60,
            )
        except subprocess.TimeoutExpired as exc:
            output = (exc.stdout or "") + (exc.stderr or "")
            return f"Command timed out after 60s: {' '.join(command)}\n{output}"
        except OSError as exc:
            return f"Failed to run {' '.join(command)}: {exc}"

        output = completed.stdout or ""
        if len(output) > max_chars:
            output = output[:max_chars] + "\n... [truncated]"
        if completed.returncode != 0:
            return (
                f"Command failed: {' '.join(command)}\n"
                f"Exit code: {completed.returncode}\n"
                f"Output:\n{output}"
            )
        return output or "(no output)"
