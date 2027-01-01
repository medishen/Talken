#!/usr/bin/env python3
"""Build hardware-domain H1 assurance routes without making control decisions."""
from __future__ import annotations
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CROSSWALK = ROOT / "tests" / "h1-security-review-crosswalk.csv"
MATRIX = ROOT / "SPEC" / "security-control-allocation-and-verification-matrix.json"
CSV_OUTPUT = ROOT / "tests" / "hardware-h1-control-gap-review.csv"
JSON_OUTPUT = ROOT / "SPEC" / "hardware-h1-subsystem-review.json"
ROUTES = json.loads(r'''{"AUD-001":{"lane":"SECURITY_CONTROL_CANDIDATE_REVIEW","controls":"SCA-SERVICE-001;SCA-PRIVACY-001","refs":"INTG-020"},"AUD-020":{"lane":"SECURITY_CONTROL_CANDIDATE_REVIEW","controls":"SCA-PHYSICAL-001;SCA-CAPTURE-001","refs":"TRUST-015;INTG-026"},"CAM-014":{"lane":"SECURITY_CONTROL_CANDIDATE_REVIEW","controls":"SCA-PRIVACY-001;SCA-DIAG-001","refs":"INTG-021"},"HW-042":{"lane":"SECURITY_CONTROL_CANDIDATE_REVIEW","controls":"SCA-CAPTURE-001;SCA-PRIVACY-001","refs":"INTG-022"},"HW-128":{"lane":"SECURITY_CONTROL_CANDIDATE_REVIEW","controls":"SCA-KEY-001;SCA-PROVISION-001","refs":"TRUST-008;INTG-018"},"HW-129":{"lane":"SECURITY_CONTROL_CANDIDATE_REVIEW","controls":"SCA-PROVISION-001;SCA-MODEM-001","refs":"TRUST-014;INTG-017"},"LOC-001":{"lane":"SECURITY_CONTROL_CANDIDATE_REVIEW","controls":"SCA-CAPTURE-001;SCA-PORTAL-001;SCA-SERVICE-001","refs":"INTG-022"},"LOC-011":{"lane":"SECURITY_CONTROL_CANDIDATE_REVIEW","controls":"SCA-DIAG-001;SCA-PRIVACY-001","refs":"INTG-022"},"LOC-012":{"lane":"SECURITY_CONTROL_CANDIDATE_REVIEW","controls":"SCA-NETPOL-001;SCA-PRIVACY-001","refs":"INTG-022"},"LOC-013":{"lane":"SECURITY_CONTROL_CANDIDATE_REVIEW","controls":"SCA-SERVICE-001;SCA-CAPTURE-001;SCA-PRIVACY-001","refs":"INTG-017;INTG-022"},"LOC-019":{"lane":"SECURITY_CONTROL_CANDIDATE_REVIEW","controls":"SCA-NETPOL-001;SCA-PRIVACY-001;SCA-MODEM-001","refs":"INTG-022"},"RAD-010":{"lane":"SECURITY_CONTROL_CANDIDATE_REVIEW","controls":"SCA-KEY-001;SCA-NET-001","refs":"INTG-019"},"RAD-022":{"lane":"SECURITY_CONTROL_CANDIDATE_REVIEW","controls":"SCA-DIAG-001;SCA-PRIVACY-001","refs":"INTG-019"},"RAD-024":{"lane":"SECURITY_CONTROL_CANDIDATE_REVIEW","controls":"SCA-UPDATE-001;SCA-SUPPLY-001;SCA-MODEM-001","refs":"INTG-012;INTG-027"},"RAD-020":{"lane":"SECURITY_CONTROL_CANDIDATE_REVIEW","controls":"SCA-NET-001;SCA-MODEM-001;SCA-PHYSICAL-001","refs":"INTG-018;SAFE-022"},"AUD-023":{"lane":"SAFETY_REGULATORY_PHYSICAL_REVIEW","controls":"","refs":"SAFE-011;SAFE-017;INTG-020"},"AUD-025":{"lane":"SAFETY_REGULATORY_PHYSICAL_REVIEW","controls":"","refs":"SAFE-004;SAFE-005;SAFE-006;INTG-017"},"CAM-018":{"lane":"SAFETY_REGULATORY_PHYSICAL_REVIEW","controls":"","refs":"SAFE-010;SAFE-011;INTG-021;INTG-025"},"HW-060":{"lane":"SAFETY_REGULATORY_PHYSICAL_REVIEW","controls":"","refs":"SAFE-014;SAFE-015;INTG-018"},"HW-061":{"lane":"SAFETY_REGULATORY_PHYSICAL_REVIEW","controls":"","refs":"SAFE-010;SAFE-011;INTG-025;PERF-025;PERF-027"},"HW-062":{"lane":"SAFETY_REGULATORY_PHYSICAL_REVIEW","controls":"","refs":"SAFE-007;SAFE-008;SAFE-012;SAFE-013;INTG-024"},"HW-090":{"lane":"SAFETY_REGULATORY_PHYSICAL_REVIEW","controls":"","refs":"SAFE-007;SAFE-009;SAFE-012"},"HW-091":{"lane":"SAFETY_REGULATORY_PHYSICAL_REVIEW","controls":"","refs":"SAFE-007;SAFE-008;SAFE-009"},"HW-093":{"lane":"SAFETY_REGULATORY_PHYSICAL_REVIEW","controls":"","refs":"SAFE-008;SAFE-010;SAFE-011;INTG-025"},"HW-096":{"lane":"SAFETY_REGULATORY_PHYSICAL_REVIEW","controls":"","refs":"SAFE-010;SAFE-011;INTG-025;PERF-025"},"HW-097":{"lane":"SAFETY_REGULATORY_PHYSICAL_REVIEW","controls":"","refs":"SAFE-008;SAFE-010;SAFE-011;INTG-025"},"HW-098":{"lane":"SAFETY_REGULATORY_PHYSICAL_REVIEW","controls":"","refs":"SAFE-012"},"HW-099":{"lane":"SAFETY_REGULATORY_PHYSICAL_REVIEW","controls":"","refs":"SAFE-012;SAFE-016;SAFE-035"},"HW-100":{"lane":"SAFETY_REGULATORY_PHYSICAL_REVIEW","controls":"","refs":"SAFE-012;SAFE-013;SAFE-034"},"HW-105":{"lane":"SAFETY_REGULATORY_PHYSICAL_REVIEW","controls":"","refs":"SAFE-018;SAFE-019;INTG-029"},"HW-107":{"lane":"SAFETY_REGULATORY_PHYSICAL_REVIEW","controls":"","refs":"SAFE-012;SAFE-017"},"HW-092":{"lane":"SAFETY_REGULATORY_PHYSICAL_REVIEW","controls":"","refs":"SAFE-013;SAFE-034"},"HW-123":{"lane":"SAFETY_REGULATORY_PHYSICAL_REVIEW","controls":"","refs":"SAFE-014;SAFE-015;SAFE-016;INTG-018"},"HW-125":{"lane":"SAFETY_REGULATORY_PHYSICAL_REVIEW","controls":"","refs":"SAFE-015;SAFE-016;SAFE-022;INTG-019"},"RAD-009":{"lane":"SAFETY_REGULATORY_PHYSICAL_REVIEW","controls":"","refs":"SAFE-015;SAFE-022;INTG-019"},"RAD-017":{"lane":"SAFETY_REGULATORY_PHYSICAL_REVIEW","controls":"","refs":"SAFE-014;SAFE-015;SAFE-016;SAFE-028"},"RAD-023":{"lane":"SAFETY_REGULATORY_PHYSICAL_REVIEW","controls":"","refs":"SAFE-001;SAFE-002;SAFE-004;SAFE-005;INTG-017"},"LOC-014":{"lane":"SAFETY_REGULATORY_PHYSICAL_REVIEW","controls":"","refs":"SAFE-001;SAFE-002;SAFE-004;SAFE-005;INTG-017;INTG-022"},"AUD-002":{"lane":"FUNCTIONAL_PLATFORM_INTEGRATION_REVIEW","controls":"","refs":"INTG-020"},"HW-063":{"lane":"FUNCTIONAL_PLATFORM_INTEGRATION_REVIEW","controls":"","refs":"SAFE-034;INTG-030"},"HW-089":{"lane":"FUNCTIONAL_PLATFORM_INTEGRATION_REVIEW","controls":"","refs":"INTG-001;INTG-003;INTG-008;INTG-032"},"HW-122":{"lane":"FUNCTIONAL_PLATFORM_INTEGRATION_REVIEW","controls":"","refs":"INTG-017;INTG-018"},"HW-124":{"lane":"FUNCTIONAL_PLATFORM_INTEGRATION_REVIEW","controls":"","refs":"INTG-018"},"HW-127":{"lane":"FUNCTIONAL_PLATFORM_INTEGRATION_REVIEW","controls":"","refs":"INTG-022"},"LOC-020":{"lane":"FUNCTIONAL_PLATFORM_INTEGRATION_REVIEW","controls":"","refs":"INTG-022;PERF-027"},"RAD-001":{"lane":"FUNCTIONAL_PLATFORM_INTEGRATION_REVIEW","controls":"","refs":"INTG-001;INTG-032"},"LOC-017":{"lane":"POWER_PERFORMANCE_REVIEW","controls":"","refs":"PWR-044;PWR-045;PWR-046;INTG-022"},"RAD-019":{"lane":"POWER_PERFORMANCE_REVIEW","controls":"","refs":"PWR-033;PWR-034;PWR-035;PWR-036;PWR-037;INTG-018;INTG-019"}}''')
UNROUTED_IDS = {"RAD-025", "RAD-026", "RAD-027", "RAD-028"}
UNROUTED_ROUTE = {"lane": "DOMAIN_OWNER_QA_DISPOSITION_REQUIRED", "controls": "", "refs": ""}

