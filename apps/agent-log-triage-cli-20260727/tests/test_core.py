import pytest
from agent_log_triage_cli.core import read_log, parse_log, score_items, format_markdown

def test_parse_log():
    text = """
    [BLOCKER] Owner: Alice, need to fix X
    [ACTION] Owner: Bob, do Y
    [PROMPT] Owner: Carol, what about Z
    """
    items = parse_log(text)
    assert len(items) == 3
    assert items[0]["type"] == "blocker"
    assert items[0]["owner"] == "Alice"
    assert items[0]["text"] == "need to fix X"
    assert items[1]["type"] == "action"
    assert items[1]["owner"] == "Bob"
    assert items[1]["text"] == "do Y"
    assert items[2]["type"] == "prompt"
    assert items[2]["owner"] == "Carol"
    assert items[2]["text"] == "what about Z"

def test_score_items():
    items = [
        {"type": "blocker", "text": "", "owner": ""},
        {"type": "action", "text": "", "owner": ""},
        {"type": "prompt", "text": "", "owner": ""},
    ]
    scored = score_items(items)
    assert scored[0]["urgency"] == 3
    assert scored[1]["urgency"] == 2
    assert scored[2]["urgency"] == 1

def test_format_markdown():
    items = [
        {"type": "blocker", "text": "Fix crash", "owner": "Alice", "urgency": 3},
        {"type": "action", "text": "Update docs", "owner": "", "urgency": 2},
        {"type": "prompt", "text": "Decide on UI", "owner": "Bob", "urgency": 1},
    ]
    md = format_markdown(items)
    assert "## Blockers" in md
    assert "- Fix crash (Owner: Alice) [Urgency: 3]" in md
    assert "## Actions" in md
    assert "- Update docs [Urgency: 2]" in md
    assert "## Next Prompts" in md
    assert "- Decide on UI (Owner: Bob) [Urgency: 1]" in md
