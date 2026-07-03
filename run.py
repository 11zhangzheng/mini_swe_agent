from __future__ import annotations

import argparse
import sys
from pathlib import Path

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from mini_swe_agent.agent import MiniSWEAgent


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run a minimal SWE coding agent.")
    parser.add_argument("--repo", required=True, help="Path to the target repository.")
    parser.add_argument("--task", required=True, help="Natural-language coding task.")
    parser.add_argument(
        "--max-steps",
        type=int,
        default=20,
        help="Maximum number of agent loop iterations. Defaults to 20.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    repo = Path(args.repo).expanduser().resolve()

    if not repo.exists():
        raise SystemExit(f"Repository path does not exist: {repo}")
    if not repo.is_dir():
        raise SystemExit(f"Repository path is not a directory: {repo}")
    if args.max_steps < 1:
        raise SystemExit("--max-steps must be at least 1")

    agent = MiniSWEAgent(str(repo), max_steps=args.max_steps)
    result = agent.run(args.task)
    print("\n=== Final Result ===")
    print(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
