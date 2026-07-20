import pytest
from agent_log_triage_cli.core import parse_log, _score_item, format_runbook

def test_parse_log_basic():
    text = (
        "BLOCKER: Something broken (owner: alice)\n"
        "ACTION: Fix it\n"
        "PROMPT: What next?"
    )
    items = parse_log(text)
    assert len(items) == 3
    assert items[0]["type"] == "blocker"
    assert items[0]["description"] == "Something broken"
    assert items[0]["owner"] == "alice"
    assert items[0]["urgency"] == 3
    assert items[1]["type"] == "action"
    assert items[1]["owner"] == ""
    assert items[1]["urgency"] == 2
    assert items[2]["type"] == "prompt"
    assert items[2]["owner"] == ""
    assert items[2]["urgency"] == 1

def test_score_item():
    assert _score_item("blocker") == 3
    assert _score_item("action") == 2
    assert _score_item("prompt") == 1
    assert _score_item("unknown") == 0

def test_format_runbook():
    items = [
        {"type": "blocker", "description": "DB down", "owner": "bob", "urgency": 3},
        {"type": "action", "description": "Restart service", "owner": "", "urgency": 2},
        {"type": "prompt", "description": "Check logs", "owner": "alice", "urgency": 1},
    ]
    md = format_runbook(items)
    assert "# Runbook" in md
    assert "## Blockers" in md
    assert "- [3] DB down (owner: bob)" in md
    assert "## Actions" in md
    assert "- [2] Restart service" in md
    assert "## Prompts" in md
    assert "- [1] Check logs (owner: alice)" in md
