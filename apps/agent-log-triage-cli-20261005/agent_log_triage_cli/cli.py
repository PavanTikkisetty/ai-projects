"""Command-line entrypoint for agent-log-triage-cli."""
import sys
from agent_log_triage_cli.core import run


def main(argv=None) -> int:
    return run(argv if argv is not None else sys.argv[1:])


if __name__ == "__main__":
    raise SystemExit(main())
