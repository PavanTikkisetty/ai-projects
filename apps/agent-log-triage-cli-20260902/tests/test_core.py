import pytest
from agent_log_triage_cli.core import (
    parse_line,
    extract_owner,
    urgency_score,
    format_markdown,
    run,
)

def test_parse_line_blocker():
    line = "Blocker: need to fix database"
    item = parse_line(line)
    assert item is not None
    assert item["type"] == "blocker"
    assert "Blocker:" in item["description"]
    assert item["urgency"] >= 3

def test_parse_line_action():
    line = "Action: update README"
    item = parse_line(line)
    assert item is not None
    assert item["type"] == "action"
    assert item["urgency"] >= 2

def test_parse_line_prompt():
    line = "Next prompt: ask user for confirmation"
    item = parse_line(line)
    assert item is not None
    assert item["type"] == "prompt"
    assert item["urgency"] >= 1

def test_extract_owner():
    assert extract_owner("Owner: alice") == "alice"
    assert extract_owner("@bob") == "bob"
    assert extract_owner("no owner") == ""

def test_urgency_score():
    base = 2
    assert urgency_score("This is an error", base) == base + 1
    assert urgency_score("This is low priority", base) == base - 1
    assert urgency_score("normal", base) == base
    assert urgency_score("low low low", 1) == 1

def test_format_markdown():
    items = [
        {"type": "blocker", "description": "Blocked on API", "owner": "alice", "urgency": 4},
        {"type": "action", "description": "Write tests", "owner": "", "urgency": 2},
        {"type": "prompt", "description": "Ask for feedback", "owner": "bob", "urgency": 1},
    ]
    md = format_markdown(items)
    assert "## Blockers" in md
    assert "## Actions" in md
    assert "## Next Prompts" in md
    assert "- Blocked on API (owner: alice) – urgency 4" in md
    assert "- Write tests – urgency 2" in md
    assert "- Ask for feedback (owner: bob) – urgency 1" in md

def test_run_writes_to_stdout(capsys, tmp_path):
    logfile = tmp_path / "log.txt"
    logfile.write_text("Blocker: something\nAction: do something\n")
    ret = run([str(logfile)])
    assert ret == 0
    captured = capsys.readouterr()
    assert "# Agent Log Triage Runbook" in captured.out
    assert "## Blockers" in captured.out
    assert "## Actions" in captured.out

def test_run_writes_to_file(tmp_path):
    logfile = tmp_path / "log.txt"
    logfile.write_text("Blocker: test\n")
    outfile = tmp_path / "out.md"
    ret = run([str(logfile), "-o", str(outfile)])
    assert ret == 0
    assert outfile.read_text().startswith("# Agent Log Triage Runbook")
