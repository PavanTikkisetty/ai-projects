import pytest
from agent_log_triage_cli import core
from pathlib import Path


def test_read_log_success(tmp_path):
    p = tmp_path / "sample.log"
    p.write_text("line1\nline2\n", encoding="utf-8")
    assert core.read_log(p) == ["line1", "line2"]


def test_read_log_failure(tmp_path, capsys):
    p = tmp_path / "missing.log"
    result = core.read_log(p)
    assert result == []
    captured = capsys.readouterr()
    assert f"Error reading {p}" in captured.err


def test_extract_owner():
    assert core._extract_owner("owner: alice") == "alice"
    assert core._extract_owner("Owner = bob") == "bob"
    assert core._extract_owner("OWNER:   charlie") == "charlie"
    assert core._extract_owner("no owner here") == ""


def test_score_item():
    assert core._score_item("blocker", "normal") == 3
    assert core._score_item("action", "ASAP needed") == 4  # base 2 + 2
    assert core._score_item("prompt", "high priority") == 2  # base 1 + 1
    assert core._score_item("unknown", "CRITICAL") == 2  # base 0 + 2
    assert core._score_item("blocker", "") == 3


def test_parse_log():
    lines = [
        "ERROR: something failed",
        "TODO: fix the issue owner: alice",
        "Is this ready?",
        "just a comment",
        "",
        "ACTION item owner = bob URGENT",
    ]
    items = core.parse_log(lines)
    assert len(items) == 4
    # blocker
    assert items[0]["type"] == "blocker"
    assert items[0]["owner"] == ""
    assert items[0]["urgency"] == 3
    # action with owner and urgent
    assert any(it["type"] == "action" and it["owner"] == "bob" and it["urgency"] == 4 for it in items)
    # prompt
    assert any(it["type"] == "prompt" and it["text"] == "Is this ready?" for it in items)
    # another action without extra urgency
    assert any(it["type"] == "action" and it["urgency"] == 2 for it in items)


def test_format_markdown():
    items = [
        {"type": "blocker", "text": "Failed", "owner": "alice", "urgency": 5},
        {"type": "action", "text": "Do something", "owner": "", "urgency": 2},
        {"type": "prompt", "text": "What next?", "owner": "bob", "urgency": 1},
    ]
    md = core.format_markdown(items)
    assert md.startswith("# Runbook\n")
    assert "## Blockers\n" in md
    assert "- [5] Failed (owner: alice)" in md
    assert "## Actions\n" in md
    assert "- [2] Do something" in md
    assert "## Prompts\n" in md
    assert "- [1] What next? (owner: bob)" in md
    assert md.endswith("\n")  # trailing newline from join


def test_run_success(tmp_path, capsys):
    log = tmp_path / "log.txt"
    log.write_text("ERROR: fail\nTODO: do it owner: alice\n", encoding="utf-8")
    ret = core.run([str(log)])
    assert ret == 0
    out = capsys.readouterr().out
    assert "# Runbook\n" in out
    assert "Blockers" in out
    assert "Actions" in out
    assert "(owner: alice)" in out


def test_run_write_output(tmp_path):
    log = tmp_path / "log.txt"
    log.write_text("ERROR: fail\n", encoding="utf-8")
    out_file = tmp_path / "out.md"
    ret = core.run([str(log), "-o", str(out_file)])
    assert ret == 0
    assert out_file.read_text(encoding="utf-8").startswith("# Runbook\n") 
