import sys
from agent_log_triage_cli.core import (
    extract_items,
    score_urgency,
    format_markdown,
    parse_log,
    validate_items,
)

def test_extract_items():
    lines = [
        "[BLOCKER] Something owner: alice",
        "[ACTION] Do something",
        "[PROMPT] What next?",
        "",  # empty line should be skipped
        "[BLOCKER] Another",
    ]
    items = extract_items(lines)
    assert len(items) == 4
    assert items[0]["type"] == "BLOCKER"
    assert items[0]["description"] == "Something"
    assert items[0]["owner"] == "alice"
    assert items[0]["line"] == 1
    assert items[1]["type"] == "ACTION"
    assert items[1]["owner"] is None
    assert items[2]["type"] == "PROMPT"
    assert items[3]["line"] == 5  # line numbers count original lines

def test_score_urgency():
    assert score_urgency("BLOCKER", "") == 3
    assert score_urgency("ACTION", "urgent") == 3  # base 2 +1
    assert score_urgency("PROMPT", "ASAP") == 2   # base 1 +1
    assert score_urgency("ACTION", "normal") == 2
    assert score_urgency("BLOCKER", "critical") == 4  # base 3 +1

def test_format_markdown():
    items = [
        {"type": "BLOCKER", "description": "Fix bug", "owner": "bob", "line": 5, "urgency": 4},
        {"type": "ACTION", "description": "Write test", "owner": None, "line": 6, "urgency": 2},
        {"type": "PROMPT", "description": "Ask?", "owner": "alice", "line": 7, "urgency": 1},
    ]
    md = format_markdown(items)
    assert "# Agent Run Triage Runbook" in md
    assert "## Blockers" in md
    assert "- Fix bug (Owner: bob) - Urgency: 4 (line 5)" in md
    assert "## Actions" in md
    assert "- Write test - Urgency: 2 (line 6)" in md
    assert "## Prompts" in md
    assert "- Ask? (Owner: alice) - Urgency: 1 (line 7)" in md

def test_parse_log():
    text = "[BLOCKER] Something\n[ACTION] Else"
    items = parse_log(text)
    assert len(items) == 2
    assert items[0]["type"] == "BLOCKER"
    assert items[1]["type"] == "ACTION"

def test_validate_items():
    good = [{"type": "BLOCKER", "description": "desc", "owner": None, "line": 1, "urgency": 3}]
    bad = [{"type": "BLOCKER", "description": "", "owner": None, "line": 1, "urgency": 3}]
    assert validate_items(good) is True
    assert validate_items(bad) is False
