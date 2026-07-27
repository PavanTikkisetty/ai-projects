import argparse
import sys
from typing import List, Dict, Any

def read_log(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def parse_log(text: str) -> List[Dict[str, Any]]:
    items = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        # Determine type
        if "[BLOCKER]" in stripped:
            typ = "blocker"
        elif "[ACTION]" in stripped:
            typ = "action"
        elif "[PROMPT]" in stripped:
            typ = "prompt"
        else:
            continue
        # Extract owner
        owner = ""
        lower = stripped.lower()
        owner_idx = lower.find("owner:")
        if owner_idx != -1:
            # get text after "owner:"
            after = stripped[owner_idx + len("owner:"):].strip()
            # owner ends at first comma or end
            if "," in after:
                owner = after.split(",", 1)[0].strip()
            else:
                owner = after
            # Remove owner = stripped? Actually we need to remove owner part from text without owner part
            # remove the owner segment from stripped for cleaner text
            # we just keep original stripped and later we can remove owner part
            # For simplicity, we keep text as stripped without the marker and owner part
            # We'll reconstruct text by removing marker and owner substring
            # Let's just take stripped, remove marker, then remove owner part
            pass
        # Build base text without marker and owner
        base = stripped
        # Remove marker
        base = base.replace(f"[{typ.upper()}]", "", 1).strip()
        # Remove owner part if found
        if owner:
            # Remove "Owner: <owner>" case-insensitively
            import re
            base = re.sub(r"owner:\s*" + re.escape(owner), "", base, flags=re.IGNORECASE).strip(", ").strip()
        items.append({
            "type": typ,
            "text": base,
            "owner": owner,
        })
    return items

def score_items(items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    urgency_map = {"blocker": 3, "action": 2, "prompt": 1}
    for it in items:
        it["urgency"] = urgency_map.get(it["type"], 0)
    return items

def format_markdown(items: List[Dict[str, Any]]) -> str:
    from collections import defaultdict
    grouped = defaultdict(list)
    for it in items:
        grouped[it["type"]].append(it)
    sections = []
    type_labels = {
        "blocker": "## Blockers",
        "action": "## Actions",
        "prompt": "## Next Prompts",
    }
    for typ in ("blocker", "action", "prompt"):
        if typ not in grouped:
            continue
        lines = [type_labels[typ]]
        for it in grouped[typ]:
            owner_part = f" (Owner: {it['owner']})" if it["owner"] else ""
            urgency_part = f" [Urgency: {it['urgency']}]"
            lines.append(f"- {it['text']}{owner_part}{urgency_part}")
        sections.append("\n".join(lines))
    return "\n\n".join(sections)

def _main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Triage agent run logs into blockers, actions, and next prompts"
    )
    parser.add_argument("logfile", help="Path to the agent transcript or log file")
    parser.add_argument(
        "-o",
        "--output",
        metavar="FILE",
        help="Write markdown runbook to FILE (default: stdout)",
    )
    args = parser.parse_args(argv)

    try:
        text = read_log(args.logfile)
    except OSError as e:
        print(f"Error reading log file: {e}", file=sys.stderr)
        return 1

    items = parse_log(text)
    items = score_items(items)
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

def run(argv: List[str] | None = None) -> int:
    return _main(argv)

if __name__ == "__main__":
    sys.exit(run())
