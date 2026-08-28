import pytest
from agent_log_triage_cli.core import parse_log, validate_items, format_markdown


def test_parse_log_basic():
    text = """
    Blocker: Need API key
    Action: Write tests
    Owner: Alice
    Prompt: What is the deadline?
    """
    items = parse_log(text)
    assert len(items) == 4
    assert items[0]["type"] == "blocker"
    assert items[0]["text"] == "Blocker: Need API key"
    assert items[0]["owner"] is None
    assert items[1]["type"] == "action"
    assert items[1]["text"] == "Action: Write tests"
    assert items[2]["type"] == "owner"
    assert items[2]["text"] == "Owner: Alice"
    assert items[2]["owner"] == "Alice"
    assert items[3]["type"] == "prompt"
    assert items[3]["text"] == "Prompt: What is the deadline?"
    assert items[3]["owner"] is None


def test_validate_items():
    valid_items = [
        {"type": "action", "text": "Do something", "owner": None, "urgency": 1},
        {"type": "blocker", "text": "Stuck", "owner": "Bob", "urgency": 5},
    ]
    assert validate_items(valid_items) is True

    invalid_items = [
        {"type": "", "text": "Missing type"},
        {"type": "action", "text": ""},
    ]
    assert validate_items(invalid_items) is False

    missing_fields = [
        {"text": "No type"},
        {"type": "action"},
    ]
    assert validate_items(missing_fields) is False


def test_format_markdown():
    items = [
        {"type": "blocker", "text": "Need help", "owner": None, "urgency": 5},
        {"type": "action", "text": "Fix bug", "owner": "Bob", "urgency": 3},
        {"type": "owner", "text": "Owner: Carol", "owner": "Carol", "urgency": 1},
        {"type": "prompt", "text": "Next steps?", "owner": None, "urgency": 2},
    ]
    md = format_markdown(items)
    assert md.startswith("# Agent Log Triage Runbook")
    assert "## Blockers" in md
    assert "- [5/5] Need help" in md
    assert "## Actions" in md
    assert "- [3/5] Fix bug (Owner: Bob)" in md
    assert "## Owners" in md
    assert "- [1/5] Owner: Carol (Owner: Carol)" in md
    assert "## Follow‑up Prompts" in md
    assert "- [2/5] Next steps?" in md
    # Ensure blank line between sections
    assert md.count("\n\n") >= 3
