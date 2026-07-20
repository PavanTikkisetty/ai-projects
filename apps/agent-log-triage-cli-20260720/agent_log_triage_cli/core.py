import argparse
import re
import sys
from pathlib import Path
from typing import List, Dict, Any

def parse_log(text: str) -> List[Dict[str, Any]]:
    """Extract blockers, actions, owners and follow‑up prompts from raw log text."""
    items = []
    pattern = re.compile(
        r"""^(?P<kind>BLOCKER|ACTION|PROMPT)\s*:\s*
            (?P<desc>.+?)
            (?:\s*\(owner:\s*(?P<owner>[^)]+)\))?$
        """,
        re.IGNORECASE | re.VERBOSE,
    )
    for line in text.splitlines():
        m = pattern.match(line.strip())
        if m:
            kind = m.group("kind").upper()
            desc = m.group("desc").strip()
            owner = m.group("owner")
            items.append(
                {
                    "type": kind.lower(),
                    "description": desc,
                    "owner": owner or "",
                    "urgency": _score_item(kind.lower()),
                }
            )
    return items

def _score_item(kind: str) -> int:
    """Return a simple urgency score based on item type."""
    return {"blocker": 3, "action": 2, "prompt": 1}.get(kind, 0)

def format_runbook(items: List[Dict[str, Any]]) -> str:
    """Create a markdown runbook from parsed items."""
    if not items:
        return "# Runbook\n\nNo items found.\n"
    lines = ["# Runbook\n"]
    groups: Dict[str, List[Dict[str, Any]]] = {}
    for it in items:
        groups.setdefault(it["type"], []).append(it)
    for kind in ("blocker", "action", "prompt"):
        if kind not in groups:
            continue
        lines.append(f"## {kind.title()}s\n")
        for it in groups[kind]:
            owner_part = f" (owner: {it['owner']})" if it["owner"] else ""
            lines.append(f"- [{it['urgency']}] {it['description']}{owner_part}\n")
        lines.append("")
    return "\n".join(lines)

def run(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Triage agent run logs into blockers, actions, and next prompts"
    )
    parser.add_argument(
        "-i",
        "--input",
        type=Path,
        help="Path to log file (default: stdin)",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Path to write markdown runbook (default: stdout)",
    )
    args = parser.parse_args(argv)

    try:
        text = args.input.read_text(encoding="utf-8") if args.input else sys.stdin.read()
    except OSError as exc:
        print(f"Error reading input: {exc}", file=sys.stderr)
        return 1

    items = parse_log(text)
    md = format_runbook(items)

    try:
        if args.output:
            args.output.write_text(md, encoding="utf-8")
        else:
            print(md, end="")
    except OSError as exc:
        print(f"Error writing output: {exc}", file=sys.stderr)
        return 1

    return 0

# Expose pure functions for testing
__all__ = ["parse_log", "_score_item", "format_runbook", "run"]
