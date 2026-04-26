"""Run the in-process orchestrator from the CLI.

Usage:
    python -m mcp_research_collective.entrypoints.run_orchestrator \\
        "What is the role of a Faculty Senate and why have one?"
"""

from __future__ import annotations

import sys

from mcp_research_collective.orchestrator import run_collective


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print(
            "usage: python -m mcp_research_collective.entrypoints.run_orchestrator "
            '"<your question>"',
            file=sys.stderr,
        )
        return 2

    user_prompt = " ".join(argv)
    answer, state = run_collective(user_prompt)

    print("=== FINAL ANSWER ===\n")
    print(answer)
    print("\n=== BLACKBOARD STATE ===\n")
    print(state)
    return 0


if __name__ == "__main__":
    sys.exit(main())
