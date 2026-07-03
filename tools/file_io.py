from __future__ import annotations

from pathlib import Path


IGNORED_DIRS = {
    ".git",
    "__pycache__",
    "node_modules",
    ".venv",
    "dist",
    "build",
    "outputs",
    "logs",
    "cache",
    "runs",
    "wandb",
}

MAX_READ_LINES = 800
MAX_SEARCH_RESULTS = 100


class FileTools:
    def __init__(self, repo_path: str) -> None:
        self.repo_path = Path(repo_path).resolve()

    def read_file(self, path: str) -> str:
        target = self._resolve_inside_repo(path)
        if not target.exists():
            return f"File not found: {path}"
        if not target.is_file():
            return f"Path is not a file: {path}"
        if self._is_binary(target):
            return f"Refusing to read binary file: {path}"

        lines: list[str] = []
        with target.open("r", encoding="utf-8", errors="replace") as handle:
            for line_number, line in enumerate(handle, start=1):
                if line_number > MAX_READ_LINES:
                    lines.append(f"... [truncated after {MAX_READ_LINES} lines]\n")
                    break
                lines.append(f"{line_number:4}: {line.rstrip()}")
        return "\n".join(lines)

    def write_file(self, path: str, content: str) -> str:
        target = self._resolve_inside_repo(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return f"Wrote file: {target.relative_to(self.repo_path).as_posix()}"

    def search(self, query: str) -> str:
        if not query:
            return "Search query must not be empty."

        results: list[str] = []
        for path in self._iter_files():
            if self._is_binary(path):
                continue
            try:
                with path.open("r", encoding="utf-8", errors="replace") as handle:
                    for line_number, line in enumerate(handle, start=1):
                        if query in line:
                            rel = path.relative_to(self.repo_path).as_posix()
                            results.append(f"{rel}:{line_number}: {line.rstrip()}")
                            if len(results) >= MAX_SEARCH_RESULTS:
                                return "\n".join(results)
            except OSError as exc:
                rel = path.relative_to(self.repo_path).as_posix()
                results.append(f"{rel}: error reading file: {exc}")
                if len(results) >= MAX_SEARCH_RESULTS:
                    return "\n".join(results)

        return "\n".join(results) if results else f"No matches for query: {query}"

    def _resolve_inside_repo(self, path: str) -> Path:
        target = (self.repo_path / path).resolve()
        try:
            target.relative_to(self.repo_path)
        except ValueError as exc:
            raise ValueError(f"Path escapes repository: {path}") from exc
        return target

    def _iter_files(self) -> list[Path]:
        files: list[Path] = []
        for path in self.repo_path.rglob("*"):
            if any(part in IGNORED_DIRS for part in path.relative_to(self.repo_path).parts):
                continue
            if path.is_file():
                files.append(path)
        return files

    def _is_binary(self, path: Path) -> bool:
        try:
            chunk = path.read_bytes()[:1024]
        except OSError:
            return True
        return b"\0" in chunk

