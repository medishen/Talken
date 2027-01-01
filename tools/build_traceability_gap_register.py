#!/usr/bin/env python3
"""Build the planning-only unmapped requirement register from canonical SPEC text."""
from __future__ import annotations
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import validate_spec as validator  # noqa: E402
SPEC = ROOT / "SPEC"
GAP_PATH = ROOT / "tests" / "traceability-gap-register.csv"
TRACE_PATH = ROOT / "tests" / "traceability.csv"
NEW_ROW_NOTE = ("Heuristic proposal only. Candidate routing inherited from the nearest existing "
                "same-namespace gap row; domain owner and QA must review testability, acceptance "
                "criteria, risk, evidence and exact target before a real test case is registered.")

def source_inventory() -> dict[str, dict[str, str]]:
    found = {}
    for document in sorted(SPEC.glob("[0-9][0-9]-*.md")):
        section = ""
        relative = document.relative_to(ROOT).as_posix()
        for line in document.read_text(encoding="utf-8").splitlines():
            heading = re.match(r"^\s*#{1,6}\s+(.+?)\s*$", line)
            if heading:
                section = heading.group(1)
            identifier = validator.parse_requirement_definition(line)
            if identifier is None or identifier.rsplit("-", 1)[0] in validator.LOCAL_LABEL_PREFIXES:
                continue
            if identifier in found:
                raise ValueError(f"duplicate canonical requirement definition: {identifier}")
            found[identifier] = {"source_spec":relative,"source_section":section,"requirement_definition":line.strip()}
    return found

def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))

def nearest_template(identifier: str, rows: list[dict[str, str]]) -> dict[str, str]:
    prefix, number = identifier.rsplit("-", 1)
    candidates = [row for row in rows if row["requirement_id"].rsplit("-",1)[0] == prefix]
    if not candidates:
        raise ValueError(f"new requirement {identifier} has no same-namespace heuristic template")
    return min(candidates,key=lambda row:(abs(int(row["requirement_id"].rsplit("-",1)[1])-int(number)),row["requirement_id"]))

def build() -> list[dict[str, str]]:
    inventory = source_inventory()
    previous = read_csv(GAP_PATH)
    mapped = {row["requirement_id"] for row in read_csv(TRACE_PATH)}
    unknown = mapped - set(inventory)
    if unknown:
        raise ValueError(f"traceability registry contains unknown canonical IDs: {sorted(unknown)}")
    previous_by_id = {row["requirement_id"]:row for row in previous}
    output = []
    for identifier, source in inventory.items():
        if identifier in mapped:
            continue
        row = dict(previous_by_id[identifier]) if identifier in previous_by_id else dict(nearest_template(identifier,previous))
        if identifier not in previous_by_id:
            row["review_notes"] = NEW_ROW_NOTE
        row.update(source)
        row["requirement_id"] = identifier
        output.append(row)
    if not output or len({row["requirement_id"] for row in output}) != len(output):
        raise ValueError("generated gap register is empty or contains duplicate IDs")
    output.sort(key=lambda row:(row["source_spec"],row["requirement_id"]))
    return output

def main() -> None:
    rows = build()
    with GAP_PATH.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} unmapped planning rows; no test or evidence status was created.")

if __name__ == "__main__":
    main()
