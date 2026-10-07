import argparse
import sys
from pathlib import Path
from typing import List, Dict, Any


def read_log(path: Path) -> List[str]:
    """Read a log file and return its lines."""
    try:
        return path.read_text(encoding="utf-8").splitlines()
    except OSError as e:
        sys.stderr.write(f"Error reading {path}: {e}\n")
        return []


def _extract_owner(line: str) -> str:
    """Return owner substring if line contains 'owner:' (case‑insensitive)."""
    import re
    m = re.search(r"owner\s*[:=]\s*([^\s]+)", line, re.IGNORECASE)
    return m.group(1) if m else ""


def _score_item(item_type: str, line: str) -> int:
    """Assign an urgency score based on type and keywords."""
    base = {"blocker": 3, "action": 2, "prompt": 1}.get(item_type, 0)
    if any(k in line.upper() for k in ("CRITICAL", "URGENT", "ASAP", "IMMEDIATE")):
        base += 2
    elif any(k in line.upper() for k in ("HIGH", "IMPORTANT")):
        base += 1
    return base


def parse_log(lines: List[str]) -> List[Dict[str, Any]]:
    """Parse raw log lines into structured items."""
    items: List[Dict[str, Any]] = []
    for ln in lines:
        ln_stripped = ln.strip()
        if not ln_stripped:
            continue
        item_type = None
        upper = ln_stripped.upper()
        if "ERROR" in upper or "FAIL" in upper or "BLOCK" in upper:
            item_type = "blocker"
        elif "TODO" in upper or "ACTION" in upper or "NEED" in upper:
            item_type = "action"
        elif ln_stripped.endswith("?"):
            item_type = "prompt"
        if item_type is None:
            continue
        owner = _extract_owner(ln_stripped)
        urgency = _score_item(item_type, ln_stripped)
        items.append(
            {
                "type": item_type,
                "text": ln_stripped,
                "owner": owner,
                "urgency": urgency,
            }
        )
    return items


def format_markdown(items: List[Dict[str, Any]]) -> str:
    """Format items as a Markdown runbook."""
    if not items:
        return "# Runbook\n\nNo items found.\n"
    lines = ["# Runbook\n"]
    # Group by type for readability
    grouped: Dict[str, List[Dict[str, Any]]] = {}
    for it in items:
        grouped.setdefault(it["type"], []).append(it)
    type_order = ["blocker", "action", "prompt"]
    for t in type_order:
        if t not in grouped:
            continue
        lines.append(f"## {t.capitalize()}s\n")
        for it in sorted(grouped[t], key=lambda x: (-x["urgency"], x["text"])):
            owner_part = f" (owner: {it['owner']})" if it["owner"] else ""
            lines.append(
                f"- [{it['urgency']}] {it['text']}{owner_part}\n"
            )
        lines.append("")
    return "\n".join(lines)


def run(argv: List[str] | None = None) -> int:
    """Entry point for the CLI."""
    parser = argparse.ArgumentParser(
        description="Triage agent run logs into blockers, actions, and next prompts"
    )
    parser.add_argument(
        "logfile",
        type=Path,
        help="Path to the agent transcript or log file",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Write Markdown runbook to FILE (default: stdout)",
    )
    args = parser.parse_args(argv)

    if not args.logfile.is_file():
        sys.stderr.write(f"Log file not found: {args.logfile}\n")
        return 1

    lines = read_log(args.logfile)
    if not lines:
        return 1
    items = parse_log(lines)
    md = format_markdown(items)
    if args.output:
        try:
            args.output.write_text(md, encoding="utf-8")
        except OSError as e:
            sys.stderr.write(f"Error writing output: {e}\n")
            return 1
    else:
        sys.stdout.write(md)
    return 0


if __name__ == "__main__":
    sys.exit(run())
