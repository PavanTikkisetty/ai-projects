import argparse
import sys
import os
import re

def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Triage agent run logs into blockers, actions, and next prompts"
    )
    parser.add_argument("logfile", help="Path to agent transcript or log file")
    parser.add_argument("-o", "--output", help="Write markdown runbook to FILE (default: stdout)")
    return parser.parse_args(argv)

def read_log(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.readlines()

OWNER_RE = re.compile(r"(?:owner:\s*|@)([^\s,;]+)", re.I)

def extract_owner(line):
    m = OWNER_RE.search(line)
    return m.group(1).strip() if m else ""

def urgency_score(line, base):
    score = base
    urgent = {"urgent", "critical", "error", "failed", "fail", "issue", "problem"}
    low = {"low", "minor", "info", "information"}
    lower = line.lower()
    for w in urgent:
        if w in lower:
            score += 1
    for w in low:
        if w in lower:
            score -= 1
    return max(1, score)

def parse_line(line):
    line = line.rstrip("\n")
    lower = line.lower()
    if "blocker" in lower or "blocked" in lower:
        typ, base = "blocker", 3
    elif "action" in lower or "todo" in lower or "task" in lower:
        typ, base = "action", 2
    elif "prompt" in lower or "next" in lower or "follow-up" in lower:
        typ, base = "prompt", 1
    else:
        return None
    owner = extract_owner(line)
    score = urgency_score(line, base)
    return {
        "type": typ,
        "description": line,
        "owner": owner,
        "urgency": score,
    }

def extract_items(lines):
    items = []
    for ln in lines:
        item = parse_line(ln)
        if item:
            items.append(item)
    return items

def format_markdown(items):
    sections = {
        "blocker": "## Blockers",
        "action": "## Actions",
        "prompt": "## Next Prompts",
    }
    md = ["# Agent Log Triage Runbook\n"]
    for typ, header in sections.items():
        md.append(header)
        typed = [i for i in items if i["type"] == typ]
        if not typed:
            md.append("*None*")
        else:
            for i in typed:
                owner_part = f" (owner: {i['owner']})" if i["owner"] else ""
                md.append(f"- {i['description']}{owner_part} – urgency {i['urgency']}")
        md.append("")
    return "\n".join(md)

def run(argv=None):
    args = parse_args(argv)
    if not os.path.isfile(args.logfile):
        sys.stderr.write(f"Error: log file not found: {args.logfile}\n")
        return 1
    try:
        lines = read_log(args.logfile)
    except OSError as e:
        sys.stderr.write(f"Error reading file: {e}\n")
        return 1
    items = extract_items(lines)
    md = format_markdown(items)
    if args.output:
        try:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(md)
        except OSError as e:
            sys.stderr.write(f"Error writing output: {e}\n")
            return 1
    else:
        sys.stdout.write(md)
    return 0

if __name__ == "__main__":
    sys.exit(run())
