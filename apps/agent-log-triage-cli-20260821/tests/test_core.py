import os
import tempfile
from agent_log_triage_cli.core import (
    read_log,
    _extract_items,
    _score_item,
    enrich_with_scores,
    format_markdown,
    write_markdown,
    run,
)


def test_read_log_returns_lines():
    content = "first line\nsecond line\nthird line\n"
    with tempfile.NamedTemporaryFile("w+", delete=False, encoding="utf-8") as f:
        f.write(content)
        fname = f.name
    try:
        lines = read_log(fname)
        assert lines == ["first line\n", "second line\n", "third line\n"]
    finally:
        os.unlink(fname)


def test_extract_items_and_scoring():
    lines = [
        "Blocker: DB connection failed",
        "Action: restart service",
        "Owner: alice",
        "Prompt: what is the timeout?",
        "blocker: urgent: need fix asap",
        "action: low priority task",
    ]
    items = _extract_items(lines)
    assert items["blockers"] == [{"text": "DB connection failed"}, {"text": "urgent: need fix asap"}]
    assert items["actions"] == [{"text": "restart service"}, {"text": "low priority task"}]
    assert items["owners"] == [{"text": "alice"}]
    assert items["prompts"] == [{"text": "what is the timeout?"}]

    enriched = enrich_with_scores(items)
    # blocker base 3 + urgent keyword boost (+1) for first blocker? first blocker text has no urgent keyword
    # second blocker has "urgent" and "asap" -> +1
    assert enriched["blockers"][0]["urgency"] == 3
    assert enriched["blockers"][1]["urgency"] == 4  # 3 + 1
    # action base 2, no urgent keywords
    assert enriched["actions"][0]["urgency"] == 2
    assert enriched["actions"][1]["urgency"] == 2
    # owner base 0
    assert enriched["owners"][0]["urgency"] == 0
    # prompt base 1
    assert enriched["prompts"][0]["urgency"] == 1


def test_format_markdown_output():
    items = {
        "blockers": [{"text": "DB down", "urgency": 4}],
        "actions": [{"text": "restart", "urgency": 2}],
        "owners": [{"text": "bob", "urgency": 0}],
        "prompts": [{"text": "next steps?", "urgency": 1}],
    }
    md = format_markdown(items)
    assert "# Agent Runbook\n" in md
    assert "## Blockers" in md
    assert "- DB down (urgency: 4)" in md
    assert "## Actions" in md
    assert "- restart (urgency: 2)" in md
    assert "## Owners" in md
    assert "- bob (urgency: 0)" in md
    assert "## Follow‑up Prompts" in md
    assert "- next steps? (urgency: 1)" in md


def test_run_integration_stdout(capsys):
    content = "Blocker: something broke\nAction: fix it\n"
    with tempfile.NamedTemporaryFile("w+", delete=False, encoding="utf-8") as f:
        f.write(content)
        fname = f.name
    try:
        argv = [fname]
        exit_code = run(argv)
        assert exit_code == 0
        captured = capsys.readouterr()
        output = captured.out
        assert "# Agent Runbook" in output
        assert "## Blockers" in output
        assert "- something broke (urgency: 3)" in output
        assert "## Actions" in output
        assert "- fix it (urgency: 2)" in output
    finally:
        os.unlink(fname)
