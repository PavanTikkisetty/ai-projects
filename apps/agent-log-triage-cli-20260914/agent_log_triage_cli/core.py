import argparse
import re
import sys
from typing import List, Dict, Any

def extract_items(lines: List[str]) -> List[Dict[str, Any]]:
    items = []
    for i, line in enumerate(lines, start=1):
        line = line.strip()
        if not line:
            continue
        m = re.match(r'\[(BLOCKER|ACTION|PROMPT)\]\s*(.*)', line, re.I)
        if not m:
            continue
        typ = m.group(1).upper()
        rest = m.group(2).strip()
        owner = None
        owner_match = re.search(r'owner:\s*([^\s,]+)', rest, re.I)
        if owner_match:
            owner = owner_match.group(1)
            rest = re.sub(r'owner:\s*[^\s,]+', '', rest, flags=re.I).strip()
        urgency = score_urgency(typ, rest)
        items.append({
            'type': typ,
            'description': rest,
            'owner': owner,
            'line': i,
            'urgency': urgency
        })
    return items

def score_urgency(typ: str, description: str) -> int:
    base = {'BLOCKER': 3, 'ACTION': 2, 'PROMPT': 1}[typ]
    if re.search(r'\b(urgent|critical|asap|immediately)\b', description, re.I):
        base += 1
    return base

def format_markdown(items: List[Dict[str, Any]]) -> str:
    lines = ["# Agent Run Triage Runbook\n"]
    groups = {'BLOCKER': [], 'ACTION': [], 'PROMPT': []}
    for it in items:
        groups[it['type']].append(it)
    for typ in ['BLOCKER', 'ACTION', 'PROMPT']:
        if groups[typ]:
            lines.append(f"## {typ.capitalize()}s\n")
            for it in groups[typ]:
                owner_part = f" (Owner: {it['owner']})" if it['owner'] else ""
                lines.append(f"- {it['description']}{owner_part} - Urgency: {it['urgency']} (line {it['line']})")
            lines.append("")
    return "\n".join(lines)

def parse_log(text: str) -> List[Dict[str, Any]]:
    return extract_items(text.splitlines())

def validate_items(items: List[Dict[str, Any]]) -> bool:
    return all(it.get('description') for it in items)

def run(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog='agent-log-triage-cli',
        description='Triage agent run logs into blockers, actions, and next prompts'
    )
    parser.add_argument('input', help='Path to agent transcript or log file')
    parser.add_argument('-o', '--output', help='Write markdown runbook to FILE (default: stdout)')
    args = parser.parse_args(argv)

    try:
        with open(args.input, 'r', encoding='utf-8') as f:
            text = f.read()
    except OSError as e:
        print(f"Error reading input file: {e}", file=sys.stderr)
        return 1

    items = parse_log(text)
    if not validate_items(items):
        print("Error: parsed items failed validation", file=sys.stderr)
        return 2

    md = format_markdown(items)
    if args.output:
        try:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(md)
        except OSError as e:
            print(f"Error writing output file: {e}", file=sys.stderr)
            return 3
    else:
        print(md)

    return 0

# Expose pure functions for testing
__all__ = [
    'extract_items',
    'score_urgency',
    'format_markdown',
    'parse_log',
    'validate_items',
    'run'
]
