import pytest
from agent_log_triage_cli.core import extract_items, score_items, format_runbook

def test_extract_items():
    lines = [
        "Blocker: Database connection failed",
        "Action: Restart service",
        "Owner: Alice",
        "Prompt: What is the next step?",
        "follow-up: Check logs",
        "irrelevant line",
        ""
    ]
    items = extract_items(lines)
    assert len(items) == 5
    assert items[0]['type'] == 'blocker'
    assert items[0]['text'] == 'Database connection failed'
    assert items[1]['type'] == 'action'
    assert items[1]['text'] == 'Restart service'
    assert items[2]['type'] == 'owner'
    assert items[2]['text'] == 'Alice'
    assert items[3]['type'] == 'prompt'
    assert items[3]['text'] == 'What is the next step?'
    assert items[4]['type'] == 'prompt'
    assert items[4]['text'] == 'Check logs'

def test_score_items():
    items = [
        {'type': 'blocker', 'text': 'Critical issue'},
        {'type': 'action', 'text': 'Low priority task'},
        {'type': 'owner', 'text': 'Medium review needed'},
        {'type': 'prompt', 'text': 'Follow up soon'},
    ]
    scored = score_items(items)
    assert scored[0]['urgency'] == 5  # critical
    assert scored[1]['urgency'] == 2  # low
    assert scored[2]['urgency'] == 3  # medium
    assert scored[3]['urgency'] == 4  # soon

def test_format_runbook():
    items = [
        {'type': 'blocker', 'text': 'DB down', 'urgency': 5},
        {'type': 'action', 'text': 'Restart', 'urgency': 3},
        {'type': 'owner', 'text': 'Bob', 'urgency': 1},
        {'type': 'prompt', 'text': 'What next?', 'urgency': 4},
    ]
    md = format_runbook(items)
    assert '# Agent Runbook\n' in md
    assert '## Blockers' in md
    assert '- [5/5] DB down' in md
    assert '## Actions' in md
    assert '- [3/5] Restart' in md
    assert '## Owners' in md
    assert '- [1/5] Bob' in md
    assert '## Next Prompts' in md
    assert '- [4/5] What next?' in md
