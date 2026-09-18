import argparse
import re
import sys
from typing import List, Dict


def extract_items(lines: List[str]) -> List[Dict]:
    """Parse log lines into blockers, actions, or prompts with owners and urgency."""
    items = []
    for i, line in enumerate(lines, start=1):
        text = line.strip()
        if not text:
            continue
        lowered = text.lower()
        if any(k in lowered for k in ("block", "error", "fail", "cannot")):
            typ = "blocker"
        elif any(k in lowered for k in ("action", "todo", "need to", "should")):
            typ = "action"
        elif any(k in lowered for k in ("prompt", "next", "follow-up", "what next")):
            typ = "prompt"
        else:
            continue

        owner = None
        m = re.search(r'@(\w+)', text)
        if m:
            owner = m.group(1)
        else:
            m = re.search(r'owner[:\s]+(\w+)', text, re.I)
            if m:
                owner = m.group(1)

        urgency = _score_item(typ, text)
        items.append(
            {
                "type": typ,
                "text": text,
                "owner": owner,
                "urgency": urgency,
                "line": i,
            }
        )
    return items


def _score_item(typ: str, text: str) -> int:
    """Return an urgency score (higher = more urgent)."""
    base = {"blocker": 3, "action": 2, "prompt": 1}[typ]
    if any(w in text.lower() for w in ("asap", "immediately", "critical", "urgent")):
        base += 2
    return base


def format_markdown(items: List[Dict]) -> str:
    """Convert extracted items into a markdown runbook."""
    lines = ["# Agent Log Triage Runbook", ""]
    groups: Dict[str, List[Dict]] = {}
    for it in items:
        groups.setdefault(it["type"], []).append(it)

    for typ in ("blocker", "action", "prompt"):
        if typ not in groups:
            continue
        lines.append(f"## {typ.capitalize()}s")
        for it in groups[typ]:
            owner_part = f" (owner: {it['owner']})" if it["owner"] else ""
            lines.append(f"- [{it['urgency']}] {it['text']}{owner_part}")
        lines.append("")
    return "\n".join(lines)


def run(argv: List[str] | None = None) -> int:
    """CLI entry point: parse args, process log, output markdown runbook."""
    parser = argparse.ArgumentParser(
        description="Triage agent run logs into blockers, actions, and next prompts"
    )
    parser.add_argument("infile", help="Path to agent transcript or log file")
    parser.add_argument(
        "-o",
        "--output",
        help="Write markdown runbook to FILE (default: stdout)",
    )
    args = parser.parse_args(argv)

    try:
        with open(args.infile, "r", encoding="utf-8") as f:
            log_lines = f.readlines()
    except OSError as exc:
        print(f"Error reading {args.infile}: {exc}", file=sys.stderr)
        return 1

    items = extract_items(log_lines)
    markdown = format_markdown(items)

    if args.output:
        try:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(markdown)
        except OSError as exc:
            print(f"Error writing {args.output}: {exc}", file=sys.stderr)
            return 1
    else:
        print(markdown)

    return 0
