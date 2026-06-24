"""Command-line entrypoint for secscan-aggregator."""
import sys
from secscan_aggregator.core import run


def main(argv=None) -> int:
    return run(argv if argv is not None else sys.argv[1:])


if __name__ == "__main__":
    raise SystemExit(main())
