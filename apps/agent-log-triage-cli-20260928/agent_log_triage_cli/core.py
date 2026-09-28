import argparse
import re
import sys
from typing import Dict, List


def score_item(text: str) -> int:
    """Return urgency score (1 low, 2 medium, 3 high) based on keywords."""
    lower = text.lower()
    if any(k in lower for k in ("critical", "error", "failed", "block")):
        return 3
    if any(k in lower for k in ("warning", "warn", "issue")):
        return 2
    return 1


def parse_log(text: str) -> Dict[str, List]:
    """Extract blockers, actions, owners and prompts from raw log text."""
    blockers: List[Dict] = []
    actions: List[Dict] = []
    prompts: List[Dict] = []
    owners: set = set()

    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        lower = stripped.lower()

        # owner detection (simple patterns)
        m = re.search(r'owner[:]\s*(\S+)', stripped, re.I)
        if m:
            owners.add(m.group(1))

        # categorisation
        if any(k in lower for k in ("block", "error", "failed", "critical")):
            blockers.append({"text": stripped, "urgency": score_item(stripped)})
        elif any(k in lower for k in ("action", "todo", "must", "should", "need to")):
            actions.append({"text": stripped, "urgency": score_item(stripped)})
        elif "?" in stripped or "prompt" in lower:
            prompts.append({"text": stripped, "urgency": score_item(stripped)})
        # else ignore line

    return {
        "blockers": blockers,
        "actions": actions,
        "owners": sorted(owners),
        "prompts": prompts,
    }


def format_runbook(data: Dict) -> str:
    """Convert parsed data into a markdown runbook."""
    lines = ["# Agent Runbook\n"]
    lines.append("## Blockers\n")
    for item in data["blockers"]:
        lines.append(f"- [{item['urgency']}] {item['text']}\n")
    lines.append("\n## Actions\n")
    for item in data["actions"]:
        lines.append(f"- [{item['urgency']}] {item['text']}\n")
    lines.append("\n## Owners\n")
    if data["owners"]:
        for owner in data["owners"]:
            lines.append(f"- {owner}\n")
    else:
        lines.append("- _None identified_\n")
    lines.append("\n## Follow‑up Prompts\n")
    for item in data["prompts"]:
        lines.append(f"- [{item['urgency']}] {item['text']}\n")
    return "".join(lines)


def write_runbook(markdown: str, output: str) -> None:
    """Write markdown to stdout (if output == '-') or to a file."""
    if output == "-":
        sys.stdout.write(markdown)
    else:
        with open(output, "w", encoding="utf-8") as f:
            f.write(markdown)


def run(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Triage agent run logs into blockers, actions, and next prompts"
    )
    parser.add_argument("logfile", help="Path to agent transcript or log file")
    parser.add_argument(
        "-o",
        "--output",
        default="-",
        help="Output markdown file (default: stdout)",
    )
    args = parser.parse_args(argv)

    try:
        with open(args.logfile, "r", encoding="utf-8") as f:
            raw = f.read()
    except OSError as exc:
        sys.stderr.write(f"Error reading log file: {exc}\n")
        return 1

    data = parse_log(raw)
    md = format_runbook(data)
    try:
        write_runbook(md, args.output)
    except OSError as exc:
        sys.stderr.write(f"Error writing output: {exc}\n")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(run())
