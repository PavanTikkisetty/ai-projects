import argparse
import csv
import json
import os
import sys
from collections import defaultdict
from typing import List, Dict, Any, Tuple

def load_data(path: str) -> List[Dict[str, Any]]:
    """Load records from a CSV or JSON file."""
    ext = os.path.splitext(path)[1].lower()
    with open(path, newline='') as f:
        if ext == '.csv':
            return list(csv.DictReader(f))
        elif ext == '.json':
            data = json.load(f)
            return data if isinstance(data, list) else [data]
        else:
            raise ValueError(f'Unsupported file format: {ext}')

def parse_record(raw: Dict[str, Any]) -> Dict[str, Any]:
    """Validate and convert a raw record to a normalized dict."""
    try:
        service = str(raw['service']).strip()
        owner = str(raw['owner']).strip()
        cost = float(raw['cost'])
        risk = float(raw['risk'])
        if cost < 0 or not (0 <= risk <= 1):
            raise ValueError
        return {'service': service, 'owner': owner, 'cost': cost, 'risk': risk}
    except (KeyError, ValueError, TypeError):
        raise ValueError(f'Invalid record: {raw}')

def group_records(records: List[Dict[str, Any]]) -> Dict[Tuple[str, str, float], Dict[str, Any]]:
    """Group records by (service, owner, risk) and aggregate cost and savings."""
    groups: Dict[Tuple[str, str, float], Dict[str, Any]] = defaultdict(
        lambda: {'service': '', 'owner': '', 'risk': 0.0, 'total_cost': 0.0, 'total_savings': 0.0}
    )
    for rec in records:
        key = (rec['service'], rec['owner'], rec['risk'])
        g = groups[key]
        g['service'] = rec['service']
        g['owner'] = rec['owner']
        g['risk'] = rec['risk']
        g['total_cost'] += rec['cost']
        g['total_savings'] += rec['cost'] * rec['risk']
    return groups

def rank_groups(groups: Dict[Tuple[str, str, float], Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Return groups sorted by estimated savings descending."""
    ranked = sorted(groups.values(), key=lambda x: x['total_savings'], reverse=True)
    return ranked

def format_markdown(groups: List[Dict[str, Any]]) -> str:
    """Format the ranked groups as a Markdown checklist."""
    lines = ['# Cloud Cost Savings Checklist', '']
    for i, g in enumerate(groups, 1):
        lines.append(
            f"{i}. [ ] Service: {g['service']}, Owner: {g['owner']}, "
            f"Risk: {g['risk']:.2f}, Estimated Savings: ${g['total_savings']:,.2f}"
        )
    return '\n'.join(lines)

def run(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description='Turn raw cloud spend exports into a prioritized savings checklist'
    )
    parser.add_argument('input', help='Path to CSV or JSON export')
    parser.add_argument('-o', '--output', help='Write markdown to file (default: stdout)')
    args = parser.parse_args(argv)

    try:
        raw = load_data(args.input)
        records = [parse_record(r) for r in raw]
        groups = group_records(records)
        ranked = rank_groups(groups)
        markdown = format_markdown(ranked)

        if args.output:
            with open(args.output, 'w') as f:
                f.write(markdown)
        else:
            print(markdown)
        return 0
    except Exception as exc:
        print(f'Error: {exc}', file=sys.stderr)
        return 1
