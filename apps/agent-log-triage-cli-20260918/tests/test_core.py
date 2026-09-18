import pytest
from agent_log_triage_cli.core import extract_items, _score_item, format_markdown, run

def test_extract_items_basic():
    lines = [
        "ERROR: cannot connect to db @alice",
        "TODO: update documentation owner: bob",
        "What next? discuss with team",
        "Just a comment",
    ]
    items = extract_items(lines)
    assert len(items) == 3
    # first item
    assert items[0]["type"] == "blocker"
    assert items[0]["owner"] == "alice"
    assert items[0]["urgency"] == 3  # base blocker
    # second item
    assert items[1]["type"] == "action"
    assert items[1]["owner"] == "bob"
    assert items[1]["urgency"] == 2  # base action
    # third item
    assert items[2]["type"] == "prompt"
    assert items[2]["owner"] is None
    assert items[2]["urgency"] == 1  # base prompt

def test_score_item_urgency_boost():
    # blocker base 3 + boost 2 = 5
    assert _score_item("blocker", "This is critical") == 5
    # action base 2 + boost 2 = 4
    assert _score_item("action", "Do this ASAP") == 4
    # prompt base 1 + no boost = 1
    assert _score_item("prompt", "Just a note") == 1

def test_format_markdown_output():
    items = [
        {"type": "blocker", "text": "DB down", "owner": "alice", "urgency": 5, "line": 1},
        {"type": "action", "text": "Restart service", "owner": None, "urgency": 2, "line": 2},
        {"type": "prompt", "text": "Next steps?", "owner": "bob", "urgency": 1, "line": 3},
    ]
    md = format_markdown(items)
    assert "# Agent Log Triage Runbook" in md
    assert "## Blockers" in md
    assert "- [5] DB down (owner: alice)" in md
    assert "## Actions" in md
    assert "- [2] Restart service" in md
    assert "## Prompts" in md
    assert "- [1] Next steps? (owner: bob)" in md
    # ensure blank line between sections
    assert md.count("\n\n") >= 2
