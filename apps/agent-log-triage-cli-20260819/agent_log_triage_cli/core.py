import argparse
import sys
from typing import List, Dict, Iterable, Optional

def _read_lines(source: Optional[str]) -> List[str]:
    """Read lines from a file or stdin."""
    if source in (None, "-", ""):
        return [line.rstrip("\n") for line in sys.stdin]
    try:
        with open(source, "r", encoding="utf-8") as f:
            return [line.rstrip("\n") for line in f]
    except OSError as e:
        sys.stderr.write(f"Error reading {source}: {e}\n")
        sys.exit(1)

def _extract_items(lines: Iterable[str]) -> List[Dict[str, str]]:
    """Extract structured items from log lines."""
    items: List[Dict[str, str]] = []
    for line in lines:
        lowered = line.lower()
        if "blocker:" in lowered:
            typ = "blocker"
            text = line.split(":", 1)[1].strip()
        elif "action:" in lowered:
            typ = "action"
            text = line.split(":", 1)[1].strip()
        elif "owner:" in lowered:
            typ = "owner"
            text = line.split(":", 1)[1].strip()
        elif "prompt:" in lowered:
            typ = "prompt"
            text = line.split(":", 1)[1].strip()
        else:
            continue
        items.append({"type": typ, "text": text})
    return items

def _score_item(item: Dict[str, str]) -> int:
    """Compute urgency score for an item."""
    base = {
        "blocker": 3,
        "action": 2,
        "owner": 1,
        "prompt": 0,
    }[item["type"]]
    text = item["text"].lower()
    if "critical" in text or "urgent" in text:
        base += 2
    elif "high" in text:
        base += 1
    elif "low" in text:
        base = max(0, base - 1)
    return base

def _format_markdown(items: List[Dict[str, str]]) -> str:
    """Format items as a markdown runbook."""
    grouped: Dict[str, List[Dict[str, str]]] = {
        "blocker": [],
        "action": [],
        "owner": [],
        "prompt": [],
    }
    for it in items:
        it = dict(it)  # copy
        it["score"] = _score_item(it)
        grouped[it["type"]].append(it)

    sections = [
        ("Blockers", "blocker"),
        ("Actions", "action"),
        ("Owners", "owner"),
        ("Next Prompts", "prompt"),
    ]
    lines = ["# Agent Run Triage Runbook\n"]
    for header, key in sections:
        entries = grouped[key]
        if not entries:
            continue
        lines.append(f"## {header}\n")
        for e in entries:
            lines.append(f"- **{e['text']}** (urgency: {e['score']})\n")
        lines.append("\n")
    return "".join(lines).rstrip() + "\n"

def run(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Triage agent run logs into blockers, actions, owners, and next prompts."
    )
    parser.add_argument(
        "logfile",
        nargs="?",
        default="-",
        help="Path to log file; use '-' or omit to read from stdin.",
    )
    parser.add_argument(
        "-o",
        "--output",
        metavar="FILE",
        help="Write markdown runbook to FILE instead of stdout.",
    )
    args = parser.parse_args(argv)

    lines = _read_lines(args.logfile)
    items = _extract_items(lines)
    markdown = _format_markdown(items)

    if args.output:
        try:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(markdown)
        except OSError as e:
            sys.stderr.write(f"Error writing {args.output}: {e}\n")
            return 1
    else:
        sys.stdout.write(markdown)
    return 0
