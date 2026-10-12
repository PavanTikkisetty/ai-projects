import pytest
from agent_log_triage_cli.core import (
    parse_log,
    score_item,
    format_markdown,
    write_runbook,
)

def test_parse_log_extracts_items():
    log_text = """Blocker: Database connection failed [Owner: alice]
Action: Restart service
Prompt: What is the next step? [Owner: bob]
"""
    items = parse_log(log_text)
    assert len(items) == 3
    assert items
