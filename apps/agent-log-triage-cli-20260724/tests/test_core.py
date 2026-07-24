import pytest
from agent_log_triage_cli.core import parse_log, format_markdown, validate_path, run

def test_parse_log_extracts_items():
    content = """
    [BLOCKER] Need API key
    [ACTION] Deploy service owner: alice
    [PROMPT] What is the next step?
    """
    data = parse_log(content)
    assert data["blockers"] == [{"text": "Need API key", "owner": None, "score": 3}]
    assert data["actions"] == [{"text": "Deploy service", "owner": "alice", "score": 2}]
    assert data["prompts"] == [{"text": "What is the next step?", "owner": None, "score": 1}]

def test_format_markdown_output():
    data = {
        "blockers": [{"text": "DB down", "owner": None, "score": 3}],
        "actions": [{"text": "Restart DB", "owner": "bob", "score": 2}],
        "prompts": [{"text": "Check logs", "owner": None, "score": 1}]
    }
    md = format_markdown(data)
    lines = md.splitlines()
    assert lines[0] == "# Agent Run Triage Runbook"
    assert "## Blockers" in lines
    assert "- [3] DB down" in lines
    assert "## Actions" in lines
    assert "- [2] Restart DB (owner: bob)" in lines
    assert "## Next Prompts" in lines
    assert "- [1] Check logs" in lines

def test_validate_path_raises_on_missing(tmp_path):
    missing = tmp_path / "no_such_file.log"
    with pytest.raises(FileNotFoundError):
        validate_path(str(missing))

def test_run_writes_output(tmp_path, capsys):
    log_file = tmp_path / "sample.log"
    log_file.write_text("[ACTION] Test task\n", encoding="utf-8")
    out_file = tmp_path / "out.md"
    # Call run with argv list
    exit_code = run([str(log_file), "-o", str(out_file)])
    assert exit_code == 0
    captured = capsys.readouterr()
    assert f"Runbook written to {out_file}" in captured.out
    assert out_file.exists()
    content = out_file.read_text(encoding="utf-8")
    assert "# Agent Run Triage Runbook" in content
    assert "- [2] Test task" in content
