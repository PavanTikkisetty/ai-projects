import argparse
import sys
from typing import Dict, List

def parse_log(text: str) -> Dict[str, List[Dict[str, str]]]:
    """Extract blockers, actions, owners, and prompts from raw log text."""
    blockers, actions, owners, prompts = [], [], [], []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        upper = stripped.upper()
        if upper.startswith("BLOCKER:"):
            blockers.append(stripped[8:].strip())
        elif upper.startswith("ACTION:"):
            actions.append(stripped[7:].strip())
        elif upper.startswith("OWNER:"):
            owners.append(stripped[6:].strip())
        elif upper.startswith("PROMPT:"):
            prompts.append(stripped[7:].strip())
    return {
        "blockers": [{"text": b} for b in blockers],
        "actions": [{"text": a} for a in actions],
        "owners": [{"text": o} for o in owners],
        "prompts": [{"text": p} for p in prompts],
    }

def add_scores(data: Dict[str, List[Dict[str, str]]],
               score_map: Dict[str, int]) -> Dict[str, List[Dict[str, int]]]:
    """Attach an urgency score to each item based on its category."""
    scored: Dict[str, List[Dict[str, int]]] = {}
    for key, items in data.items():
        score = score_map.get(key, 0)
        scored[key] = [{"text": item["text"], "score": score} for item in items]
    return scored

def format_markdown(scored_data: Dict[str, List[Dict[str, int]]]) -> str:
    """Convert scored items into a Markdown runbook."""
    lines = ["# Agent Log Triage Runbook\n"]
    section_titles = {
        "blockers": "## Blockers",
        "actions": "## Actions",
        "owners": "## Owners",
        "prompts": "## Follow‑up Prompts",
    }
    for key, title in section_titles.items():
        items = scored_data.get(key, [])
        lines.append(title)
        if not items:
            lines.append("*None*")
        else:
            for item in items:
                lines.append(f"- {item['text']} (Urgency: {item['score']})")
        lines.append("")  # blank line between sections
    return "\n".join(lines)

def run(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Triage agent run logs into blockers, actions, and next prompts"
    )
    parser.add_argument(
        "logfile",
        nargs="?",
        type=argparse.FileType("r"),
        default=sys.stdin,
        help="Path to log file; if omitted, read from stdin",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=argparse.FileType("w"),
        default=sys.stdout,
        help="Write markdown runbook to FILE (default: stdout)",
    )
    args = parser.parse_args(argv)

    try:
        text = args.logfile.read()
    except Exception as e:
        sys.stderr.write(f"Error reading input: {e}\n")
        return 1
    finally:
        if args.logfile is not sys.stdin:
            args.logfile.close()

    parsed = parse_log(text)
    score_map = {"blockers": 3, "actions": 2, "prompts": 1, "owners": 0}
    scored = add_scores(parsed, score_map)
    markdown = format_markdown(scored)

    try:
        args.output.write(markdown)
        if args.output is not sys.stdout:
            args.output.close()
    except Exception as e:
        sys.stderr.write(f"Error writing output: {e}\n")
        return 1

    return 0
