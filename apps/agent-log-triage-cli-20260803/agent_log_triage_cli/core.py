import argparse
import sys
from pathlib import Path
from typing import Dict, List, Tuple


def parse_log(text: str) -> Dict[str, List[str]]:
    """Extract blockers, actions, owners, and prompts from log text."""
    categories = {
        "[BLOCKER]": "blockers",
        "[ACTION]": "actions",
        "[OWNER]": "owners",
        "[PROMPT]": "prompts",
    }
    result: Dict[str, List[str]] = {v: [] for v in categories.values()}
    for line in text.splitlines():
        stripped = line.strip()
        for prefix, key in categories.items():
            if stripped.startswith(prefix):
                result[key].append(stripped[len(prefix) :].strip())
                break
    return result


def score_items(items: Dict[str, List[str]]) -> Dict[str, List[Tuple[str, int]]]:
    """Assign an urgency score (0‑3) to each item based on keyword hints."""
    scored: Dict[str, List[Tuple[str, int]]] = {}
    for key, lst in items.items():
        scored_list = []
        for entry in lst:
            lower = entry.lower()
            if "critical" in lower or "urgent" in lower:
                score = 3
            elif "high" in lower:
                score = 2
            elif "low" in lower:
                score = 0
            else:
                score = 1
            scored_list.append((entry, score))
        scored[key] = scored_list
    return scored


def format_runbook(scored: Dict[str, List[Tuple[str, int]]]) -> str:
    """Create a markdown runbook from scored items."""
    lines = ["# Agent Run Triage\n"]
    for category in ["blockers", "actions", "owners", "prompts"]:
        lines.append(f"## {category.title()}\n")
        for entry, score in scored.get(category, []):
            lines.append(f"- [{score}] {entry}\n")
        lines.append("\n")
    return "".join(lines)


def run(argv: list | None = None) -> int:
    """CLI entry point: parse args, process log, output markdown runbook."""
    parser = argparse.ArgumentParser(
        description="Triage agent run logs into blockers, actions, owners, and next prompts"
    )
    parser.add_argument("logfile", help="Path to agent transcript or log file")
    parser.add_argument(
        "-o",
        "--output",
        help="Write markdown runbook to FILE (default: stdout)",
        metavar="FILE",
    )
    args = parser.parse_args(argv)

    try:
        log_text = Path(args.logfile).read_text(encoding="utf-8")
    except Exception as exc:
        print(f"Error reading log file: {exc}", file=sys.stderr)
        return 1

    parsed = parse_log(log_text)
    scored = score_items(parsed)
    markdown = format_runbook(scored)

    if args.output:
        try:
            Path(args.output).write_text(markdown, encoding="utf-8")
        except Exception as exc:
            print(f"Error writing output: {exc}", file=sys.stderr)
            return 1
    else:
        print(markdown)

    return 0


if __name__ == "__main__":
    sys.exit(run())
