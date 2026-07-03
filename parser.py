from __future__ import annotations

import json
from typing import Any


class OutputParser:
    def parse(self, text: str) -> dict[str, Any]:
        stripped = text.strip()
        if not stripped:
            raise ValueError("Model output was empty; expected one JSON action.")

        try:
            action = json.loads(stripped)
            return self._validate_action(action)
        except json.JSONDecodeError:
            pass

        fenced = self._strip_json_fence(stripped)
        if fenced != stripped:
            try:
                action = json.loads(fenced)
                return self._validate_action(action)
            except json.JSONDecodeError:
                pass

        extracted = self._extract_first_json_object(stripped)
        try:
            action = json.loads(extracted)
            return self._validate_action(action)
        except json.JSONDecodeError as exc:
            raise ValueError(
                "Could not parse model output as a JSON action. "
                f"First 500 characters: {stripped[:500]}"
            ) from exc

    def _validate_action(self, action: Any) -> dict[str, Any]:
        if not isinstance(action, dict):
            raise ValueError("Parsed JSON action must be an object.")
        if not isinstance(action.get("tool"), str):
            raise ValueError("Parsed JSON action must include a string 'tool' field.")
        return action

    def _strip_json_fence(self, text: str) -> str:
        if not text.startswith("```"):
            return text
        lines = text.splitlines()
        if len(lines) >= 3 and lines[-1].strip() == "```":
            first = lines[0].strip().lower()
            if first in {"```", "```json"}:
                return "\n".join(lines[1:-1]).strip()
        return text

    def _extract_first_json_object(self, text: str) -> str:
        start = text.find("{")
        if start == -1:
            raise ValueError(
                "Could not find a JSON object in model output. "
                f"First 500 characters: {text[:500]}"
            )

        depth = 0
        in_string = False
        escape = False
        for index in range(start, len(text)):
            char = text[index]
            if in_string:
                if escape:
                    escape = False
                elif char == "\\":
                    escape = True
                elif char == '"':
                    in_string = False
                continue

            if char == '"':
                in_string = True
            elif char == "{":
                depth += 1
            elif char == "}":
                depth -= 1
                if depth == 0:
                    return text[start : index + 1]

        raise ValueError("Could not find a complete JSON object in model output.")

