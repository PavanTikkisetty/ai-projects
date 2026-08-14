import io
import sys
from agent_log_triage_cli.core import parse_log, add_scores, format_markdown, run


def test_parse_log_extracts_items():
    log_text = """
    BLOCKER: Database connection failed
    ACTION: Restart service
    OWNER: alice@example.com
    PROMPT: What is the expected latency?
    BLOCKER: Missing config file
    """
    result = parse_log(log_text)
    assert result["blockers"] == [
        {"text": "Database connection failed"},
        {"text": "Missing config file"},
    ]
    assert result["actions"] == [{"text": "Restart service"}]
    assert result["owners"] == [{"text": "alice@example.com"}]
    assert result["prompts"] == [{"text": "What is the expected latency?"}]


def test_add_scores_assigns_correct_urgency():
    parsed = {
        "blockers": [{"text": "DB down"}],
        "actions": [{"text": "Retry"}],
        "owners": [{"text": "bob"}],
        "prompts": [{"text": "Details?"}],
    }
    score_map = {"blockers": 5, "actions": 3, "prompts": 1, "owners": 0}
    scored = add_scores(parsed, score_map)
    assert scored["blockers"] == [{"text": "DB down", "score": 5}]
    assert scored["actions"] == [{"text": "Retry", "score": 3}]
    assert scored["owners"] == [{"text": "bob", "score": 0}]
    assert scored["prompts"] == [{"text": "Details?", "score": 1}]


def test_format_markdown_produces_expected_sections():
    scored_data = {
        "blockers": [{"text": "High latency", "score": 4}],
        "actions": [{"text": "Scale up", "score": 2}],
        "owners": [],
        "prompts": [{"text": "Any logs?", "score": 1}],
    }
    md = format_markdown(scored_data)
    assert "# Agent Log Triage Runbook\n" in md
    assert "## Blockers" in md
    assert "- High latency (Urgency: 4)" in md
    assert "## Actions" in md
    assert "- Scale up (Urgency: 2)" in md
    assert "## Owners" in md
    assert "*None*" in md
    assert "## Follow‑up Prompts" in md
    assert "- Any logs? (Urgency: 1)" in md


def test_run_reads_stdin_writes_stdout(monkeypatch, capsys):
    input_log = "BLOCKER: Something broke\nACTION: Fix it\n"
    monkeypatch.setattr("sys.stdin", io.StringIO(input_log))
    # Ensure stdout is captured by capsys
    assert run([]) == 0
    captured = capsys.readouterr()
    assert "# Agent Log Triage Runbook" in captured.out
    assert "## Blockers" in captured.out
    assert "- Something broke (Urgency: 3)" in captured.out
    assert "## Actions" in captured.out
    assert "- Fix it (Urgency: 2)" in captured.out
    assert "## Owners" in captured.out
    assert "*None*" in captured.out
    assert "## Follow‑up Prompts" in captured.out
    assert "*None*" in captured.out
