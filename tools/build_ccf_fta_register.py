#!/usr/bin/env python3
"""Generate compact CSV views from the canonical CCF/FTA JSON register."""
from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "SPEC" / "common-cause-and-fault-tree-register.json"
CCF_CSV = ROOT / "tests" / "common-cause-failure-register.csv"
FTA_CSV = ROOT / "tests" / "fault-tree-node-register.csv"

CCF_FIELDS = [
    "ccf_id", "title", "interaction_domains", "linked_hazard_ids",
    "scope", "review_owner_role", "status",
]
FTA_FIELDS = [
    "tree_id", "top_event_id", "tree_title", "top_event_definition",
    "node_id", "node_type", "gate", "parent_node_id", "node_description",
    "linked_hazard_ids", "ccf_ids", "requirement_refs", "candidate_phase",
    "risk_state", "evidence_state",
]


def build_outputs() -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    ccf_rows: list[dict[str, str]] = []
    for item in data["common_cause_register"]:
        ccf_rows.append({
            "ccf_id": item["id"],
            "title": item["title"],
            "interaction_domains": ";".join(item["domains"]),
            "linked_hazard_ids": ";".join(item["linked_hazards"]),
            "scope": item["scope"],
            "review_owner_role": item["review"],
            "status": item["status"],
        })

    fta_rows: list[dict[str, str]] = []
    for tree in data["fault_trees"]:
        for node in tree["nodes"]:
            fta_rows.append({
                "tree_id": tree["tree_id"],
                "top_event_id": tree["top_event_id"],
                "tree_title": tree["title"],
                "top_event_definition": tree["definition"],
                "node_id": node["id"],
                "node_type": node["type"],
                "gate": node["gate"] or "",
                "parent_node_id": node["parent"] or "",
                "node_description": node["description"],
                "linked_hazard_ids": ";".join(tree["parents"]),
                "ccf_ids": ";".join(tree["ccf"]),
                "requirement_refs": ";".join(tree["requirements"]),
                "candidate_phase": tree["phase"],
                "risk_state": data["risk_state"],
                "evidence_state": data["evidence_state"],
            })
    return ccf_rows, fta_rows


def write_outputs() -> None:
    ccf_rows, fta_rows = build_outputs()
    for path, fields, rows in (
        (CCF_CSV, CCF_FIELDS, ccf_rows),
        (FTA_CSV, FTA_FIELDS, fta_rows),
    ):
        with path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    write_outputs()
