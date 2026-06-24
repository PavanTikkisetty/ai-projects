import csv
import json
import tempfile
from pathlib import Path

import pytest

from secscan_aggregator.core import (
    Finding,
    _norm_sev,
    deduplicate,
    filter_port,
    filter_severity,
    markdown_summary,
    parse_nikto,
    parse_nmap,
    parse_openvas,
    to_json,
)


def test_parse_nmap(tmp_path: Path):
    xml_content = """<?xml version="1.0"?>
<nmaprun>
<host>
<address addr="10.0.0.1"/>
<ports>
<port port="22">
<service name="ssh"/>
</port>
</ports>
</host>
</nmaprun>
"""
    p = tmp_path / "scan.xml"
    p.write_text(xml_content)
    findings = parse_nmap(str(p))
    assert len(findings) == 1
    f = findings[0]
    assert f.ip == "10.0.0.1"
    assert f.port == 22
    assert f.service == "ssh"
    assert f.severity == "Info"
    assert f.source == "nmap"


def test_parse_nikto(tmp_path: Path):
    csv_content = """IP,Port,Item,Severity,Description
10.0.0.1,80,Server leaks inodes via ETags,low,The web server leaks inodes for files via ETag headers.
10.0.0.2,443,SSL Certificate Expired,high,The SSL certificate is expired.
"""
    p = tmp_path / "nikto.csv"
    p.write_text(csv_content)
    findings = parse_nikto(str(p))
    assert len(findings) == 2
    f1, f2 = findings
    assert f1.ip == "10.0.0.1"
    assert f1.port == 80
    assert f1.service == "Server leaks inodes via ETags"
    assert f1.severity == "Low"
    assert f1.source == "nikto"
    assert f2.ip == "10.0.0.2"
    assert f2.port == 443
    assert f2.service == "SSL Certificate Expired"
    assert f2.severity == "High"


def test_deduplicate_and_filters(tmp_path: Path):
    # Create two findings that are duplicates (same ip, port, service) but different description
    f1 = Finding("10.0.0.1", 80, "http", "Medium", "desc1", "test")
    f2 = Finding("10.0.0.1", 80, "http", "Medium", "desc2", "test")
    f3 = Finding("10.0.0.1", 443, "https", "High", "desc3", "test")
    findings = [f1, f2, f3]

    uniq = deduplicate(findings)
    assert len(uniq) == 2  # duplicate removed
    # Ensure the first occurrence kept
    assert uniq[0].description == "desc1"
    assert uniq[1].ip == "10.0.0.1"
    assert uniq[1].port == 443

    # Filter severity to High only
    high_only = filter_severity(uniq, "high")
    assert len(high_only) == 1
    assert high_only[0].severity == "High"

    # Filter port range 1-100 (should keep only port 80)
    port_filtered = filter_port(uniq, lo=1, hi=100)
    assert len(port_filtered) == 1
    assert port_filtered[0].port == 80

    # Test markdown summary output contains expected table
    md = markdown_summary(port_filtered)
    assert "# Security Scan Summary" in md
    assert "| Medium | 1 |" in md
    assert "| 10.0.0.1 | 80 | http | Medium | desc1 | test |" in md

    # Test to_json produces valid JSON with expected fields
    json_str = to_json(port_filtered)
    data = json.loads(json_str)
    assert isinstance(data, list)
    assert len(data) == 1
    obj = data[0]
    assert obj["ip"] == "10.0.0.1"
    assert obj["port"] == 80
    assert obj["service"] == "http"
    assert obj["severity"] == "Medium"
    assert obj["description"] == "desc1"
    assert obj["source"] == "test"
