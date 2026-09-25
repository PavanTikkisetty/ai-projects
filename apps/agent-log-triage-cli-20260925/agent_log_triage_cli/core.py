import argparse
import re
import sys
from pathlib import Path
from typing import List, Dict, Any

_BLOCKER_RE = re.compile(r"\b(blocked?|blocker|impediment|stuck)\b", re.I)
_ACTION_RE = re.compile(r"\b(todo|action|need to|will|should)\b", re.I)
_PROMPT_RE = re.compile(r"\b(prompt|question|follow-?up|next)\b", re.I)
_OWNER_RE = re.compile(r"(?:@|owner:\s*)(\w+)", re.I)
_URGENT_RE = re.compile(r"\b(urgent|asap)\b", re.I)


def _extract_item(line: str) -> Dict[str, Any] | None:
    line = line.strip()
    if not line:
        return None
    if _BLOCKER_RE.search(line):
        typ = "blocker"
    elif _ACTION_RE.search(line):
        typ = "action"
    elif _PROMPT_RE.search(line):
        typ = "prompt"
    else:
        return None

    m = _OWNER_RE.search(line)
    owner = m.group(1) if m else None
    urgency = 3 if typ == "blocker" else 2 if typ == "action" else 1
    if _URGENT_RE.search(line):
        urgency = min(3, urgency + 1)

    return {
        "type": typ,
        "text": line,
        "owner": owner,
        "urgency": urgency,
    }


def parse_log(text: str) -> List[Dict[str, Any]]:
    items = []
    for line in text.splitlines():
        item = _extract_item(line)
        if item:
            items.append(item)
    return items


def format_markdown(items: List[Dict[str, Any]]) -> str:
    sections: Dict[str, List[Dict[str, Any]]] = {"blocker": [], "action": [], "prompt": []}
    for it in items:
        sections[it["type"]].append(it)

    md = ["# Agent Run Triage\n"]
    for typ, label in [("blocker", "🚧 Blockers"), ("action", "✅ Actions"), ("prompt", "💬 Follow‑up Prompts")]:
        md.append(f"## {label}\n")
        if not sections[typ]:
            md.append("*None*\n")
            continue
        for it in sorted(sections[typ], key=lambda x: (-x["urgency"], x["text"])):
            owner = f" (owner: {it['owner']})" if it["owner"] else ""
            md.append(f"- {it['text']}{owner} – urgency {it['urgency']}\n")
        md.append("\n")
    return "".join(md)


def run(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="agent-log-triage-cli",
        description="Triage agent run logs into blockers, actions, and next prompts",
    )
    parser.add_argument("logfile", type=Path, help="Path to the agent transcript or log file")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Write markdown runbook to this file (default: stdout)",
    )
    args = parser.parse_args(argv)

    try:
        text = args.logfile.read_text(encoding="utf-8")
    except OSError as e:
        parser.error(f"Cannot read {args.logfile}: {e}")

    items = parse_log(text)
    md = format_markdown(items)

    if args.output:
        try:
            args.output.write_text(md, encoding="utf-8")
        except OSError as e:
            parser.error(f"Cannot write to {args.output}: {e}")
    else:
        sys.stdout.write(md)

    return 0


if __name__ == "__main__":
    sys.exit(run())
