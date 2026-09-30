import pytest
from agent_log_triage_cli.core import parse_log, _base_urgency, _adjust_urgency, format_runbook

def test_parse_log_extracts_items():
    log = """
[BLOCKER] Database connection failed - Owner: alice
[ACTION] Restart service - Owner: bob
[PROMPT] User asked for help
[blocker] urgent: need to fix - Owner: charlie
"""
    items = parse_log(log)
    assert len(items) == 4
    # first item
    assert items[0]['type'] == 'blocker'
    assert items[0]['description'] == 'Database connection failed'
    assert items[0]['owner'] == 'alice'
    assert items[0]['urgency'] == 5
    # second item
    assert items[1]['type'] == 'action'
    assert items[1]['description'] == 'Restart service'
    assert items[1]['owner'] == 'bob'
    assert items[1]['urgency'] == 3
    # third item (no owner)
    assert items[2]['type'] == 'prompt'
    assert items[2]['description'] == 'User asked for help'
    assert items[2]['owner'] is None
    assert items[2]['urgency'] == 1
    # fourth item with urgency keyword
    assert items[3]['type'] == 'blocker'
    assert items[3]['description'] == 'urgent: need to fix'
    assert items[3]['owner'] == 'charlie'
    assert items[3]['urgency'] == 5  # base 5 +2 capped at 5

def test_adjust_urgency():
    # base action = 3
    assert _adjust_urgency(3, "normal") == 3
    assert _adjust_urgency(3, "high priority") == 4
    assert _adjust_urgency(3, "urgent issue") == 5  # 3+2 capped
    assert _adjust_urgency(3, "critical") == 5
    assert _adjust_urgency(3, "low") == 2
    # base blocker = 5 (should not exceed 5)
    assert _adjust_urgency(5, "high") == 5
    assert _adjust_urgency(5, "low") == 4
    # base prompt = 1 (should not go below 1)
    assert _adjust_urgency(1, "high") == 2
    assert _adjust_urgency(1, "low") == 1

def test_format_runbook():
    items = [
        {'type': 'blocker', 'description': 'DB down', 'owner': 'alice', 'urgency': 5},
        {'type': 'action', 'description': 'Restart', 'owner': None, 'urgency': 3},
        {'type': 'prompt', 'description': 'Ask user', 'owner': 'bob', 'urgency': 2},
    ]
    md = format_runbook(items)
    assert md.startswith("# Runbook\n")
    assert "## Blockers\n" in md
    assert "- [5/5] DB down (Owner: alice)" in md
    assert "## Actions\n" in md
    assert "- [3/5] Restart" in md
    assert "## Prompts\n" in md
    assert "- [2/5] Ask user (Owner: bob)" in md
    # empty case
    assert format_runbook([]) == "# Runbook\n\nNo items found.\n"
