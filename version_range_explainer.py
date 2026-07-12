#!/usr/bin/env python3
"""Offline JSON audit CLI."""
import argparse
import json
from pathlib import Path

TOOL = "version-range-explainer"
SUMMARY = "Explain version range conflicts and unconstrained dependencies."
REQUIRED = ("name",)

def records_from(payload):
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        return payload.get("items", payload.get("records", [payload]))
    raise ValueError("input must be a JSON object or array")

def analyze(payload):
    records = records_from(payload)
    if not isinstance(records, list):
        raise ValueError("items or records must be a list")
    findings, seen = [], set()
    for index, record in enumerate(records):
        if not isinstance(record, dict):
            findings.append({"severity": "error", "record": index, "rule": "record-object", "message": "record must be an object"})
            continue
        for field in REQUIRED:
            if not isinstance(record.get(field), str) or not record[field].strip():
                findings.append({"severity": "error", "record": index, "rule": "required-name", "message": "name is required"})
        name = record.get("name")
        if isinstance(name, str) and name in seen:
            findings.append({"severity": "warning", "record": index, "rule": "duplicate-name", "message": "duplicate name: " + name})
        if isinstance(name, str):
            seen.add(name)
        for key, value in record.items():
            if value in (None, "", "TODO", "TBD"):
                findings.append({"severity": "warning", "record": index, "rule": "incomplete-metadata", "message": f"{key} is incomplete"})
            if key.lower() in {"token", "password", "secret"}:
                findings.append({"severity": "error", "record": index, "rule": "sensitive-value", "message": f"{key} must not be present in audit input"})
    return {"tool": TOOL, "summary": SUMMARY, "records": len(records), "findings": findings, "ok": not any(item["severity"] == "error" for item in findings)}

def main(argv=None):
    parser = argparse.ArgumentParser(description=SUMMARY)
    parser.add_argument("input", type=Path, help="JSON object, or an array of records")
    parser.add_argument("--output", type=Path, help="write report JSON to this path")
    args = parser.parse_args(argv)
    report = analyze(json.loads(args.input.read_text(encoding="utf-8")))
    rendered = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0 if report["ok"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
