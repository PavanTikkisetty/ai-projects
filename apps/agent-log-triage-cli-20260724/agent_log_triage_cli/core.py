import argparse
import sys
import os
import re

def parse_log(content: str):
    """Extract blockers, actions, and prompts from log text."""
    blockers, actions, prompts = [], [], []
    for line in content.splitlines():
        line = line.strip()
        if not line:
            continue
        if '[BLOCKER]' in line:
            text = line.split('[BLOCKER]', 1)[1].strip()
            blockers.append({'text': text, 'owner': None, 'score': 3})
        elif '[ACTION]' in line:
            rest = line.split('[ACTION]', 1)[1].strip()
            owner = None
            m = re.search(r'owner:\s*([^\s]+)', rest, re.I)
            if m:
                owner = m.group(1)
                rest = re.sub(r'owner:\s*[^\s]+', '', rest, flags=re.I).strip()
            actions.append({'text': rest, 'owner': owner, 'score': 2})
        elif '[PROMPT]' in line:
            text = line.split('[PROMPT]', 1)[1].strip()
            prompts.append({'text': text, 'owner': None, 'score': 1})
    return {'blockers': blockers, 'actions': actions, 'prompts': prompts}

def format_markdown(data):
    """Convert parsed data into a markdown runbook string."""
    out = ['# Agent Run Triage Runbook\n']
    for section, title in [
        ('blockers', '## Blockers'),
        ('actions', '## Actions'),
        ('prompts', '## Next Prompts')
    ]:
        out.append(title)
        items = data.get(section, [])
        if not items:
            out.append('*None*')
        else:
            for it in items:
                owner_part = f" (owner: {it['owner']})" if it.get('owner') else ''
                out.append(f"- [{it['score']}] {it['text']}{owner_part}")
        out.append('')
    return '\n'.join(out)

def validate_path(path):
    if not os.path.isfile(path):
        raise FileNotFoundError(f"Log file not found: {path}")

def run(argv=None):
    parser = argparse.ArgumentParser(
        description='Triage agent run logs into blockers, actions, and next prompts'
    )
    parser.add_argument('logfile', help='Path to agent transcript or log file')
    parser.add_argument('-o', '--output', help='Write markdown runbook to FILE', metavar='FILE')
    args = parser.parse_args(argv)

    try:
        validate_path(args.logfile)
        with open(args.logfile, 'r', encoding='utf-8') as f:
            content = f.read()
        data = parse_log(content)
        md = format_markdown(data)
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(md)
            print(f'Runbook written to {args.output}')
        else:
            print(md)
        return 0
    except Exception as e:
        print(f'Error: {e}', file=sys.stderr)
        return 1

if __name__ == '__main__':
    sys.exit(run())
