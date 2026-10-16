import argparse
import sys
from typing import List, Dict, Tuple

def parse_log(text: str) -> List[Dict[str, str]]:
    """Parse log text into raw items with type, description, and optional owner."""
    items = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        # Expected formats:
        # [BLOCKER] description | owner: Alice
        # [ACTION] description | owner: Bob
        # [PROMPT] description | owner: Carol
        if line.startswith("[") and "]" in line:
            tag_end = line.index("]")
            tag = line[1:tag_end].strip().upper()
            rest = line[tag_end + 1 :].strip()
            description, owner = "", ""
            if "|" in rest:
                desc_part, owner_part = rest.split("|", 1)
                description = desc_part.strip()
                if "owner:" in owner_part.lower():
                    owner = owner_part.split(":", 1)[1].strip()
            else:
                description = rest
            items.append({"type": tag, "description": description, "owner": owner})
    return items

def score_item(item: Dict[str, str]) -> int:
    """Assign urgency score (1 low, 2 medium, 3 high) based on keywords."""
    desc = item["description"].lower()
    if any(k in desc for k in ("critical", "urgent", "blocked", "failed")):
        return 3
    if any(k in desc for k in ("high", "soon", "important")):
        return 2
    return 1

def enrich_items(raw_items: List[Dict[str, str]]) -> List[Dict]:
    """Add urgency score and normalize type."""
    enriched = []
    for it in raw_items:
        it = it.copy()
        it["urgency"] = score_item(it)
        # Normalize type to capitalized word
        it["type"] = it["type"].capitalize()
        enriched.append(it)
    return enriched

def format_markdown(items: List[Dict]) -> str:
    """Create a markdown runbook from enriched items."""
    sections = {
        "Blocker": [],
        "Action": [],
        "Prompt": [],
    }
    for it in items:
        typ = it["type"]
        if typ in sections:
            line = f"- **{it['description']}**"
            if it["owner"]:
                line += f" (Owner: {it['owner']})"
            line += f" – Urgency: {it['urgency']}/3"
            sections[typ].append(line)
    md = ["# Agent Log Triage Runbook\n"]
    for heading, entries in sections.items():
        if entries:
            md.append(f"## {heading}s\n")
            md.extend(entries)
            md.append("")
    return "\n".join(md).strip() + "\n"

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
        help="Write markdown runbook to FILE (default: stdout)",
        metavar="FILE",
    )
    args = parser.parse_args(argv)

    try:
        with open(args.logfile, "r", encoding="utf://") as f:
            text = f.read()
    except OSError as e:
        print(f"Error reading log file: {e}", file=sys.stderr)
        return 1

    raw_items = parse_log(text)
    items = enrich_items(raw_items)
    md = format_markdown(items)

    if args.output:
        try:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(md)
        except OSError as e:
            print(f"Error writing output: {e}", file=sys.stderr)
            return 1
    else:
        print(md, end="")
    return 0

if __name__ == "__main__":
    sys.exit(run())
