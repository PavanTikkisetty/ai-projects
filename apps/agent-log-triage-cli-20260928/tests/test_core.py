import tempfile
import os
from agent_log_triage_cli.core import score_item, parse_log, format_runbook, write_runbook


def test_score_item():
    assert score_item("Critical failure") == 3
    assert score_item("Warning: something") == 2
    assert score_item("Info") == 1


def test_parse_log():
    sample = """Owner: alice
Blocked: cannot connect
Action: retry later
Prompt: what next?
"""
    data = parse_log(sample)
    assert data["owners"] == ["alice"]
    assert any(b["text"] == "Blocked: cannot connect" for b in data["blockers"])
    assert any(a["text"] == "Action: retry later" for a in data["actions"])
    assert any(p["text"] == "Prompt: what next?" for p in data["prompts"])


def test_format_runbook():
    data = {
        "blockers": [{"text": "Disk full", "urgency": 3}],
        "actions": [{"text": "Clean up", "urgency": 2}],
        "owners": ["bob"],
        "prompts": [{"text": "Any ideas?", "urgency": 1}],
    }
    md = format_runbook(data)
    assert "# Agent Runbook\n" in md
    assert "- [3] Disk full" in md
    assert "- [2] Clean up" in md
    assert "- bob" in md
    assert "- [1] Any ideas?" in md


def test_write_runbook_stdout_and_file(capsys):
    md = "test"
    # stdout
    write_runbook(md, "-")
    captured = capsys.readouterr()
    assert captured.out == "test"
    # file
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "out.md")
        write_runbook(md, path)
        with open(path, "r", encoding="utf-8") as f:
            assert f.read() == "test"
