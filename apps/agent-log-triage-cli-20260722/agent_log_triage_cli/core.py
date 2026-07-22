import argparse
import sys
from typing import List, Dict

def extract_items(lines: List[str]) -> List[Dict[str, str]]:
    """Extract raw items from log lines."""
    items = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        low = line.lower()
        if 'blocker' in low:
            typ = 'blocker'
        elif 'action' in low:
            typ = 'action'
        elif 'owner' in low:
            typ = 'owner'
        elif 'prompt' in low or 'follow-up' in low:
            typ = 'prompt'
        else:
            continue
        # Assume format "TYPE: description"
        parts = line.split(':', 1)
        text = parts[1].strip() if len(parts) > 1 else line
        items.append({'type': typ, 'text': text})
    return items

def _urgency_from_text(text: str) -> int:
    t = text.lower()
    if any(w in t for w in ('critical', 'urgent', 'immediate', 'blocked')):
        return 5
    if any(w in t for w in ('high', 'important', 'soon')):
        return 4
    if any(w in t for w in ('medium', 'moderate')):
        return 3
    if any(w in t for w in ('low', 'minor')):
        return 2
    return 1

def score_items(items: List[Dict[str, str]]) -> List[Dict[str, object]]:
    """Add urgency score (1‑5) to each item."""
    for it in items:
        it['urgency'] = _urgency_from_text(it['text'])
    return items

def format_runbook(items: List[Dict[str, object]]) -> str:
    """Create a markdown runbook from scored items."""
    sections = {
        'blocker': '## Blockers',
        'action': '## Actions',
        'owner': '## Owners',
        'prompt': '## Next Prompts'
    }
    out = ['# Agent Runbook\n']
    for typ, header in sections.items():
        out.append(header)
        typ_items = [it for it in items if it['type'] == typ]
        if not typ_items:
            out.append('*None*')
        else:
            for it in typ_items:
                out.append(f"- [{it['urgency']}/5] {it['text']}")
        out.append('')  # blank line
    return '\n'.join(out)

def write_output(markdown: str, output_path: str | None) -> None:
    """Write markdown to file or stdout."""
    if output_path:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(markdown)
    else:
        print(markdown)

def run(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description='Triage agent run logs into blockers, actions, and next prompts'
    )
    parser.add_argument('logfile', help='Path to agent transcript or log file')
    parser.add_argument('-o', '--output', help='Write markdown runbook to FILE (default: stdout)')
    args = parser.parse_args(argv)

    try:
        with open(args.logfile, 'r', encoding='utf-8') as f:
            content = f.read()
    except OSError as e:
        print(f'Error reading log file: {e}', file=sys.stderr)
        return 1

    items = extract_items(content.splitlines())
    scored = score_items(items)
    md = format_runbook(scored)
    write_output(md, args.output)
    return 0

if __name__ == '__main__':
    sys.exit(run())
