import pytest
from agent_log_triage_cli.core import parse_log, score_items, format_runbook

def test_parse_log_extracts_categories():
    log = (
        "[BLOCKER] Database connection failed\n"
        "[ACTION] Restart service\n"
        "[OWNER] alice@example.com\n"
        "[PROMPT] What is the retry limit?\n"
        "[BLOCKER] Critical: out of memory\n"
        "[ACTION] Low priority: update docs\n"
    )
    result = parse_log(log)
    assert result["blockers"] == [
        "Database connection failed",
        "Critical: out of memory",
    ]
    assert result["actions"] == ["Restart service", "Low priority: update docs"]
    assert result["owners"] == ["alice@example.com"]
    assert result["prompts"] == ["What is the retry limit?"]

def test_score_items_assigns_correct_scores():
    parsed = {
        "blockers": ["Critical error", "High latency", "Low disk", "Normal issue"],
        "actions": ["Urgent fix", "High priority", "Low effort", "Regular task"],
        "owners": ["admin", "user"],
        "prompts": ["Question?"],
    }
    scored = score_items(parsed)
    # blockers
    assert scored["blockers"][0][1] == 3  # Critical
    assert scored["blockers"][1][1] == 2  # High
    assert scored["blockers"][2][1] == 0  # Low
    assert scored["blockers"][3][1] == 1  # default
    # actions
    assert scored["actions"][0][1] == 3  # Urgent
    assert scored["actions"][1][1] == 2  # High
    assert scored["actions"][2][1] == 0  # Low
    assert scored["actions"][3][1] == 1  # default
    # owners/prompts have no keywords -> default 1
    assert all(score == 1 for _, score in scored["owners"])
    assert all(score == 1 for _, score in scored["prompts"])

def test_format_runbook_produces_expected_markdown():
    scored = {
        "blockers": [("DB down", 3), ("Slow network", 1)],
        "actions": [("Restart", 2)],
        "owners": [("alice@example.com", 1)],
        "prompts": [("Next steps?", 1)],
    }
    md = format_runbook(scored)
    # Check headers and ordering
    assert md.startswith("# Agent Run Triage\n")
    assert "## Blockers\n" in md
    assert "## Actions\n" in md
    assert "## Owners\n" in md
    assert "## Prompts\n" in md
    # Check items with scores
    assert "- [3] DB down\n" in md
    assert "- [1] Slow network\n" in md
    assert "- [2] Restart\n" in md
    assert "- [1] alice@example.com\n" in md
    assert "- [1] Next steps?\n" in md
    # Ensure blank line after each section
    assert md.count("\n\n") >= 4  # at least one after each section
