import argparse
import sys
from typing import List, Dict


def parse_log(text: str) -> List[Dict]:
    """Extract blockers, actions, owners, and prompts from log text."""
    items: List[Dict] = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        lower = line.lower()
        if any(k in lower for k in ("blocker", "impediment", "stuck")):
            typ = "blocker"
        elif any(k in lower for k in ("action", "todo", "task")):
            typ = "action"
        elif "owner:" in lower:
            typ = "owner"
        elif any(k in lower for k in ("prompt", "next step", "follow-up")):
            typ = "prompt"
        else:
            continue

        owner = None
        if "owner:" in lower:
            parts = line.split(":", 1)
            if len(parts) > 1:
                owner = parts[1].strip()

        urgency = 1
        if any(k in lower for k in ("urgent", "critical", "asap", "immediately")):
            urgency = 5
        elif any(k in lower for k in ("high", "soon")):
            urgency = 4
        elif any(k in lower for k in ("medium", "moderate")):
            urgency = 3
        elif any(k in lower for k in ("low", "later")):
            urgency = 2

        items.append(
            {
                "type": typ,
                "text": line,
                "owner": owner,
                "urgency": urgency,
            }
        )
    return items


def validate_items(items: List[Dict]) -> bool:
    """Ensure each item has a type and text."""
    return all(item.get("type") and item.get("text") for item in items)


def format_markdown(items: List[Dict]) -> str:
    """Convert parsed items into a markdown runbook."""
    sections = {
        "blocker": "## Blockers",
        "action": "## Actions",
        "owner": "## Owners",
        "prompt": "## Follow‑up Prompts",
    }
    md = ["# Agent Log Triage Runbook\n"]
    for typ, header in sections.items():
        subset = [it for it in items if it["type"] == typ]
        if not subset:
            continue
        md.append(header)
        for it in subset:
            owner_part = f" (Owner: {it['owner']})" if it["owner"] else ""
            md.append(f"- [{it['urgency']}/5] {it['text']}{owner_part}")
        md.append("")  # blank line between sections
    return "\n".join(md).strip()


def run(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Triage agent run logs into blockers, actions, and next prompts"
    )
    parser.add_argument("logfile", help="Path to agent transcript or log file")
    parser.add_argument(
        "-o",
        "--output",
        help="Write markdown runbook to FILE",
        metavar="FILE",
    )
    parser.add_argument(
        "-v", "--verbose", action="store_true", help="Verbose output"
    )
    args = parser.parse_args(argv)

    try:
        with open(args.logfile, "r", encoding="utf-8") as f:
            text = f.read()
    except OSError as e:
        print(f"Error reading log file: {e}", file=sys.stderr)
        return 1

    items = parse_log(text)
    if not validate_items(items):
        print("Error: parsed items missing required fields", file=sys.stderr)
        return 1

    markdown = format_markdown(items)

    if args.output:
        try:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(markdown)
        except OSError as e:
            print(f"Error writing output: {e}", file=sys.stderr)
            return 1
        if args.verbose:
            print(f"Runbook written to {args.output}")
    else:
        print(markdown)

    return 0
