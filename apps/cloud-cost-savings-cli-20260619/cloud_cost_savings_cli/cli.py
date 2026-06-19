"""Command-line entrypoint for cloud-cost-savings-cli."""
import sys
from cloud_cost_savings_cli.core import run


def main(argv=None) -> int:
    return run(argv if argv is not None else sys.argv[1:])


if __name__ == "__main__":
    raise SystemExit(main())
