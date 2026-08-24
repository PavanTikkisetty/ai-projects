import pytest
from agent_log_triage_cli.core import parse_log, score_item, format_markdown, run

def test_parse_log_extracts_types_and_owners():
    sample = """
    Owner: alice Blocker: need API key
    todo: write tests owner=bob
    Prompt: what's next?
    random line
    """
    items = parse_log(sample)
    assert len(items) == 3
    assert items[0]['type'] == 'blocker'
    assert items[0]['owner'] == 'alice'
    assert items[1]['type'] == 'action'
    assert items[1]['owner'] == 'bob'
    assert items[2]['type'] == 'prompt'
    assert items[2]['owner'] is None

def test_score_item_returns_correct_urgency():
    assert score_item({'type': 'blocker'}) == 3
    assert score_item({'type': 'action'}) == 2
    assert score_item({'type': 'prompt'}) == 1
    assert score_item({'type': 'unknown'}) == 0

def test_format_markdown_groups_and_orders():
    items = [
        {'raw': 'do X', 'type': 'action', 'owner': None},
        {'raw': 'blocked', 'type': 'blocker', 'owner': 'sam'},
        {'raw': 'next?', 'type': 'prompt', 'owner': None},
    ]
    md = format_markdown(items)
    assert md.startswith('# Agent Log Triage Runbook')
    assert '## Blockers' in md
    assert '## Actions' in md
    assert '## Follow-up Prompts' in md
    # check that each section contains its item
    assert '- 3/3: blocked (Owner: sam)' in md
    assert '- 2/3: do X' in md
    assert '- 1/3: next?' in md

def test_run_writes_output_to_file(tmp_path, capsys):
    log_file = tmp_path / "log.txt"
    log_file.write_text("Owner: joe Blocker: missing data\n", encoding="utf-8")
    out_file = tmp_path / "out.md"
    # invoke run with args list
    exit_code = run([str(log_file), "-o", str(out_file)])
    assert exit_code == 0
    assert out_file.exists()
    content = out_file.read_text(encoding="utf-8")
    assert "## Blockers" in content
    assert "- 3/3: Owner: joe Blocker: missing data (Owner: joe)" in content
    # ensure nothing printed to stdout
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""
