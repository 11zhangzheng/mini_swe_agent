from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class StepRecord:
    step: int
    action: dict[str, Any]
    observation: str


@dataclass
class AgentState:
    task: str
    repo_path: str
    step: int = 0
    done: bool = False
    final_answer: str | None = None
    history: list[StepRecord] = field(default_factory=list)
    touched_files: set[str] = field(default_factory=set)
    last_observation: str = ""

