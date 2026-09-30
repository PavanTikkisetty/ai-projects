import argparse
import sys
import re
from typing import List, Dict, Any

def parse_log(text: str) -> List[Dict[str, Any]]:
    """Extract items from log text.
    Expected line format: "[TYPE] description - Owner: name"
    TYPE is one of BLOCKER, ACTION, PROMPT (case‑insensitive).
    """
    items = []
    pattern = re.compile(r'^\s*\[(?P<type>BLOCKER|ACTION|PROMPT)\]\s+(?P<desc>.+?)(?:\s+-\s+Owner:\s+(?P<owner>\S+))?\s*$',
                         re.IGNORECASE)
    for line in text.splitlines():
        m = pattern.match(line)
        if not m:
            continue
        item_type = m.group('type').lower()
        desc = m.group('desc').strip()
        owner = m.group('owner')
        urgency = _base_urgency(item_type)
        urgency = _adjust_urgency(urgency, desc)
        items.append({
            'type': item_type,
            'description': desc,
            'owner': owner,
            'urgency': urgency,
        })
    return items

def _base_urgency(item_type: str) -> int:
    return {'blocker': 5, 'action': 3, 'prompt': 1}[item_type]

def _adjust_urgency(base: int, description: str) -> int:
    lower = description.lower()
    if 'urgent' in lower or 'critical' in lower:
        return min(5, base + 2)
    if 'high' in lower:
        return min(5, base + 1)
    if 'low' in lower:
        return max(1, base - 1)
    return base

def format_runbook(items: List[Dict[str, Any]]) -> str:
    """Return a markdown runbook summarising the items."""
    if not items:
        return "# Runbook\n\nNo items found.\n"
    lines = ["# Runbook\n"]
    # Group by type
    groups: Dict[str, List[Dict[str, Any]]] = {}
    for it in items:
        groups.setdefault(it['type'], []).append(it)
    for typ in ('blocker', 'action', 'prompt'):
        if typ not in groups:
            continue
        lines.append(f"## {typ.capitalize()}s\n")
        for it in groups[typ]:
            owner_part = f" (Owner: {it['owner']})" if it['owner'] else ""
            lines.append(f"- [{it['urgency']}/5] {it['description']}{owner_part}\n")
        lines.append("")
    return "\n".join(lines)

def run(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="agent-log-triage-cli",
        description="Triage agent run logs into blockers, actions, and next prompts",
    )
    parser.add_argument("logfile", help="Path to the agent transcript or log file")
    parser.add_argument(
        "-o", "--output", metavar="FILE", help="Write markdown runbook to FILE (default: stdout)"
    )
    args = parser.parse_args(argv)

    try:
        with open(args.logfile, "r", encoding="utf-8") as f:
            text = f.read()
    except OSError as exc:
        print(f"Error reading {args.logfile}: {exc}", file=sys.stderr)
        return 1

    items = parse_log(text)
    md = format_runbook(items)

    if args.output:
        try:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(md)
        except OSError as exc:
            print(f"Error writing {args.output}: {exc}", file=sys.stderr)
            return 1
    else:
        print(md, end="")

    return 0

if __name__ == "__main__":
    sys.exit(run())
