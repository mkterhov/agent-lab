"""Command-line entry point for the radar.

Stage 0 builds the commands here. Until then it only reports that nothing is implemented.
"""

import sys


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    print(f"radar: nothing implemented yet (args: {args}). See stage-00-todo.md.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
