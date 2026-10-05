import pytest
from agent_log_triage_cli.core import extract_items, score_items, format_runbook


def test_extract_items():
    lines = [
        "This is a blocker issue",
        "Just an action item",
        "Owner: alice",
        "Next prompt: do something",
        "prompt: remember to test",
        "",
        "   ",
        "No keyword here",
    ]
    result = extract_items(lines)
    assert result["blockers"] == ["This is a blocker issue"]
    assert result["actions"] == ["Just an action item"]
    assert result["owners"] == ["Owner: alice"]
    assert set(result["prompts"]) == {
        "Next prompt: do something",
        "prompt: remember to test",
    }


def test_score_items():
    items = {
        "blockers": ["Blocker A"],
        "actions": ["Action B"],
        "owners": ["Owner: C"],
        "prompts": ["Prompt D"],
    }
    scored = score_items(items)
    # Expect 4 items, sorted by score descending: blocker(3), action(2), owner(1), prompt(1)
    assert len(scored) == 4
    assert scored[0]["type"] == "blocker" and scored[0]["score"] == 3
    assert scored[1]["type"] == "action" and scored[1]["score"] == 2
    # owner and prompt both score 1; order between them is not guaranteed by score,
    # but they should appear after the higher scores.
    assert scored[2]["score"] == 1
    assert scored[3]["score"] == 1
    # Ensure all types present
    types = {item["type"] for item in scored}
    assert types == {"blocker", "action", "owner", "prompt"}


def test_format_runbook():
    scored = [
        {"type": "blocker", "text": "Blocker X", "score": 3},
        {"type": "action", "text": "Action Y", "score": 2},
        {"type": "owner", "text": "Owner: Z", "score": 1},
        {"type": "prompt", "text": "Prompt W", "score": 1},
    ]
    md = format_runbook(scored)
    lines = md.splitlines()
    assert lines[0] == "# Agent Log Triage Runbook"
    assert "## Blockers" in lines
    assert "- Blocker X (urgency: 3)" in lines
    assert "## Actions" in lines
    assert "- Action Y (urgency: 2)" in lines
    assert "## Owners" in lines
    assert "- Owner: Z (urgency: 1)" in lines
    assert "## Prompts" in lines
    assert "- Prompt W (urgency: 1)" in lines
    # Ensure blank line after each section
    assert "" in lines  # at least one blank line present