LANE_TEXT = {
    "SECURITY_CONTROL_CANDIDATE_REVIEW": (
        "Potential security, privacy or trust relationship. Candidate SCA references are suggestions only and require human approval.",
        "Review candidate SCA references with security/domain owner and QA; change the matrix only after explicit approval.",
    ),
    "SAFETY_REGULATORY_PHYSICAL_REVIEW": (
        "Potential physical safety, RF, acoustic, thermal, ingress, material or market-conformity route; do not force it into the cybersecurity matrix.",
        "Route to safety/regulatory and hardware domain review; define applicable market, hazard, acceptance criteria and qualified evidence.",
    ),
    "FUNCTIONAL_PLATFORM_INTEGRATION_REVIEW": (
        "Subsystem capability, interface, repairability or platform-selection concern requiring domain-owned integration evidence.",
        "Route to platform/subsystem owner and QA for interface, capability, failure behavior and hardware evidence review.",
    ),
    "POWER_PERFORMANCE_REVIEW": (
        "Power, energy, suspend/wakeup or radio-activity concern requiring workload-based measurement.",
        "Route to Power Manager/platform integration and QA; define workload, wakeup, measurement method and target-hardware evidence.",
    ),
    "DOMAIN_OWNER_QA_DISPOSITION_REQUIRED": (
        "New hardware-domain H1 item has no reviewed assurance route in the existing register; no control or domain-specific route is inferred.",
        "Hardware/domain owner and QA must review applicability and select the appropriate security, safety, functional, power/performance or other assurance route. This refresh assigns no SCA or SAFE/INTG/PWR/PERF reference.",
    ),
}


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def build_outputs() -> tuple[list[dict[str, str]], dict[str, object]]:
    crosswalk = read_rows(CROSSWALK)
    source = [
        row for row in crosswalk
        if row["domain"] == "Hardware/platform/security integration"
        and row["risk_review_tier"] == "H1_REVIEW_FIRST"
        and not row["explicit_control_ids"]
    ]
    expected_ids = set(ROUTES) | UNROUTED_IDS
    source_ids = {row["requirement_id"] for row in source}
    if len(source) != len(source_ids) or source_ids != expected_ids:
        raise ValueError("hardware H1 gap inventory mismatch")

    hardware_h1 = [
        row for row in crosswalk
        if row["domain"] == "Hardware/platform/security integration"
        and row["risk_review_tier"] == "H1_REVIEW_FIRST"
    ]
    matrix = json.loads(MATRIX.read_text(encoding="utf-8"))
    known_controls = {item["id"] for item in matrix["controls"]}
    result: list[dict[str, str]] = []
    for original in source:
        route = ROUTES.get(original["requirement_id"], UNROUTED_ROUTE)
        candidates = set(filter(None, route["controls"].split(";")))
        if not candidates.issubset(known_controls):
            raise ValueError(f"unknown candidate control for {original['requirement_id']}")
        is_security_lane = route["lane"] == "SECURITY_CONTROL_CANDIDATE_REVIEW"
        if is_security_lane != bool(candidates):
            raise ValueError(f"candidate controls/lane mismatch for {original['requirement_id']}")
        rationale, action = LANE_TEXT[route["lane"]]
        result.append({
            **original,
            "review_lane": route["lane"],
            "candidate_sca_control_ids": route["controls"],
            "non_security_assurance_references": route["refs"],
            "review_rationale": rationale,
            "requirement_specific_routing_note": original["requirement_definition"],
            "hardware_review_action": action,
            "review_state": "UNREVIEWED_CANDIDATE_ROUTING",
        })

    lane_counts: dict[str, int] = {}
    phase_counts: dict[str, int] = {}
    for row in result:
        lane_counts[row["review_lane"]] = lane_counts.get(row["review_lane"], 0) + 1
        phase_counts[row["earliest_candidate_phase"]] = phase_counts.get(row["earliest_candidate_phase"], 0) + 1

    summary = {
        "schema_version": 1,
        "status": "PROPOSED_HARDWARE_H1_REVIEW_ROUTING_NOT_ASSURANCE_EVIDENCE",
        "prepared_on": "2027-01-01",
        "counts": {
            "hardware_domain_h1_requirements": len(hardware_h1),
            "explicit_sca_reference_count": sum(bool(row["explicit_control_ids"]) for row in hardware_h1),
            "hardware_domain_h1_control_reference_gaps": len(result),
            "security_control_candidate_review": lane_counts.get("SECURITY_CONTROL_CANDIDATE_REVIEW", 0),
            "safety_regulatory_physical_review": lane_counts.get("SAFETY_REGULATORY_PHYSICAL_REVIEW", 0),
            "functional_platform_integration_review": lane_counts.get("FUNCTIONAL_PLATFORM_INTEGRATION_REVIEW", 0),
            "power_performance_review": lane_counts.get("POWER_PERFORMANCE_REVIEW", 0),
            "domain_owner_qa_disposition_required": lane_counts.get("DOMAIN_OWNER_QA_DISPOSITION_REQUIRED", 0),
            "p1_candidate_board_or_later": phase_counts.get("P1_CANDIDATE_BOARD_OR_LATER", 0),
            "p3_production_qualification": phase_counts.get("P3_PRODUCTION_QUALIFICATION", 0),
        },
        "lane_counts": lane_counts,
        "phase_counts": phase_counts,
        "candidate_security_controls": sorted({
            identifier for row in result
            for identifier in row["candidate_sca_control_ids"].split(";") if identifier
        }),
        "evidence_boundary": {
            "candidate_control_references_are_suggestions_not_matrix_changes": True,
            "no_control_is_marked_implemented_or_verified": True,
            "all_review_rows_require_domain_owner_and_qa_disposition": True,
            "g0": "BLOCKED",
            "adr_0031": "PROPOSED",
            "p0": "NOT_STARTED",
        },
        "review_rules": [
            "A missing SCA reference is not automatically a security defect. Use the assurance route appropriate to the requirement.",
            "Only SECURITY_CONTROL_CANDIDATE_REVIEW rows name candidate SCA controls; suggestions require human review.",
            "New hardware-domain H1 rows without a reviewed route remain DOMAIN_OWNER_QA_DISPOSITION_REQUIRED; no candidate reference is invented.",
            "Safety, regulatory, power/performance and functional integration rows route to SAFE, PWR, PERF or INTG rather than the security matrix.",
            "Optional NFC, secure-element, SIM/eSIM, Wi-Fi and GNSS capabilities remain conditional on product selection.",
            "Preserve candidate phase gates; P1 needs a selected board/component and P3 remains production qualification.",
        ],
    }
    return result, summary


def main() -> None:
    rows, summary = build_outputs()
    with CSV_OUTPUT.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    JSON_OUTPUT.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(rows)} rows: {summary['lane_counts']}")


if __name__ == "__main__":
    main()
