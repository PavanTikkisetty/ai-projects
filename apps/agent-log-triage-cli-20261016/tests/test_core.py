import pytest
from agent_log_triage_cli.core import parse_log, score_item, enrich_items, format_markdown

def test_parse_log():
    text = """[BLOCKER] Server down | owner: Alice
[ACTION] Restart service | owner: Bob
[PROMPT] What next steps?
[BLOCKER] Critical error"""
    items = parse_log(text)
    assert len(items) == 4
    assert items[0] == {"type": "BLOCKER", "description": "Server down", "owner": "Alice"}
    assert items[1] == {"type": "ACTION", "description": "Restart service", "owner": "Bob"}
    assert items[2] == {"type": "PROMPT", "description": "What next steps?", "owner": ""}
    assert items[3] == {"type": "BLOCKER", "description": "Critical error", "owner": ""}

def test_score_item():
    assert score_item({"description": "Critical failure"}) == 3
    assert score_item({"description": "Urgent issue"}) == 3
    assert score_item({"description": "Blocked process"}) == 3
    assert score_item({"description": "Failed test"}) == 3
    assert score_item({"description": "High priority"}) == 2
    assert score_item({"description": "Soon deadline"}) == 2
    assert score_item({"description": "Important update"}) == 2
    assert score_item({"description": "Low"}) == 1
    assert score_item({"description": ""}) == 1

def test_enrich_items():
    raw = [
        {"type": "blocker", "description": "test", "owner": ""},
        {"type": "action", "description": "another", "owner": "Bob"},
    ]
    enriched = enrich_items(raw)
    assert enriched[0]["type"] == "Blocker"
    assert enriched[0]["urgency"] == 1
    assert enriched[1]["type"] == "Action"
    assert enriched[1]["urgency"] == 1  # description has no keywords
    # ensure original dicts not mutated
    assert raw[0].get("urgency") is None

def test_format_markdown():
    items = [
        {"type": "Blocker", "description": "Server down", "owner": "Alice", "urgency": 3},
        {"type": "Action", "description": "Restart", "owner": "", "urgency": 2},
        {"type": "Prompt", "description": "Next?", "owner": "Bob", "urgency": 1},
    ]
    md = format_markdown(items)
    assert md.startswith("# Agent Log Triage Runbook")
    assert "## Blockers\n" in md
    assert "- **Server down** (Owner: Alice) – Urgency: 3/3" in md
    assert "## Actions\n" in md
    assert "- **Restart** – Urgency: 2/3" in md
    assert "## Prompts\n" in md
    assert "- **Next?** (Owner: Bob) – Urgency: 1/3" in md
    # ensure trailing newline
    assert md.endswith("\n")
