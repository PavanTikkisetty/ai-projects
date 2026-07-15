from agent_log_triage_cli.core import _score_urgency, _extract_owner, parse_log, format_runbook

def test_score_urgency():
    assert _score_urgency("Critical issue") == 3
    assert _score_urgency("urgent: fix") == 3
    assert _score_urgency("ASAP") == 3
    assert _score_urgency("important meeting") == 2
    assert _score_urgency("high priority") == 2
    assert _score_urgency("low risk") == 1
    assert _score_urgency("minor issue") == 1
    assert _score_urgency("normal") == 2  # default medium

def test_extract_owner():
    text, owner = _extract_owner("Something owner: Alice")
    assert text == "Something"
    assert owner == "Alice"
    text, owner = _extract_owner("owner:Bob")
    assert text == ""
    assert owner == "Bob"
    text, owner = _extract_owner("No owner")
    assert text == "No owner"
    assert owner is None

def test_parse_log():
    lines = [
        "[BLOCKER] Something owner: alice",
        "[ACTION] Do something",
        "[PROMPT] What next?",
        "",
        "   ",
        "[BLOCKER] Another"
    ]
    items = parse_log(lines)
    assert len(items) == 4
    assert items[0]["type"] == "blocker"
    assert items[0]["text"] == "Something"
    assert items[0]["owner"] == "alice"
    assert items[0]["urgency"] == _score_urgency("Something")
    assert items[1]["type"] == "action"
    assert items[1]["text"] == "Do something"
    assert items[1]["owner"] is None
    assert items[2]["type"] == "prompt"
    assert items[2]["text"] == "What next?"
    assert items[2]["owner"] is None
    assert items[3]["type"] == "blocker"
    assert items[3]["text"] == "Another"
    assert items[3]["owner"] is None
