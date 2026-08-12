import sys
from io import StringIO
from agent_log_triage_cli.core import read_log, extract_items, score_item, format_markdown, run

def test_read_log(tmp_path):
    logfile = tmp_path / "test.log"
    logfile.write_text("Hello world", encoding="utf-8")
    assert read_log(str(logfile)) == "Hello world"

def test_extract_items():
    text = "OWNER: Alice\nBLOCKER: Server down\nACTION: Restart server"
    items = extract_items(text)
    assert items == [
        {"type": "blocker", "content": "Server down", "owner": "Alice"},
        {"type": "action", "content": "Restart server", "owner": None}
    ]

def test_score_item():
    assert score_item({"type": "blocker"}) == 3
    assert score_item({"type": "action"}) == 2
    assert score_item({"type": "prompt"}) == 1
    assert score_item({"type": "note"}) == 0
    assert score_item({"type": "unknown"}) == 0

def test_run(tmp_path, monkeypatch):
    logfile = tmp_path / "log.txt"
    logfile.write_text("OWNER: Sam\nBLOCKER: Crash\n", encoding="utf-8")
    old_stdout = sys.stdout
    sys.stdout = StringIO()
