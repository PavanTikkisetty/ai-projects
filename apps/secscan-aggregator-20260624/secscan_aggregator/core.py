import argparse
import csv
import json
import xml.etree.ElementTree as ET
from collections import defaultdict
from dataclasses import dataclass, asdict
from typing import Iterable, List, Optional

@dataclass(frozen=True)
class Finding:
    ip: str
    port: int
    service: str
    severity: str
    description: str
    source: str

def _norm_sev(s: str) -> str:
    s = s.strip().lower()
    if s in {"critical", "high", "medium", "low", "info"}:
        return s.capitalize()
    return "Info"

def parse_nmap(path: str) -> List[Finding]:
    tree = ET.parse(path)
    root = tree.getroot()
    out = []
    for host in root.findall("host"):
        addr = host.find("address")
        ip = addr.get("addr") if addr is not None else ""
        for port in host.findall("ports/port"):
            p = int(port.get("port", "0"))
            service_el = port.find("service")
            service = service_el.get("name", "") if service_el is not None else ""
            out.append(Finding(ip, p, service, "Info", "", "nmap"))
    return out

def parse_nikto(path: str) -> List[Finding]:
    out = []
    with open(path, newline="") as f:
        r = csv.DictReader(f)
        for row in r:
            ip = row.get("IP", "")
            port = int(row.get("Port", "0"))
            service = row.get("Item", "")
            sev = _norm_sev(row.get("Severity", "Info"))
            desc = row.get("Description", "")
            out.append(Finding(ip, port, service, sev, desc, "nikto"))
    return out

def parse_openvas(path: str) -> List[Finding]:
    with open(path) as f:
        data = json.load(f)
    out = []
    for item in data.get("results", []):
        host = item.get("host", "")
        port = int(item.get("port", "0"))
        service = item.get("name", "")
        sev = _norm_sev(item.get("severity", "Info"))
        desc = item.get("description", "")
        out.append(Finding(host, port, service, sev, desc, "openvas"))
    return out

def deduplicate(findings: Iterable[Finding]) -> List[Finding]:
    seen = set()
    uniq = []
    for f in findings:
        key = (f.ip, f.port, f.service.lower())
        if key not in seen:
            seen.add(key)
            uniq.append(f)
    return uniq

def filter_severity(findings: List[Finding], sev: Optional[str]) -> List[Finding]:
    if not sev:
        return findings
    target = sev.capitalize()
    return [f for f in findings if f.severity == target]

def filter_port(findings: List[Finding], lo: Optional[int], hi: Optional[int]) -> List[Finding]:
    if lo is None and hi is None:
        return findings
    return [f for f in findings if (lo is None or f.port >= lo) and (hi is None or f.port <= hi)]

def markdown_summary(findings: List[Finding]) -> str:
    counts = defaultdict(int)
    for f in findings:
        counts[f.severity] += 1
    lines = ["# Security Scan Summary", ""]
    lines.append("| Severity | Count |")
    lines.append("|----------|-------|")
    for sev in ["Critical", "High", "Medium", "Low", "Info"]:
        if counts[sev]:
            lines.append(f"| {sev} | {counts[sev]} |")
    lines.append("")
    lines.append("## Findings")
    lines.append("| IP | Port | Service | Severity | Description | Source |")
    lines.append("|----|------|---------|----------|-------------|--------|")
    for f in findings:
        lines.append(f"| {f.ip} | {f.port} | {f.service} | {f.severity} | {f.description} | {f.source} |")
    return "\n".join(lines)

def to_json(findings: List[Finding]) -> str:
    return json.dumps([asdict(f) for f in findings], indent=2)

def run(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(description="Combine and summarize security scan outputs")
    p.add_argument("--nmap", action="append", help="Nmap XML file")
    p.add_argument("--nikto", action="append", help="Nikto CSV file")
    p.add_argument("--openvas", action="append", help="OpenVAS JSON file")
    p.add_argument("--severity", choices=["critical", "high", "medium", "low", "info"], help="Filter by severity")
    p.add_argument("--min-port", type=int, help="Minimum port (inclusive)")
    p.add_argument("--max-port", type=int, help="Maximum port (inclusive)")
    p.add_argument("--json-out", help="Write normalized results to JSON file")
    args = p.parse_args(argv)

    findings: List[Finding] = []
    if args.nmap:
        for f in args.nmap:
            findings.extend(parse_nmap(f))
    if args.nikto:
        for f in args.nikto:
            findings.extend(parse_nikto(f))
    if args.openvas:
        for f in args.openvas:
            findings.extend(parse_openvas(f))

    findings = deduplicate(findings)
    findings = filter_severity(findings, args.severity)
    findings = filter_port(findings, args.min_port, args.max_port)

    print(markdown_summary(findings))
    if args.json_out:
        with open(args.json_out, "w") as out:
            out.write(to_json(findings))
    return 0
