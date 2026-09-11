import pytest
from agent_log_triage_cli.core import parse_log, score_item, format_markdown

def test_parse_log_extracts_items():
    lines = [
        "Blocker: Database connection failed owner: alice",
        "Action: Restart the service",
        "Prompt: What should we do next? assigned to: bob",
        "Irrelevant line",
        "",
        "blocker: another issue",
    ]
    items = parse_log(lines)
    assert len(items) == 4
    assert items[0]["type"] == "blocker"
    assert items[0]["owner"] == "alice"
    assert items[1]["type"] == "action"
    assert items[1]["owner"] is None
    assert items[2]["type"] == "prompt"
    assert items[2]["owner"] == "bob"
    assert items[3]["type"] == "blocker"
    assert items[3]["owner"] is None

def test_score_item_returns_correct_scores():
    assert score_item({"type": "blocker"}) == 3
    assert score_item({"type": "action"}) == 2
    assert score_item({"type": "prompt"}) == 1

def test_format_markdown_groups_and_scores():
    items = [
        {"type": "blocker", "text": "DB down", "owner": "alice"},
        {"type": "action", "text": "Restart DB", "owner": None},
        {"type": "prompt", "text": "Next steps?", "owner": "bob"},
    ]
    md = format_markdown(items)
    # Check headings present
    assert "# Agent Run Triage Runbook\n" in md
    assert "## Blockers\n" in md
    assert "## Actions\n" in md
    assert "## Follow‑up Prompts\n" in md
    # Check each entry appears with correct score and owner formatting
    assert "- [3/3] DB down (Owner: alice)" in md
    assert "- [2/3] Restart DB" in md
    assert "- [1/3] Next steps? (Owner: bob)" in md
