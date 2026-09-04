import tempfile
from agent_log_triage_cli.core import extract_items, format_markdown, run

def test_extract_items_blocker_and_owner():
    lines = ["Owner: Alice blocked the service", "Todo: update docs"]
    items = extract_items(lines)
    assert len(items) == 2
    assert items[0]["type"] == "blocker"
    assert items[0]["owner"] == "Alice"
    assert items[0]["score"] == 3
    assert items[1]["type"] == "action"
    assert items[1]["owner"] is None
    assert items[1]["score"] == 2

def test_extract_items_prompt_and_at_mention():
    lines = ["@bob please follow up on this", "Next: review code"]
    items = extract_items(lines)
    assert len(items) == 2
    assert items[0]["type"] == "prompt"
    assert items[0]["owner"] == "bob"
    assert items[0]["score"] == 1
    assert items[1]["type"] == "prompt"
    assert items[1]["owner"] is None
    assert items[1]["score"] == 1

def test_format_markdown_output():
    items = [
        {"line": 1, "type": "blocker", "text": "Something blocked", "owner": "alice", "score": 3},
        {"line": 2, "type": "action", "text": "Do something", "owner": None, "score": 2},
        {"line": 3, "type": "prompt", "text": "What next?", "owner": "bob", "score": 1},
    ]
    md = format_markdown(items)
    assert "# Runbook" in md
    assert "## Blockers" in md
    assert "- Line 1: Something blocked (owner: alice) - urgency 3" in md
    assert "## Actions" in md
    assert "- Line 2: Do something - urgency 2" in md
    assert "## Prompts" in md
    assert "- Line 3: What next? (owner: bob) - urgency 1" in md

def test_run_writes_to_stdout(capsys):
    with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
        f.write("blocked issue\n")
        f.write("todo: fix\n")
        fname = f.name
    exit_code = run([fname])
    assert exit_code == 0
    captured = capsys.readouterr()
    assert "# Runbook" in captured.out
    assert "## Blockers" in captured.out
    assert "## Actions" in captured.out
