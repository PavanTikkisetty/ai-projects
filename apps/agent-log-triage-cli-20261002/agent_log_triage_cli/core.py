import argparse
import sys
from typing import List, Dict, Any

def parse_log(text: str) -> Dict[str, List[str]]:
    """Extract blockers, actions, owners, and follow‑up prompts from log text."""
    sections: Dict[str, List[str]] = {
        "blockers": [],
        "actions": [],
        "owners": [],
        "prompts": [],
    }
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        low = stripped.lower()
        if "blocker" in low:
            sections["blockers"].append(stripped)
        if "action" in low:
            sections["actions"].append(stripped)
        if "owner" in low:
            sections["owners"].append(stripped)
        if "prompt" in low or "follow-up" in low:
            sections["prompts"].append(stripped)
    return sections

def score_item(text: str) -> int:
    """Return an urgency score (0‑3) based on keywords in the text."""
    low = text.lower()
    if "critical" in low:
        return 3
    if "high" in low:
        return 2
    if "medium" in low:
        return 1
    if "low" in low:
        return 0
    return 1  # default medium urgency

def score_sections(sections: Dict[str, List[str]]) -> Dict[str, List[Dict[str, Any]]]:
    """Attach a score to each item in the sections."""
    scored: Dict[str, List[Dict[str, Any]]] = {}
    for key, items in sections.items():
        scored[key] = [{"text": item, "score": score_item(item)} for item in items]
    return scored

def format_markdown(scored: Dict[str, List[Dict[str, Any]]]) -> str:
    """Produce a markdown runbook from scored sections."""
    lines: List[str] = ["# Agent Run Triage\n"]
    section_titles = {
        "blockers": "## Blockers",
        "actions": "## Actions",
        "owners": "## Owners",
        "prompts": "## Follow‑up Prompts",
    }
    for key, title in section_titles.items():
        lines.append(title)
        if not scored[key]:
            lines.append("*None identified*")
        else:
            for entry in scored[key]:
                lines.append(f"- [{entry['score']}/3] {entry['text']}")
        lines.append("")  # blank line between sections
    return "\n".join(lines)

def run(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Triage agent run logs into blockers, actions, owners, and next prompts."
    )
    parser.add_argument(
        "input",
        help="Path to the agent transcript or log file.",
    )
    parser.add_argument(
        "-o",
        "--output",
        help="Write markdown runbook to FILE (default: stdout).",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Print progress to stderr.",
    )
    args = parser.parse_args(argv)

    try:
        with open(args.input, "r", encoding="utf-8") as f:
            raw = f.read()
    except OSError as exc:
        if args.verbose:
            print(f"Error reading {args.input}: {exc}", file=sys.stderr)
        return 1

    if args.verbose:
        print(f"Parsed {len(raw.splitlines())} lines from {args.input}", file=sys.stderr)

    sections = parse_log(raw)
    scored = score_sections(sections)
    markdown = format_markdown(scored)

    out_stream = sys.stdout
    if args.output:
        try:
            out_stream = open(args.output, "w", encoding="utf-8")
        except OSError as exc:
            if args.verbose:
                print(f"Error opening {args.output}: {exc}", file=sys.stderr)
            return 1
    with out_stream if args.output else sys.stdout as f:
        f.write(markdown)
        if not args.output:
            f.write("\n")  # ensure newline when printing to terminal

    if args.verbose:
        print("Triage complete.", file=sys.stderr)
    return 0

if __name__ == "__main__":
    sys.exit(run())
