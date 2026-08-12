import argparse
import sys
from typing import List, Dict, Tuple

def read_log(path: str) -> str:
    """Read the entire log file."""
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def extract_items(text: str) -> List[Dict[str, str]]:
    """
    Very simple extraction:
    - Lines containing 'BLOCKER:' -> type blocker
    - Lines containing 'ACTION:'  -> type action
    - Lines containing 'OWNER:'   -> type owner (attached to previous item)
    - Lines containing 'PROMPT:'  -> type prompt
    Returns list of dicts with keys: type, content, owner (if any).
    """
    items: List[Dict[str, str]] = []
    current_owner = None
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.upper().startswith("OWNER:"):
            current_owner = stripped.split(":", 1)[1].strip()
            continue
        if stripped.upper().startswith("BLOCKER:"):
            items.append({"type": "blocker",
                          "content": stripped.split(":", 1)[1].strip(),
                          "owner": current_owner})
            current_owner = None
            continue
        if stripped.upper().startswith("ACTION:"):
            items.append({"type": "action",
                          "content": stripped.split(":", 1)[1].strip(),
                          "owner": current_owner})
            current_owner = None
            continue
        if stripped.upper().startswith("PROMPT:"):
            items.append({"type": "prompt",
                          "content": stripped.split(":", 1)[1].strip(),
                          "owner": current_owner})
            current_owner = None
            continue
        # fallback: treat as generic note
        items.append({"type": "note",
                      "content": stripped,
                      "owner": current_owner})
        current_owner = None
    return items

def score_item(item: Dict[str, str]) -> int:
    """Assign urgency score: blocker=3, action=2, prompt=1, note=0."""
    scores = {"blocker": 3, "action": 2, "prompt": 1, "note": 0}
    return scores.get(item["type"], 0)

def format_markdown(items: List[Dict[str, str]]) -> str:
    """Create a markdown runbook from extracted items."""
    sections: Dict[str, List[Dict[str, str]]] = {}
    for it in items:
        sections.setdefault(it["type"], []).append(it)

    lines = ["# Agent Run Triage Runbook\n"]
    for typ in ("blocker", "action", "prompt", "note"):
        if typ not in sections:
            continue
        heading = typ.capitalize() + "s"
        lines.append(f"## {heading}\n")
        for it in sections[typ]:
            owner = f" (Owner: {it['owner']})" if it.get("owner") else ""
            lines.append(f"- {it['content']}{owner}  \n  *Urgency: {score_item(it)}*\n")
        lines.append("\n")
    return "".join(lines)

def run(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="agent-log-triage-cli",
        description="Triage agent run logs into blockers, actions, and next prompts."
    )
    parser.add_argument("logfile", help="Path to the agent transcript or log file.")
    parser.add_argument(
        "-o", "--output", help="Write markdown runbook to FILE (default: stdout)."
    )
    args = parser.parse_args(argv)

    try:
        text = read_log(args.logfile)
    except OSError as e:
        print(f"Error reading log file: {e}", file=sys.stderr)
        return 1

    items = extract_items(text)
    md = format_markdown(items)

    if args.output:
        try:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(md)
        except OSError as e:
            print(f"Error writing output: {e}", file=sys.stderr)
            return 1
    else:
        print(md)

    return 0

if __name__ == "__main__":
    sys.exit(run())
