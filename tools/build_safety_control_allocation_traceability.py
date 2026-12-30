#!/usr/bin/env python3
"""Build the safety allocation CSV view from its canonical JSON register.

This utility performs structural and provenance checks only. It does not
assess risk, approve a safety control, execute product tests, or authorize
pre-G0 implementation or hardware activity.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any
from io import StringIO

ROOT = Path(__file__).resolve().parents[1]
REGISTER_PATH = ROOT / "SPEC/safety-control-allocation-and-verification-traceability.json"
SUBSYSTEM_PATH = ROOT / "SPEC/product-safety-hazard-register.json"
CROSS_SYSTEM_PATH = ROOT / "SPEC/cross-system-hazard-register.json"
CCF_FTA_PATH = ROOT / "SPEC/common-cause-and-fault-tree-register.json"
OUTPUT_PATH = ROOT / "tests/safety-control-allocation-traceability.csv"

FIELDNAMES = [
    "allocation_id", "source_type", "source_id", "title", "parent_hazard_ids",
    "direct_requirement_refs", "inherited_requirement_refs", "requirement_ref_provenance",
    "candidate_phase", "candidate_control_objective", "candidate_barrier_positions",
    "candidate_owner_role", "candidate_verification_method", "candidate_evidence_types",
    "pre_g0_allowed_evidence", "post_g0_candidate_evidence", "acceptance_criteria_basis",
    "acceptance_criteria_state", "allocation_state", "implementation_state",
    "verification_state", "approval_state", "related_event_or_node_ids", "linked_test_case_ids",
]


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def ordered_unique(values: list[str]) -> list[str]:
    return list(dict.fromkeys(values))


def cell(value: Any) -> str:
    if isinstance(value, list):
        return ";".join(str(item) for item in value)
    if isinstance(value, dict):
        return json.dumps(value, ensure_ascii=False, sort_keys=True)
    return "" if value is None else str(value)


def validate_register(
    register: dict[str, Any],
    subsystem: dict[str, Any],
    cross_system: dict[str, Any],
    ccf_fta: dict[str, Any],
) -> None:
    """Fail closed when source links or assurance states drift."""
    if register.get("status") != "PROPOSED_SAFETY_ALLOCATION_AND_VERIFICATION_TRACEABILITY_NOT_APPROVED":
        raise ValueError("Canonical register must remain in the proposed/unapproved state.")

    allocations = register.get("allocations", [])
    expected_count = (
        len(subsystem["hazards"])
        + len(cross_system["hazards"])
        + len(ccf_fta["common_cause_register"])
        + len(ccf_fta["fault_trees"])
    )
    if len(allocations) != expected_count:
        raise ValueError(f"Expected {expected_count} allocations, found {len(allocations)}.")

    by_source = {(item["source_type"], item["source_id"]): item for item in allocations}
    if len(by_source) != len(allocations):
        raise ValueError("Duplicate source allocation.")

    subsystem_by_id = {item["hazard_id"]: item for item in subsystem["hazards"]}
    cross_by_id = {item["hazard_id"]: item for item in cross_system["hazards"]}

    for hazard in subsystem["hazards"]:
        allocation = by_source.get(("SUBSYSTEM_HAZARD", hazard["hazard_id"]))
        if allocation is None:
            raise ValueError(f"Missing subsystem hazard allocation: {hazard['hazard_id']}")
        if allocation["direct_requirement_refs"] != hazard["requirement_ids"]:
            raise ValueError(f"Subsystem direct refs drifted: {hazard['hazard_id']}")
        if allocation["inherited_requirement_refs"]:
            raise ValueError("Subsystem hazard allocation cannot carry inherited refs.")

    for hazard in cross_system["hazards"]:
        allocation = by_source.get(("CROSS_SYSTEM_HAZARD", hazard["hazard_id"]))
        if allocation is None:
            raise ValueError(f"Missing cross-system allocation: {hazard['hazard_id']}")
        if allocation["direct_requirement_refs"] != hazard["requirement_refs"]:
            raise ValueError(f"Cross-system direct refs drifted: {hazard['hazard_id']}")
        if allocation["parent_hazard_ids"] != hazard["linked_hazard_ids"]:
            raise ValueError(f"Cross-system parent hazard links drifted: {hazard['hazard_id']}")
        if allocation["inherited_requirement_refs"]:
            raise ValueError("Cross-system refs must remain direct source refs.")

    for hypothesis in ccf_fta["common_cause_register"]:
        allocation = by_source.get(("COMMON_CAUSE_HYPOTHESIS", hypothesis["id"]))
        if allocation is None:
            raise ValueError(f"Missing CCF allocation: {hypothesis['id']}")
        if allocation["direct_requirement_refs"]:
            raise ValueError("CCF must not claim direct requirement allocation.")
        if allocation["parent_hazard_ids"] != hypothesis["linked_hazards"]:
            raise ValueError(f"CCF parent links drifted: {hypothesis['id']}")
        inherited = ordered_unique([
            requirement
            for parent_id in hypothesis["linked_hazards"]
            for requirement in subsystem_by_id[parent_id]["requirement_ids"]
        ])
        if allocation["inherited_requirement_refs"] != inherited:
            raise ValueError(f"CCF inherited refs or provenance drifted: {hypothesis['id']}")
        if allocation["requirement_ref_provenance"] != "INHERITED_FROM_LINKED_SUBSYSTEM_HAZARDS_ONLY":
            raise ValueError(f"CCF provenance label missing: {hypothesis['id']}")

    for tree in ccf_fta["fault_trees"]:
        allocation = by_source.get(("FAULT_TREE", tree["tree_id"]))
        if allocation is None:
            raise ValueError(f"Missing FTA allocation: {tree['tree_id']}")
        if allocation["direct_requirement_refs"] != tree["requirements"]:
            raise ValueError(f"FTA direct refs drifted: {tree['tree_id']}")
        if allocation["parent_hazard_ids"] != tree["parents"]:
            raise ValueError(f"FTA parent links drifted: {tree['tree_id']}")
        event_ids = [node["id"] for node in tree["nodes"] if node.get("id")]
        if allocation["related_event_or_node_ids"] != event_ids:
            raise ValueError(f"FTA event/node links drifted: {tree['tree_id']}")

    for allocation in allocations:
        if allocation["allocation_state"] != "CANDIDATE_PROPOSAL":
            raise ValueError(f"Unexpected allocation state: {allocation['allocation_id']}")
        if allocation["implementation_state"] != "NOT_IMPLEMENTED":
            raise ValueError(f"Implementation over-claim: {allocation['allocation_id']}")
        if allocation["verification_state"] != "NOT_VERIFIED":
            raise ValueError(f"Verification over-claim: {allocation['allocation_id']}")
        if allocation["approval_state"] != "REVIEW_REQUIRED":
            raise ValueError(f"Approval over-claim: {allocation['allocation_id']}")
        for required in (
            "candidate_control_objective", "candidate_owner_role",
            "candidate_verification_method", "acceptance_criteria_basis",
            "pre_g0_allowed_evidence", "post_g0_candidate_evidence",
        ):
            if not allocation.get(required):
                raise ValueError(f"Missing {required}: {allocation['allocation_id']}")
        if allocation.get("linked_test_case_ids"):
            raise ValueError("This stage must not invent test-case IDs.")

    boundary = register["evidence_boundary"]
    if boundary.get("g0") != "BLOCKED" or boundary.get("adr_0031") != "PROPOSED":
        raise ValueError("Project decision boundary was changed.")
    if boundary.get("p0") != "NOT_STARTED":
        raise ValueError("P0 must remain NOT_STARTED.")
    for key in (
        "implementation_or_test_evidence_claimed", "candidate_controls_are_implemented",
        "verification_performed", "residual_risk_accepted",
        "safety_or_compliance_claim_authorized", "numeric_acceptance_thresholds_invented",
        "test_case_ids_created", "battery_abuse_testing_authorized",
    ):
        if boundary.get(key) is not False:
            raise ValueError(f"Evidence boundary must remain false: {key}")

    counts = register["counts"]
    actual = {
        "subsystem_hazards": len(subsystem["hazards"]),
        "cross_system_hazards": len(cross_system["hazards"]),
        "common_cause_hypotheses": len(ccf_fta["common_cause_register"]),
        "fault_trees": len(ccf_fta["fault_trees"]),
        "allocation_records": len(allocations),
        "direct_requirement_reference_pairs": sum(len(x["direct_requirement_refs"]) for x in allocations),
        "inherited_requirement_reference_pairs": sum(len(x["inherited_requirement_refs"]) for x in allocations),
        "linked_fta_event_nodes": sum(
            len(x["related_event_or_node_ids"]) for x in allocations if x["source_type"] == "FAULT_TREE"
        ),
    }
    if counts != actual:
        raise ValueError(f"Register count summary drifted: expected {actual}, found {counts}")


def render_csv(register: dict[str, Any]) -> str:
    stream = StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=FIELDNAMES, lineterminator="\\n")
    writer.writeheader()
    for allocation in register["allocations"]:
        writer.writerow({field: cell(allocation.get(field, "")) for field in FIELDNAMES})
    return stream.getvalue()


def build(check: bool = False) -> int:
    register = load_json(REGISTER_PATH)
    subsystem = load_json(SUBSYSTEM_PATH)
    cross_system = load_json(CROSS_SYSTEM_PATH)
    ccf_fta = load_json(CCF_FTA_PATH)
    validate_register(register, subsystem, cross_system, ccf_fta)
    generated = render_csv(register)

    if check:
        existing = OUTPUT_PATH.read_text(encoding="utf-8")
        if existing != generated:
            raise SystemExit("CSV is stale. Run tools/build_safety_control_allocation_traceability.py")
    else:
        OUTPUT_PATH.write_text(generated, encoding="utf-8", newline="")

    return len(register["allocations"])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify the committed CSV without rewriting it")
    args = parser.parse_args()
    count = build(check=args.check)
    print(f"Validated {count} safety allocation records.")


if __name__ == "__main__":
    main()
