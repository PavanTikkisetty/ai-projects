import pytest
from agent_log_triage_cli.core import (
    parse_log_file,
    extract_items,
    format_markdown,
    run,
)


def test_parse_log_file_reads_content(tmp_path):
    log_file = tmp_path / "sample.log"
    content = "BLOCKER: Something broke | Owner: alice\nACTION: Fix it | Owner: bob\n"
    log_file.write_text(content, encoding="utf-8")
    assert parse_log_file(str(log_file)) == content


def test_extract_items_parses_correctly():
    text = (
        "BLOCKER: Database down | Owner: alice\n"
        "ACTION: Restart service | Owner: bob\n"
        "PROMPT: What next? | Owner: carol\n"
        "OWNER: Handover | Owner: dave\n"
        "IGNORED LINE\n"
        ""
    )
    items = extract_items(text)
    assert len(items) == 4
    assert items[0] == {
        "type": "blocker",
        "description": "Database down",
        "owner": "alice",
        "urgency": 5,
    }
    assert items[1] == {
        "type": "action",
        "description": "Restart service",
        "owner": "bob",
        "urgency": 3,
    }
    assert items[2] == {
        "type": "prompt",
        "description": "What next?",
        "owner": "carol",
        "urgency": 1,
    }
    assert items[3] == {
        "type": "owner",
        "description": "Handover",
        "owner": "dave",
        "urgency": 0,
    }


def test_format_markdown_groups_and_formats():
    items = [
        {"type": "blocker", "description": "DB down", "owner": "alice", "urgency": 5},
        {"type": "action", "description": "Restart", "owner": "bob", "urgency": 3},
        {"type": "prompt", "description": "Next steps", "owner": "carol", "urgency": 1},
        {"type": "owner", "description": "Handover", "owner": "dave", "urgency": 0},
    ]
    md = format_markdown(items)
    # Check headers
    assert "# Agent Runbook\n" in md
    assert "## Blockers\n" in md
    assert "## Actions\n" in md
    assert "## Prompts\n" in md
    assert "## Owners\n" in md
    # Check table rows
    assert "| DB down | alice | 5 |" in md
    assert "| Restart | bob | 3 |" in md
    assert "| Next steps | carol | 1 |" in md
    assert "| Handover | dave | 0 |" in md


def test_run_writes_to_stdout(monkeypatch, capsys, tmp_path):
    log_file = tmp_path / "log.txt"
    log_file.write_text("BLOCKER: Test | Owner: me\n", encoding="utf-8")
    monkeypatch.setattr("sys.argv", ["prog", str(log_file)])
    assert run() == 0
    captured = capsys.readouterr()
    assert "# Agent Runbook" in captured.out
    assert "## Blockers" in captured.out
    assert "| Test | me | 5 |" in captured.out


def run_writes_to_file(monkeypatch, tmp_path):
    log_file = tmp_path / "log.txt"
    log_file.write_text("ACTION: Do something | Owner: you\n", encoding="utf-8")
    out_file = tmp_path / "out.md"
    monkeypatch.setattr("sys.argv", ["prog", str(log_file), "-o", str(out_file)])
    assert run() == 0
    assert out_file.read_text(encoding="utf-8").startswith("# Agent Runbook")
