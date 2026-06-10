"""CLI entrypoint for portfolio-tracker-pro."""

from __future__ import annotations

import argparse
import json
from .core import APP_NAME, TAGLINE, FEATURES, build_recommendation, health


def main() -> None:
    parser = argparse.ArgumentParser(prog=APP_NAME, description=TAGLINE)
    parser.add_argument("--health", action="store_true", help="Print health JSON")
    parser.add_argument("--features", action="store_true", help="List features")
    parser.add_argument("--recommend", help="Generate recommendation JSON from input text")
    args = parser.parse_args()
    if args.health:
        print(json.dumps(health(), indent=2))
    elif args.features:
        print("
".join(FEATURES))
    elif args.recommend is not None:
        print(json.dumps(build_recommendation(args.recommend), indent=2))
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
