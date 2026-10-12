import argparse
import sys
from pathlib import Path
from typing import List, Dict, Any

def parse_log(text: str) -> List[Dict[str, Any]]:
    """Extract items from log text.
    Expected line formats (case‑insensitive):
        Blocker: <description> [Owner: <name>]
        Action:  <description> [Owner: <name>]
        Prompt:  <description> [Owner: <name>]
    Returns a list of dicts with keys: type, description, owner, urgency.
    """
    items = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        low = line.lower()
        if low.startswith("blocker:"):
            typ = "Blocker"
            rest = line[len("Blocker:"):].strip()
        elif low.startswith("action:"):
            typ = "Action"
            rest = line[len("Action:"):].strip()
        elif low.startswith("prompt:"):
            typ = "Prompt"
            rest = line[len("Prompt:"):].strip()
        else:
            continue

        # extract optional owner
        owner = ""
        if "Owner:" in rest:
            desc_part, owner_part = rest.split("Owner:", 1)
            description = desc_part.strip()
            owner = owner_part.strip()
        else:
            description = rest

        items.append({
            "type": typ,
            "description": description,
            "owner": owner,
            "urgency": 0  # will be scored later
        })
    return items

def score_item(item: Dict[str, Any]) -> int:
    """Compute urgency score for an item.
    Base score: Blocker=3, Action=2, Prompt=1.
    Add 1 if description contains urgency keywords.
    """
    base = {"Blocker": 3, "Action": 2, "Prompt": 1}[item["type"]]
    desc_low = item["description"].lower()
    urgency_keywords = ("urgent", "critical", "asap", "immediately", "blocked")
    extra = 1 if any(k in desc_low for k in urgency_keywords) else 0
    return base + extra

def format_markdown(items: List[Dict[str, Any]]) -> str:
    """Generate a Markdown runbook from scored items."""
    sections = {
        "Blocker": "## Blockers",
        "Action": "## Actions",
        "Prompt": "## Next Prompts"
    }
    md_lines = ["# Agent Runbook\n"]
    for typ, header in sections.items():
        md_lines.append(header)
        typ_items = [i for i in items if i["type"] == typ]
        if not typ_items:
            md_lines.append("*None*")
        else:
            for it in typ_items:
                owner_part = f" (Owner: {it['owner']})" if it["owner"] else ""
                md_lines.append(
                    f"- {it['description']}{owner_part} – Urgency: {it['urgency']}"
                )
        md_lines.append("")  # blank line between sections
    return "\n".join(md_lines).strip() + "\n"

def write_runbook(content: str, output_path: Path | None) -> None:
    """Write runbook to output_path if given, else print to stdout."""
    if output_path:
        output_path.write_text(content, encoding="utf-8")
    else:
        print(content, end="")

def run(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="agent-log-triage-cli",
        description="Triage agent run logs into blockers, actions, and next prompts."
    )
    parser.add_argument(
        "logfile",
        type=Path,
        help="Path to the agent transcript or log file."
    )
    parser.add_argument(
        "-o", "--output",
        type=Path,
        help="Write the Markdown runbook to this file (default: stdout)."
    )
    args = parser.parse_args(argv)

    try:
        raw_text = args.logfile.read_text(encoding="utf-8")
    except OSError as exc:
        parser.error(f"Cannot read log file: {exc}")

    items = parse_log(raw_text)
    for it in items:
        it["urgency"] = score_item(it)

    runbook_md = format_markdown(items)
    try:
        write_runbook(runbook_md, args.output)
    except OSError as exc:
        parser.error(f"Cannot write output: {exc}")

    return 0

if __name__ == "__main__":
    sys.exit(run())
