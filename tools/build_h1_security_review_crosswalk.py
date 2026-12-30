#!/usr/bin/env python3
"""Build an exact-reference crosswalk for H1 requirements and allocated security controls."""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QUEUE_PATH = ROOT / "tests" / "requirement-review-priority-queue.csv"
MATRIX_PATH = ROOT / "SPEC" / "security-control-allocation-and-verification-matrix.json"
THREAT_PATH = ROOT / "SPEC" / "system-security-threat-model.json"
FLOW_PATH = ROOT / "SPEC" / "system-data-flow-and-attack-surface-map.json"
CSV_OUTPUT = ROOT / "tests" / "h1-security-review-crosswalk.csv"
JSON_OUTPUT = ROOT / "SPEC" / "h1-security-review-crosswalk.json"
REQUIREMENT_REF = re.compile(r"^([A-Z][A-Z0-9]*)-(\d{3})(?:\.\.([A-Z][A-Z0-9]*)-(\d{3}))?$")


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def expand_requirement_ref(reference: str) -> list[str]:
    match = REQUIREMENT_REF.fullmatch(reference)
    if match is None:
        raise ValueError(f"invalid requirement reference: {reference}")
    prefix, start, end_prefix, end = match.groups()
    if end_prefix is not None and end_prefix != prefix:
        raise ValueError(f"cross-namespace requirement range: {reference}")
    first = int(start)
    last = int(end) if end is not None else first
    if last < first:
        raise ValueError(f"reversed requirement range: {reference}")
    return [f"{prefix}-{number:03d}" for number in range(first, last + 1)]


def unique_sorted(values: list[str]) -> list[str]:
    return sorted(set(values))


