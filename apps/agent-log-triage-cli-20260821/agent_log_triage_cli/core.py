import argparse
import sys
import os
from typing import List, Dict, Any

def read_log(path: str) -> List[str]:
    with open(path, 'r', encoding='utf-8') as f:
        return f.readlines()

def _extract_items(lines: List[str]) -> Dict[str, List[Dict[str, Any]]]:
    items = {"blockers": [], "actions": [], "owners": [], "prompts": []}
    for line in lines:
        line_stripped = line.strip()
        if not line_stripped:
            continue
        lower = line_stripped.lower()
        if "blocker:" in lower:
            text = line_stripped.split(":", 1)[1].strip()
            items["blockers"].append({"text": text})
        elif "action:" in lower:
            text = line_stripped.split(":", 1)[1].strip()
            items["actions"].append({"text": text})
        elif "owner:" in lower:
            text = line_stripped.split(":", 1)[1].strip()
            items["owners"].append({"text": text})
        elif "prompt:" in lower:
            text = line_stripped.split(":", 1)[1].strip()
            items["prompts"].append({"text": text})
    return items

def _score_item(item_type: str, text: str) -> int:
    base = {"blocker": 3, "action": 2, "prompt": 1, "owner": 0}
    score = base.get(item_type, 0)
    urgent_keywords = ("urgent", "critical", "asap", "immediate", "high")
    if any(kw in text.lower() for kw in urgent_keywords):
        score += 1
    return score

def enrich_with_scores(items: Dict[str, List[Dict[str, Any]]]) -> Dict[str, List[Dict[str, Any]]]:
    for key in items:
        for entry in items[key]:
            # Determine item type from key singular
            typ = key.rstrip('s')
            entry["urgency"] = _score_item(typ, entry["text"])
            # For owners, maybe also store as owner name
    return items

def format_markdown(items: Dict[str, List[Dict[str, Any]]]) -> str:
    lines = ["# Agent Runbook\n"]
    section_map = {
        "blockers": "## Blockers",
        "actions": "## Actions",
        "owners": "## Owners",
        "prompts": "## Follow‑up Prompts",
    }
    for key, title in section_map.items():
        lines.append(title)
        if not items[key]:
            lines.append("*None*")
        else:
            for entry in items[key]:
                lines.append(f"- {entry['text']} (urgency: {entry['urgency']})")
        lines.append("")  # blank line
    return "\n".join(lines)

def write_markdown(content: str, out_path: str | None) -> None:
    if out_path:
        with open(out_path, 'w', encoding='utf-8') as f:
            f.write(content)
    else:
        print(content)

def run(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Triage agent run logs into blockers, actions, owners and next prompts."
    )
    parser.add_argument("logfile", help="Path to the agent transcript or log file.")
    parser.add_argument(
        "-o", "--output", help="Write markdown runbook to FILE instead of stdout."
    )
    args = parser.parse_args(argv)

    try:
        raw = read_log(args.logfile)
    except OSError as e:
        print(f"Error reading log file: {e}", file=sys.stderr)
        return 1

    items = _extract_items(raw)
    items = enrich_with_scores(items)
    md = format_markdown(items)
    try:
        write_markdown(md, args.output)
    except OSError as e:
        print(f"Error writing output: {e}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(run())
