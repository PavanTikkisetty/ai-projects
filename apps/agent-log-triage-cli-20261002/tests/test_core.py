from agent_log_triage_cli.core import parse_log, score_item, score_sections, format_markdown

def test_parse_log_extracts_sections():
    sample = (
        "Blocker: Database connection failed\n"
        "Action: Restart the service\n"
        "Owner: alice@example.com\n"
        "Prompt: What should we do next?\n"
        "follow-up: Check logs after restart\n"
        "irrelevant line\n"
    )
    result = parse_log(sample)
    assert result["blockers"] == ["Blocker: Database connection failed"]
    assert result["actions"] == ["Action: Restart the service"]
    assert result["owners"] == ["Owner: alice@example.com"]
    assert result["prompts"] == [
        "Prompt: What should we do next?",
        "follow-up: Check logs after restart",
    ]

def test_score_item_returns_correct_scores():
    assert score_item("Critical failure") == 3
    assert score_item("High priority") == 2
    assert score_item("Medium risk") == 1
    assert score_item("Low impact") == 0
    # default medium when no keyword matches
    assert score_item("Something else") == 1

def test_format_markdown_output():
    scored = {
        "blockers": [{"text": "DB down", "score": 3}],
        "actions": [],  # empty -> None identified
        "owners": [{"text": "Bob", "score": 1}],
        "prompts": [{"text": "Next steps?", "score": 2}],
    }
    md = format_markdown(scored)
    # header
    assert md.startswith("# Agent Run Triage\n")
    # sections
    assert "## Blockers\n- [3/3] DB down" in md
    assert "## Actions\n*None identified*" in md
    assert "## Owners\n- [1/3] Bob" in md
    assert "## Follow‑up Prompts\n- [2/3] Next steps?" in md
    # ensure blank line between sections (double newline)
    assert "\n\n" in md