def build_outputs() -> tuple[list[dict[str, str]], dict[str, object]]:
    priority_rows = [row for row in read_csv(QUEUE_PATH) if row["risk_review_tier"] == "H1_REVIEW_FIRST"]
    matrix = json.loads(MATRIX_PATH.read_text(encoding="utf-8"))
    threat_model = json.loads(THREAT_PATH.read_text(encoding="utf-8"))
    flow_map = json.loads(FLOW_PATH.read_text(encoding="utf-8"))

    threats_by_id = {item["id"]: item for item in threat_model["threats"]}
    cases_by_id = {item["id"]: item for item in matrix["verification_cases"]}
    flows_by_id = {item["id"]: item for item in flow_map["flow_register"]}
    surfaces_by_id = {item["id"]: item for item in flow_map["attack_surface_register"]}

    controls_by_requirement: dict[str, list[dict[str, object]]] = {}
    for control in matrix["controls"]:
        for reference in control["requirements"]:
            for requirement_id in expand_requirement_ref(reference):
                controls_by_requirement.setdefault(requirement_id, []).append(control)

    rows: list[dict[str, str]] = []
    severity_rank = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}
    for source in priority_rows:
        controls = sorted(controls_by_requirement.get(source["requirement_id"], []), key=lambda item: item["id"])
        threat_ids = unique_sorted([threat_id for item in controls for threat_id in item["threats"]])
        case_ids = unique_sorted([case_id for item in controls for case_id in item["tests"]])
        flow_ids = unique_sorted([flow_id for item in controls for flow_id in item["flow_ids"]])
        surface_ids = unique_sorted([surface_id for item in controls for surface_id in item["attack_surface_ids"]])

        for identifier in threat_ids:
            if identifier not in threats_by_id:
                raise ValueError(f"unknown threat reference: {identifier}")
        for identifier in case_ids:
            if identifier not in cases_by_id:
                raise ValueError(f"unknown verification-case reference: {identifier}")
        for identifier in flow_ids:
            if identifier not in flows_by_id:
                raise ValueError(f"unknown data-flow reference: {identifier}")
        for identifier in surface_ids:
            if identifier not in surfaces_by_id:
                raise ValueError(f"unknown attack-surface reference: {identifier}")

        severities = sorted(
            {threats_by_id[identifier]["severity"] for identifier in threat_ids},
            key=lambda severity: severity_rank[severity],
        )
        has_control = bool(controls)
        row = {
            **source,
            "explicit_control_ids": ";".join(item["id"] for item in controls),
            "explicit_control_names": ";".join(item["name"] for item in controls),
            "linked_threat_ids": ";".join(threat_ids),
            "linked_threat_model_severities": ";".join(severities),
            "related_planned_verification_case_ids": ";".join(case_ids),
            "related_data_flow_ids": ";".join(flow_ids),
            "related_attack_surface_ids": ";".join(surface_ids),
            "logical_control_owner_roles": ";".join(unique_sorted([item["owner"] for item in controls])),
            "control_allocation_states": ";".join(unique_sorted([item["allocation_state"] for item in controls])),
            "control_implementation_states": ";".join(unique_sorted([item["implementation_state"] for item in controls])),
            "control_verification_states": ";".join(unique_sorted([item["verification_state"] for item in controls])),
            "control_approval_states": ";".join(unique_sorted([item["approval_state"] for item in controls])),
            "mapping_basis": "EXPLICIT_SCA_REQUIREMENT_REFERENCE" if has_control else "NO_EXPLICIT_SCA_REQUIREMENT_REFERENCE",
            "review_disposition": "DOMAIN_REVIEW_REQUIRED" if has_control else "CONTROL_MAPPING_GAP_REVIEW_REQUIRED",
            "required_reviewer_action": (
                "Confirm allocation applicability; inspect linked threats, scenarios, target phase and acceptance evidence. Do not infer implementation or verification from allocation."
                if has_control else
                "Security/architecture domain owner and QA must decide whether an existing control applies, a new allocation is needed, or a documented rationale explains the absence. Do not infer a mapping from keyword similarity."
            ),
        }
        rows.append(row)

    if not rows:
        raise ValueError("H1 review queue is empty")
    columns = list(rows[0])
    domain_summary: dict[str, dict[str, int]] = {}
    for row in rows:
        domain = row["domain"]
        item = domain_summary.setdefault(domain, {
            "h1_requirement_count": 0,
            "explicit_control_mapped_count": 0,
            "control_mapping_gap_count": 0,
        })
        item["h1_requirement_count"] += 1
        if row["explicit_control_ids"]:
            item["explicit_control_mapped_count"] += 1
        else:
            item["control_mapping_gap_count"] += 1

    def values(field: str) -> list[str]:
        return unique_sorted([value for row in rows for value in row[field].split(";") if value])

    control_ids = values("explicit_control_ids")
    threat_ids = values("linked_threat_ids")
    case_ids = values("related_planned_verification_case_ids")
    flow_ids = values("related_data_flow_ids")
    surface_ids = values("related_attack_surface_ids")
    unmapped = [row for row in rows if not row["explicit_control_ids"]]
    mapped = len(rows) - len(unmapped)

    control_state_summary: dict[str, int] = {}
    for control in matrix["controls"]:
        state = "/".join((
            control["implementation_state"],
            control["verification_state"],
            control["approval_state"],
        ))
        control_state_summary[state] = control_state_summary.get(state, 0) + 1

    summary = {
        "schema_version": 1,
        "status": "PROPOSED_H1_REVIEW_CROSSWALK_NOT_VERIFICATION_EVIDENCE",
        "prepared_on": "2026-12-31",
        "scope": "All H1_REVIEW_FIRST rows in the corrected requirement review priority queue. Mapping uses exact explicit requirement references in the security control allocation matrix only.",
        "source_files": [
            "tests/requirement-review-priority-queue.csv",
            "SPEC/security-control-allocation-and-verification-matrix.json",
            "SPEC/system-security-threat-model.json",
            "SPEC/system-data-flow-and-attack-surface-map.json",
        ],
        "counts": {
            "h1_requirements": len(rows),
            "requirements_with_explicit_control_reference": mapped,
            "requirements_without_explicit_control_reference": len(unmapped),
            "explicit_control_reference_rate_percent": round(100 * mapped / len(rows), 1),
            "unique_linked_controls": len(control_ids),
            "unique_linked_threats": len(threat_ids),
            "unique_linked_verification_scenarios": len(case_ids),
            "unique_linked_data_flows": len(flow_ids),
            "unique_linked_attack_surfaces": len(surface_ids),
            "mapped_requirement_control_pairs": sum(
                len(row["explicit_control_ids"].split(";")) for row in rows if row["explicit_control_ids"]
            ),
        },
        "domain_summary": domain_summary,
        "linked_control_ids": control_ids,
        "linked_threat_ids": threat_ids,
        "linked_planned_verification_case_ids": case_ids,
        "linked_data_flow_ids": flow_ids,
        "linked_attack_surface_ids": surface_ids,
        "unmapped_h1_requirement_ids": [row["requirement_id"] for row in unmapped],
        "control_state_summary": control_state_summary,
        "evidence_boundary": {
            "control_matrix": matrix["evidence_boundary"],
            "threat_model": threat_model["evidence_boundary"],
            "all_linked_verification_scenarios_are_planned_not_executed": all(
                cases_by_id[identifier]["execution_status"] == "PLANNED_NOT_EXECUTED"
                for identifier in case_ids
            ),
            "no_implementation_or_runtime_verification_claimed": True,
        },
        "mapping_policy": [
            "Only explicit exact requirement IDs or same-namespace ranges declared in a control requirements field are used.",
            "Keyword similarity is never used to fabricate a threat or control mapping.",
            "An unmapped row means no explicit matrix requirement reference exists; it does not prove no relevant control or threat exists.",
            "An explicit mapping is logical allocation only, not implementation, enforcement, verification, approval or risk acceptance.",
        ],
        "review_limits": [
            "H1_REVIEW_FIRST is heuristic triage based on requirement ID/text/source section, not an approved safety/security risk classification.",
            "The classifier excludes domain labels and separates safety, security, data, connectivity and power/performance signal groups.",
            "Domain-owner and QA review remain outstanding for every row.",
            "G0 remains BLOCKED, ADR-0031 remains PROPOSED and P0 remains NOT_STARTED.",
            "No product build, runtime execution, hardware test or qualification is authorized by this artifact.",
        ],
    }
    return rows, summary


def main() -> None:
    rows, summary = build_outputs()
    CSV_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with CSV_OUTPUT.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    JSON_OUTPUT.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        f"Wrote {len(rows)} H1 rows: "
        f"{summary['counts']['requirements_with_explicit_control_reference']} explicitly mapped, "
        f"{summary['counts']['requirements_without_explicit_control_reference']} mapping gaps."
    )


if __name__ == "__main__":
    main()
