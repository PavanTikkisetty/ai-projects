import argparse
import sys
from typing import List, Dict, Any, Optional

def _score_urgency(text: str) -> int:
    """Return a simple urgency score based on keywords."""
    lowered = text.lower()
    if any(k in lowered for k in ("critical", "urgent", "asap", "immediate")):
        return 3
    if any(k in lowered for k in ("high", "important")):
        return 2
    if any(k in lowered for k in ("low", "minor")):
        return 1
    return 2  # default medium urgency

def _extract_owner(text: str) -> tuple[str, Optional[str]]:
    """If text contains 'owner: name', split and return (clean_text, owner)."""
    if "owner:" in text:
        before, after = text.split("owner:", 1)
        return before.strip(), after.strip()
    return text, None

def parse_log(lines: List[str]) -> List[Dict[str, Any]]:
    """Parse log lines into structured items."""
    items: List[Dict[str, Any]] = []
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        if line.startswith("[BLOCKER]"):
            txt = line[len("[BLOCKER]") :].strip()
            txt, owner = _extract_owner(txt)
            items.append(
                {
                    "type": "blocker",
                    "text": txt,
                    "owner": owner,
                    "urgency": _score_urgency(txt),
                }
            )
        elif line.startswith("[ACTION]"):
            txt = line[len("[ACTION]") :].strip()
            txt, owner = _extract_owner(txt)
            items.append(
                {
                    "type": "action",
                    "text": txt,
                    "owner": owner,
                    "urgency": _score_urgency(txt),
                }
            )
        elif line.startswith("[PROMPT]"):
            txt = line[len("[PROMPT]") :].strip()
            txt, owner = _extract_owner(txt)
            items.append(
                {
                    "type": "prompt",
                    "text": txt,
                    "owner": owner,
                    "urgency": _score_urgency(txt),
                }
            )
    return items

def format_runbook(items: List[Dict[str, Any]]) -> str:
    """Convert parsed items into a Markdown runbook."""
    sections: Dict[str, List[Dict[str, Any]]] = {
        "Blockers": [i for i in items if i["type"] == "blocker"],
        "Actions": [i for i in items if i["type"] == "action"],
        "Next Prompts": [i for i in items if i["type"] == "prompt"],
    }
    lines: List[str] = ["# Agent Runbook\n"]
    for title, section_items in sections.items():
        lines.append(f"## {title}")
        if not section_items:
            lines.append("*None*")
        else:
            for it in section_items:
                owner_part = f" (owner: {it['owner']})" if it["owner"] else ""
                lines.append(
                    f"- [Urgency: {it['urgency']}] {it['text']}{owner_part}"
                )
        lines.append("")  # blank line between sections
    return "\n".join(lines).strip() + "\n"

def run(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Triage agent run logs into blockers, actions, and next prompts"
    )
    parser.add_argument(
        "logfile",
        help="Path to the agent transcript/log file (use '-' for stdin)",
    )
    parser.add_argument(
        "-o",
        "--output",
        help="Write Markdown runbook to FILE (default: stdout)",
        metavar="FILE",
    )
    args = parser.parse_args(argv)

    # Read input
    if args.logfile == "-":
        lines = sys.stdin.read().splitlines()
    else:
        try:
            with open(args.logfile, "r", encoding="utf-8") as f:
                lines = f.read().splitlines()
        except OSError as exc:
            sys.stderr.write(f"Error reading {args.logfile}: {exc}\n")
            return 1

    items = parse_log(lines)
    markdown = format_runbook(items)

    # Write output
    if args.output:
        try:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(markdown)
        except OSError as exc:
            sys.stderr.write(f"Error writing {args.output}: {exc}\n")
            return 1
    else:
        sys.stdout.write(markdown)

    return 0

if __name__ == "__main__":
    sys.exit(run())
