import argparse
import pathlib
import re
import sys
from typing import List, Dict

def parse_log(text: str) -> List[Dict]:
    items: List[Dict] = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        lower = line.lower()
        if 'blocker' in lower or 'blocked' in lower:
            typ = 'blocker'
        elif 'action' in lower or 'todo' in lower:
            typ = 'action'
        elif 'prompt' in lower or 'next' in lower:
            typ = 'prompt'
        else:
            continue
        owner = None
        m = re.search(r'owner\s*[:=]\s*([^\s]+)', line, re.IGNORECASE)
        if m:
            owner = m.group(1)
        items.append({'raw': line, 'type': typ, 'owner': owner})
    return items

def score_item(item: Dict) -> int:
    return {'blocker': 3, 'action': 2, 'prompt': 1}.get(item['type'], 0)

def format_markdown(items: List[Dict]) -> str:
    sections = {
        'blocker': '## Blockers',
        'action': '## Actions',
        'prompt': '## Follow-up Prompts'
    }
    out = ['# Agent Log Triage Runbook']
    for typ, title in sections.items():
        subset = [i for i in items if i['type'] == typ]
        if not subset:
            continue
        out.append(title)
        for i in subset:
            urgency = score_item(i)
            owner_part = f" (Owner: {i['owner']})" if i['owner'] else ''
            out.append(f"- {urgency}/3: {i['raw']}{owner_part}")
        out.append('')
    return '\n'.join(out).strip() + '\n'

def _validate_path(path: str) -> bool:
    p = pathlib.Path(path)
    return p.is_file() and p.exists()

def run(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog='agent-log-triage-cli',
        description='Triage agent run logs into blockers, actions, and next prompts'
    )
    parser.add_argument('logfile', help='Path to agent transcript or log file')
    parser.add_argument('-o', '--output', help='Write markdown runbook to FILE (default: stdout)')
    args = parser.parse_args(argv)

    if not _validate_path(args.logfile):
        print(f"Error: log file '{args.logfile}' not found or not a file.", file=sys.stderr)
        return 1

    try:
        text = pathlib.Path(args.logfile).read_text(encoding='utf-8')
    except OSError as e:
        print(f"Error reading file: {e}", file=sys.stderr)
        return 1

    items = parse_log(text)
    md = format_markdown(items)

    if args.output:
        try:
            pathlib.Path(args.output).write_text(md, encoding='utf-8')
        except OSError as e:
            print(f"Error writing output: {e}", file=sys.stderr)
            return 1
    else:
        print(md)

    return 0

if __name__ == '__main__':
    sys.exit(run())
