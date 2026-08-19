import sys
from io import StringIO
import tempfile
from agent_log_triage_cli.core import _read_lines, _extract_items, _score_item, _format_markdown, run

def test_read_lines_stdin(monkeypatch):
    data = "line1\nline2\n"
    monkeypatch.setattr('sys.stdin', StringIO(data))
    assert _read_lines(None) == ["line1", "line2"]

def test_read_lines_file(tmp_path):
    p = tmp_path / "test.log"
    p.write_text("a\nb\nc\n", encoding="utf-8")
    assert _read_lines(str(p)) == ["a", "b", "c"]

def test_extract_items():
    lines = [
        "Blocker: something",
        "action: do something",
        "OWNER: alice",
        "Prompt: what next",
        "ignore this",
    ]
    items = _extract_items(lines)
    assert items == [
        {"type":"blocker","text":"something"},
        {"type":"action","text":"do something"},
        {"type":"owner","text":"alice"},
        {"type":"prompt","text":"what next"},
    ]

def test_score_item():
    assert _score_item({"type":"blocker","text":"critical issue"}) == 5
    assert _score_item({"type":"action","text":"high priority"}) == 3
    assert _score_item({"type":"owner","text":"low"}) == 0
    assert _score_item({"type":"prompt","text":"normal"}) == 0

def test_format_markdown():
    items = [
        {"type":"blocker","text":"critical"},
        {"type":"action","text":"high"},
        {"type":"owner","text":"low"},
        {"type":"prompt","text":""},
    ]
    md = _format_markdown(items)
    assert "# Agent Run Triage Runbook\n" in md
    assert "## Blockers\n" in md
    assert "- **critical** (urgency: 5)\n" in md
    assert "## Actions\n" in md
    assert "- **high** (urgency: 3)\n" in md
    assert "## Owners\n" in md
    assert "- **low** (urgency: 0)\n" in md
