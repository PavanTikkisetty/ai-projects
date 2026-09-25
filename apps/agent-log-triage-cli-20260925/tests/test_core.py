import pytest
from agent_log_triage_cli.core import parse_log, format_markdown, _extract_item


def test_extract_item_blocker():
    line = "I am blocked by the database"
    item = _extract_item(line)
    assert item is not None
    assert item["type"] == "blocker"
    assert item["urgency"] == 3
    assert item["owner"] is None


def test_extract_item_action_with_owner():
    line = "@alice need to update the README"
    item = _extract_item(line)
    assert item is not None
    assert item["type"] == "action"
    assert item["owner"] == "alice"
    assert item["urgency"] == 2


def test_parse_log_mixed():
    text = "\n".join([
        "Some random line",
        "I have a question about the API",
        "@bob blocked on login",
        "We should refactor the module",
    ])
    items = parse_log(text)
    assert len(items) == 3
    types = {i["type"] for i in items}
    assert types == {"prompt", "blocker", "action"}
    blocker = next(i for i in items if i["type"] == "blocker")
    assert blocker["urgency"] == 3
    assert blocker["owner"] == "bob"


def test_format_markdown_output():
    items = [
        {"type": "blocker", "text": "Database down", "owner": "sam", "urgency": 3},
        {"type": "action", "text": "Write tests", "owner": None, "urgency": 2},
        {"type": "prompt", "text": "Any ideas?", "owner": "lee", "urgency": 1},
    ]
    md = format_markdown(items)
    assert "# Agent Run Triage\n" in md
    assert "## 🚧 Blockers\n" in md
    assert "- Database down (owner: sam) – urgency 3" in md
    assert "## ✅ Actions\n" in md
    assert "- Write tests – urgency 2" in md
    assert "## 💬 Follow‑up Prompts\n" in md
    assert "- Any ideas? (owner: lee) – urgency 1" in md
