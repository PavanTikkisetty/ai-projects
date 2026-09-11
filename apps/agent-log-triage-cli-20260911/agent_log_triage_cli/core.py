import argparse
import sys
from typing import List, Dict, Any

def parse_log(lines: List[str]) -> List[Dict[str, Any]]:
    """Extract blockers, actions, owners and follow‑up prompts from log lines."""
    items: List[Dict[str, Any]] = []
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        lower = line.lower()
        # Determine type
        if "blocker" in lower:
            typ = "blocker"
        elif "action" in lower:
            typ = "action"
        elif "prompt" in lower or "next" in lower:
            typ = "prompt"
        else:
            continue  # ignore unrelated lines
        # Extract owner if present (look for "owner:" or "assigned to:")
        owner = None
        for marker in ("owner:", "assigned to:"):
            idx = lower.find(marker)
            if idx != -1:
                owner = line[idx + len(marker):].strip()
                break
        items.append({"type": typ, "text": line, "owner": owner})
    return items

def score_item(item: Dict[str, Any]) -> int:
    """Return urgency score: blocker=3, action=2, prompt=1."""
    return {"blocker": 3, "action": 2, "prompt": 1}[item["type"]]

def format_markdown(items: List[Dict[str, Any]]) -> str:
    """Create a markdown runbook from scored items."""
    sections: Dict[str, List[Dict[str, Any]]] = {
        "Blockers": [],
        "Actions": [],
        "Follow‑up Prompts": [],
    }
    for it in items:
        it = dict(it)  # copy
        it["score"] = score_item(it)
        sections[
            {"blocker": "Blockers", "action": "Actions", "prompt": "Follow‑up Prompts"}[it["type"]]
        ].append(it)

    md_lines = ["# Agent Run Triage Runbook\n"]
    for heading, entries in sections.items():
        if not entries:
            continue
        md_lines.append(f"## {heading}\n")
        for e in entries:
            owner_part = f" (Owner: {e['owner']})" if e.get("owner") else ""
            md_lines.append(
                f"- [{e['score']}/3] {e['text']}{owner_part}"
            )
        md_lines.append("")  # blank line between sections
    return "\n".join(md_lines).strip() + "\n"

def run(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="agent-log-triage-cli",
        description="Triage agent run logs into blockers, actions, and next prompts",
    )
    parser.add_argument(
        "logfile",
        help="Path to the agent transcript or log file",
    )
    parser.add_argument(
        "-o",
        "--output",
        metavar="FILE",
        help="Write markdown runbook to FILE (default: stdout)",
    )
    args = parser.parse_args(argv)

    try:
        with open(args.logfile, "r", encoding="utf-8") as f:
            lines = f.readlines()
    except OSError as exc:
        print(f"Error reading log file: {exc}", file=sys.stderr)
        return 1

    items = parse_log(lines)
    markdown = format_markdown(items)

    if args.output:
        try:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(markdown)
        except OSError as exc:
            print(f"Error writing output: {exc}", file=sys.stderr)
            return 1
    else:
        print(markdown, end="")

    return 0
