import argparse
import sys
from collections import defaultdict
from typing import List, Dict, Any


def parse_log_file(path: str) -> str:
    """Read the entire log file."""
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def extract_items(text: str) -> List[Dict[str, Any]]:
    """Parse log lines into structured items."""
    items: List[Dict[str, Any]] = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        upper = stripped.upper()
        if upper.startswith("BLOCKER:"):
            typ = "blocker"
            rest = stripped[8:].strip()
        elif upper.startswith("ACTION:"):
            typ = "action"
            rest = stripped[7:].strip()
        elif upper.startswith("OWNER:"):
            typ = "owner"
            rest = stripped[6:].strip()
        elif upper.startswith("PROMPT:"):
            typ = "prompt"
            rest = stripped[7:].strip()
        else:
            continue

        # Expect format: "description | Owner: name"
        parts = [p.strip() for p in rest.split("|")]
        description = parts[0] if parts else ""
        owner = ""
        if len(parts) > 1 and parts[1].lower().startswith("owner:"):
            owner = parts[1][6:].strip()

        urgency = _score_by_type(typ)
        items.append(
            {"type": typ, "description": description, "owner": owner, "urgency": urgency}
        )
    return items


def _score_by_type(item_type: str) -> int:
    """Return urgency score based on item type."""
    return {"blocker": 5, "action": 3, "prompt": 1, "owner": 0}.get(item_type, 0)


def format_markdown(items: List[Dict[str, Any]]) -> str:
    """Convert items to a markdown runbook."""
    lines: List[str] = ["# Agent Runbook\n"]
    grouped: DefaultDict[str, List[Dict[str, Any]]] = defaultdict(list)
    for it in items:
        grouped[it["type"]].append(it)

    for typ in ["blocker", "action", "prompt", "owner"]:
        if typ not in grouped:
            continue
        lines.append(f"## {typ.capitalize()}s\n")
        lines.append("| Description | Owner | Urgency |")
        lines.append("|-------------|-------|---------|")
        for it in grouped[typ]:
            lines.append(f"| {it['description']} | {it['owner']} | {it['urgency']} |")
        lines.append("")
    return "\n".join(lines)


def write_output(content: str, output_path: str | None = None) -> None:
    """Write markdown to file or stdout."""
    if output_path:
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(content)
    else:
        print(content)


def run(argv: List[str] | None = None) -> int:
    """Entry point for the CLI."""
    parser = argparse.ArgumentParser(
        description="Triage agent run logs into blockers, actions, and next prompts"
    )
    parser.add_argument("logfile", help="Path to agent transcript or log file")
    parser.add_argument(
        "-o", "--output", help="Write markdown runbook to FILE (default: stdout)"
    )
    args = parser.parse_args(argv)

    try:
        raw = parse_log_file(args.logfile)
    except OSError as exc:
        sys.stderr.write(f"Error reading file: {exc}\n")
        return 1

    items = extract_items(raw)
    markdown = format_markdown(items)

    try:
        write_output(markdown, args.output)
    except OSError as exc:
        sys.stderr.write(f"Error writing output: {exc}\n")
        return 1

    return 0
