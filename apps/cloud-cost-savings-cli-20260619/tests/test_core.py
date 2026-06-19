import pytest
from cloud_cost_savings_cli import core


def test_load_data_csv(tmp_path):
    csv_content = "service,owner,cost,risk\nCompute,alice,100.0,0.2\nStorage,bob,50.0,0.5\n"
    p = tmp_path / "data.csv"
    p.write_text(csv_content, encoding="utf-8")
    data = core.load_data(str(p))
    assert len(data) == 2
    assert data[0]["service"] == "Compute"
    assert float(data[0]["cost"]) == 100.0
    assert data[1]["owner"] == "bob"


def test_load_data_json(tmp_path):
    json_content = '[{"service":"DB","owner":"carol","cost":"200","risk":"0.1"}]'
    p = tmp_path / "data.json"
    p.write_text(json_content, encoding="utf-8")
    data = core.load_data(str(p))
    assert len(data) == 1
    assert data[0]["service"] == "DB"
    assert float(data[0]["cost"]) == 200.0


def test_parse_record_valid():
    raw = {"service": "  Network  ", "owner": " dave ", "cost": "150.5", "risk": "0.05"}
    norm = core.parse_record(raw)
    assert norm == {
        "service": "Network",
        "owner": "dave",
        "cost": 150.5,
        "risk": 0.05,
    }


def test_parse_record_invalid():
    for raw in (
        {"service": "Net", "owner": "x", "cost": "-10", "risk": "0.5"},
        {"service": "Net", "owner": "x", "cost": "10", "risk": "1.5"},
        {"service": "Net", "owner": "x", "cost": "abc", "risk": "0.5"},
        {"service": "Net", "cost": "10", "risk": "0.5"},  # missing owner
    ):
        with pytest.raises(ValueError):
            core.parse_record(raw)


def test_group_records():
    records = [
        {"service": "S1", "owner": "A", "cost": 100.0, "risk": 0.1},
        {"service": "S1", "owner": "A", "cost": 50.0, "risk": 0.1},
        {"service": "S2", "owner": "B", "cost": 200.0, "risk": 0.4},
    ]
    groups = core.group_records(records)
    # Expect two groups
    assert len(groups) == 2
    key1 = ("S1", "A", 0.1)
    key2 = ("S2", "B", 0.4)
    g1 = groups[key1]
    g2 = groups[key2]
    assert g1["total_cost"] == 150.0
    assert g1["total_savings"] == 150.0 * 0.1
    assert g2["total_cost"] == 200.0
    assert g2["total_savings"] == 200.0 * 0.4


def test_rank_groups():
    groups = {
        ("S1", "A", 0.1): {"service": "S1", "owner": "A", "risk": 0.1, "total_cost": 100.0, "total_savings": 10.0},
        ("S2", "B", 0.5): {"service": "S2", "owner": "B", "risk": 0.5, "total_cost": 200.0, "total_savings": 100.0},
        ("S3", "C", 0.2): {"service": "S3", "owner": "C", "risk": 0.2, "total_cost": 50.0, "total_savings": 10.0},
    }
    ranked = core.rank_groups(groups)
    assert len(ranked) == 3
    assert ranked[0]["service"] == "S2"
    assert ranked[1]["service"] in ("S1", "S3")
    assert ranked[2]["service"] in ("S1", "S3")
    # Ensure descending savings
    assert ranked[0]["total_savings"] >= ranked[1]["total_savings"] >= ranked[2]["total_savings"]


def test_format_markdown():
    groups = [
        {"service": "S1", "owner": "A", "risk": 0.1, "total_savings": 1234.5},
        {"service": "S2", "owner": "B", "risk": 0.9, "total_savings": 9876.54},
    ]
    md = core.format_markdown(groups)
    assert md.startswith("# Cloud Cost Savings Checklist")
    lines = md.splitlines()
    assert lines[2] == "1. [ ] Service: S1, Owner: A, Risk: 0.10, Estimated Savings: $1,234.50"
    assert lines[3] == "2. [ ] Service: S2, Owner: B, Risk: 0.90, Estimated Savings: $9,876.54"


def test_run_stdout(tmp_path, capsys):
    csv_content = "service,owner,cost,risk\nCompute,alice,100.0,0.2\n"
    p = tmp_path / "in.csv"
    p.write_text(csv_content, encoding="utf-8")
    ret = core.run([str(p)])
    assert ret == 0
    out = capsys.readouterr().out
    assert "# Cloud Cost Savings Checklist" in out
    assert "Compute" in out
    assert "$20.00" in out  # 100 * 0.2


def test_run_output_file(tmp_path):
    csv_content = "service,owner,cost,risk\nStorage,bob,50.0,0.5\n"
    inp = tmp_path / "in.csv"
    inp.write_text(csv_content, encoding="utf-8")
    out_file = tmp_path / "out.md"
    ret = core.run([str(inp), "-o", str(out_file)])
    assert ret == 0
    assert out_file.exists()
    md = out_file.read_text(encoding="utf-8")
    assert "# Cloud Cost Savings Checklist" in md
    assert "Storage" in md
    assert "$25.00" in md  # 50 * 0.5
