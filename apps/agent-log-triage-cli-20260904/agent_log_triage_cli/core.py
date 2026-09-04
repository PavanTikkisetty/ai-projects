import argparse
import re
import sys
from pathlib import Path
from typing import List, Dict


def extract_items(lines: List[str]) -> List[Dict]:
    """Extract blockers, actions, owners and assign urgency scores."""
    items = []
    for i, line in enumerate(lines, start=1):
        lower = line.lower()
        if any(k in lower for k in ("block", "blocked", "blocker")):
            typ = "blocker"
        elif any(k in lower for k in ("action", "todo", "task")):
            typ = "action"
        elif any(k in lower for k in ("prompt", "next", "follow")):
            typ = "prompt"
        else:
            continue

        owner = None
        m = re.search(r'owner\s*[:=]\s*([^\s]+)', line, re.I)
        if m:
            owner = m.group(1)
        else:
            m = re.search(r'@(\w+)', line)
            if m:
                owner = m.group(1)

        score = {"blocker": 3, "action": 2, "prompt": 1}[typ]
        items.append(
            {
                "line": i,
                "type": typ,
                "text": line.strip(),
                "owner": owner,
                "score": score,
            }
        )
    return items


def format_markdown(items: List[Dict]) -> str:
    """Convert extracted items into a markdown runbook."""
    if not items:
        return "# Runbook\n\nNo items found.\n"

    from collections import defaultdict

    groups = defaultdict(list)
    for it in items:
        groups[it["type"]].append(it)

    md = ["# Runbook\n"]
    for typ in ("blocker", "action", "prompt"):
        if typ not in groups:
            continue
        md.append(f"## {typ.capitalize()}s\n")
        for it in groups[typ]:
            owner_part = f" (owner: {it['owner']})" if it["owner"] else ""
            md.append(
                f"- Line {it['line']}: {it['text']}{owner_part} - urgency {it['score']}\n"
            )
        md.append("")
    return "\n".join(md)


def run(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Triage agent run logs into blockers, actions, and next prompts"
    )
    parser.add_argument("input", help="Path to agent transcript or log file")
    parser.add_argument(
        "-o",
        "--output",
        help="Write markdown runbook to FILE (default: stdout)",
    )
    args = parser.parse_args(argv)

    try:
        lines = Path(args.input).read_text().splitlines()
    except OSError as e:
        print(f"Error reading {args.input}: {e}", file=sys.stderr)
        return 1

    items = extract_items(lines)
    markdown = format_markdown(items)

    if args.output:
        try:
            Path(args.output).write_text(markdown)
        except OSError as e:
            print(f"Error writing {args.output}: {e}", file=sys.stderr)
            return 1
    else:
        print(markdown)

    return 0
