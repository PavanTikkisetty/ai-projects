import argparse
import sys
from collections import defaultdict
from typing import List, Dict, Any


def extract_items(lines: List[str]) -> Dict[str, List[str]]:
    """Extract blockers, actions, owners, and follow‑up prompts from log lines."""
    blockers: List[str] = []
    actions: List[str] = []
    owners: List[str] = []
    prompts: List[str] = []
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        lower = line.lower()
        if "blocker" in lower:
            blockers.append(line)
        if "action" in lower:
            actions.append(line)
        if "owner:" in lower:
            owners.append(line)
        if "prompt" in lower or "next prompt" in lower:
            prompts.append(line)
    return {
        "blockers": blockers,
        "actions": actions,
        "owners": owners,
        "prompts": prompts,
    }


def score_items(items: Dict[str, List[str]]) -> List[Dict[str, Any]]:
    """Assign urgency scores and return a list sorted by score descending."""
    scored: List[Dict[str, Any]] = []
    for blocker in items["blockers"]:
        scored.append({"type": "blocker", "text": blocker, "score": 3})
    for action in items["actions"]:
        scored.append({"type": "action", "text": action, "score": 2})
    for owner in items["owners"]:
        scored.append({"type": "owner", "text": owner, "score": 1})
    for prompt in items["prompts"]:
        scored.append({"type": "prompt", "text": prompt, "score": 1})
    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored


def format_runbook(scored: List[Dict[str, Any]]) -> str:
    """Convert scored items into a markdown runbook."""
    lines: List[str] = ["# Agent Log Triage Runbook\n"]
    grouped: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for item in scored:
        grouped[item["type"]].append(item)
    for typ in ["blocker", "action", "owner", "prompt"]:
        if typ not in grouped:
            continue
        header = f"{typ.capitalize()}s"
        lines.append(f"## {header}\n")
        for item in grouped[typ]:
            lines.append(f"- {item['text']} (urgency: {item['score']})\n")
        lines.append("")
    return "\n".join(lines)


def run(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Triage agent run logs into blockers, actions, and next prompts"
    )
    parser.add_argument(
        "logfile", help="Path to the agent transcript or log file to process"
    )
    parser.add_argument(
        "-o",
        "--output",
        help="Write markdown runbook to FILE (default: stdout)",
    )
    args = parser.parse_args(argv)

    try:
        with open(args.logfile, "r", encoding="utf-8") as f:
            content = f.read()
    except OSError as exc:
        sys.stderr.write(f"Error reading log file: {exc}\n")
        return 1

    items = extract_items(content.splitlines())
    scored = score_items(items)
    markdown = format_runbook(scored)

    if args.output:
        try:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(markdown)
        except OSError as exc:
            sys.stderr.write(f"Error writing output: {exc}\n")
            return 1
    else:
        sys.stdout.write(markdown)

    return 0
