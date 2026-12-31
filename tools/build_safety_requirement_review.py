#!/usr/bin/env python3
"""Build the safety requirement adequacy screen from canonical TALKEN sources.

This is a static text-screening tool. It does not approve requirements, set
safety limits, create test cases, verify product behavior, or pass project gates.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from io import StringIO
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
ALLOCATION_PATH = ROOT / "SPEC/safety-control-allocation-and-verification-traceability.json"
OUTPUT_JSON = ROOT / "SPEC/safety-requirement-adequacy-review.json"
OUTPUT_CSV = ROOT / "tests/safety-requirement-adequacy-review.csv"

HW_SOURCE_RANGES = (
    (60, 63, "SPEC/04-hardware-architecture.md"),
    (70, 86, "SPEC/12-display-and-input-architecture.md"),
    (87, 112, "SPEC/13-mechanical-and-industrial-design-architecture.md"),
    (113, 121, "SPEC/14-battery-charging-and-energy-storage-architecture.md"),
    (122, 131, "SPEC/15-connectivity-radio-and-rf-architecture.md"),
)
PREFIX_SOURCES = {
    "AUD": "SPEC/16-audio-and-acoustic-architecture.md",
    "CAM": "SPEC/17-camera-and-imaging-architecture.md",
    "INTG": "SPEC/31-hardware-software-platform-integration-readiness.md",
    "LOC": "SPEC/18-location-and-sensor-architecture.md",
    "PROT": "SPEC/34-prototype-readiness-and-architecture-baseline.md",
    "PWR": "SPEC/06-power-architecture.md",
    "RAD": "SPEC/15-connectivity-radio-and-rf-architecture.md",
    "REL": "SPEC/28-system-reliability-fault-tolerance-and-recovery-engineering.md",
    "SAFE": "SPEC/32-product-safety-regulatory-and-compliance-readiness.md",
    "SEC": "SPEC/07-security-architecture.md",
    "SRV": "SPEC/10-system-services-architecture.md",
}
AMBIGUITY_RULES = [
    ("SAFE_OR_UNSAFE", re.compile(r"\bsafe(?:ty)?\b", re.I)),
    ("REQUIRED_WITHOUT_BOUND", re.compile(r"\brequired\b", re.I)),
    ("APPROPRIATE_OR_SUITABLE", re.compile(r"\bappropriate(?:ly)?\b|\bsuitable\b", re.I)),
    ("SUFFICIENT_WITHOUT_BOUND", re.compile(r"\bsufficient(?:ly)?\b", re.I)),
    ("BOUNDED_OR_LIMIT_WITHOUT_LOCAL_VALUE", re.compile(r"\bbounded\b|\blimit(?:s)?\b|\bthreshold(?:s)?\b", re.I)),
    ("UNNECESSARY_OR_MINIMIZED", re.compile(r"\bunnecessary\b|\bminimi[sz]e\b", re.I)),
    ("VALIDATED_WITHOUT_ORACLE", re.compile(r"\bvalidat(?:e|ed|ion)\b", re.I)),
    ("REPRESENTATIVE_OR_WORST_CASE", re.compile(r"\brepresentative\b|\bworst.case\b", re.I)),
    ("FINAL_CONFIGURATION", re.compile(r"\bfinal\b|\bproduction.intent\b", re.I)),
    ("APPLICABILITY_DEPENDENT", re.compile(r"\bapplicable\b|\bapplicability\b|\btarget.market\b|\bmarket\b", re.I)),
    ("FRESHNESS_OR_ACCURACY", re.compile(r"\bstale\b|\bfresh\b|\baccurac(?:y|ate)\b|\bprecision\b", re.I)),
    ("CRITICAL_OR_ESSENTIAL", re.compile(r"\bcritical\b|\bessential\b", re.I)),
    ("DEFINED_OR_DOCUMENTED", re.compile(r"\bdefin(?:e|ed|ition)\b|\bdocument(?:ed|ation)?\b", re.I)),
    ("PRIORITY_OR_FALLBACK", re.compile(r"\bpriority\b|\bfailure.behavior\b|\bfallback\b|\bfail.closed\b", re.I)),
]
CSV_FIELDS = [
    "requirement_id", "source_path", "source_line", "source_definition",
    "normative_force", "testability_class", "applicability_flags", "atomicity",
    "acceptance_criteria_state", "ambiguity_flags", "phase_routing",
    "referenced_candidate_phases", "direct_allocation_count",
    "inherited_allocation_count", "linked_allocation_ids", "suggested_reviewer_roles",
    "suggested_verification_in_source", "recommended_verification_route",
    "required_refinement_actions", "reviewer_disposition", "review_basis",
    "test_case_created", "implementation_or_verification_claimed",
]


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def git_blob_sha(text: str) -> str:
    raw = text.encode("utf-8")
    payload = b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw
    return hashlib.sha1(payload).hexdigest()


def unique(values: list[str]) -> list[str]:
    return list(dict.fromkeys(values))


def source_path_for(requirement_id: str) -> str:
    prefix, number_text = requirement_id.split("-", 1)
    number = int(number_text)
    if prefix == "HW":
        for first, last, path in HW_SOURCE_RANGES:
            if first <= number <= last:
                return path
        raise ValueError(f"No canonical HW source range for {requirement_id}")
    try:
        return PREFIX_SOURCES[prefix]
    except KeyError as exc:
        raise ValueError(f"No canonical source mapping for {requirement_id}") from exc


def extract_definition(requirement_id: str, source_path: str, source: str) -> tuple[int, str, str | None]:
    bullet = re.compile(r"^\s*-\s+\*\*" + re.escape(requirement_id) + r"\s*:?\*\*")
    table = re.compile(r"^\s*\|\s*" + re.escape(requirement_id) + r"\s*\|")
    for line_number, line in enumerate(source.splitlines(), start=1):
        if bullet.match(line) or table.match(line):
            parts = [part.strip() for part in line.split("|") if part.strip()]
            hint = parts[2] if line.strip().startswith("|") and len(parts) >= 3 else None
            return line_number, line.strip(), hint
    raise ValueError(f"Canonical definition not found for {requirement_id} in {source_path}")


def reviewer_roles(requirement_id: str) -> list[str]:
    prefix = requirement_id.split("-", 1)[0]
    return {
        "AUD": ["Audio/telephony subsystem owner", "Acoustic hardware owner", "QA/Product Safety"],
        "CAM": ["Camera subsystem owner", "Thermal/power owner", "QA"],
        "HW": ["Relevant hardware subsystem owner", "Product Quality", "QA/Product Safety"],
        "INTG": ["Platform integration owner", "Subsystem owners", "QA"],
        "LOC": ["Location/GNSS owner", "Telephony/operator integration", "Privacy/security owner"],
        "PROT": ["Prototype/gate owner", "Product Safety/Risk Authority", "QA"],
        "PWR": ["Power Manager/platform owner", "Battery/charger hardware owner", "Thermal owner", "QA"],
        "RAD": ["Radio/modem owner", "RF/regulatory specialist", "Operator integration", "QA"],
        "REL": ["Reliability/platform owner", "Relevant service owner", "QA"],
        "SAFE": ["Product Safety/Risk Authority", "Regulatory specialist", "Relevant subsystem owner", "QA"],
        "SEC": ["Security architecture owner", "Privacy owner", "Relevant subsystem owner", "QA"],
        "SRV": ["Owning system-service maintainer", "Relevant subsystem owner", "QA"],
    }.get(prefix, ["Requirement owner", "QA"])


def build_usage(allocations: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    usage: dict[str, dict[str, Any]] = {}
    for allocation in allocations:
        for requirement_id in allocation["direct_requirement_refs"]:
            item = usage.setdefault(requirement_id, {
                "direct": 0, "inherited": 0, "allocations": [], "phases": []
            })
            item["direct"] += 1
            item["allocations"].append(allocation["allocation_id"])
            item["phases"].append(allocation["candidate_phase"])
        for requirement_id in allocation["inherited_requirement_refs"]:
            item = usage.setdefault(requirement_id, {
                "direct": 0, "inherited": 0, "allocations": [], "phases": []
            })
            item["inherited"] += 1
            item["allocations"].append(allocation["allocation_id"])
            item["phases"].append(allocation["candidate_phase"])
    return usage


def assess_requirement(
    requirement_id: str,
    usage: dict[str, Any],
    sources: dict[str, str],
    source_shas: dict[str, str],
) -> dict[str, Any]:
    source_path = source_path_for(requirement_id)
    source_line, source_definition, verification_hint = extract_definition(
        requirement_id, source_path, sources[source_path]
    )
    text = source_definition

    if re.search(r"\bMUST NOT\b", text, re.I):
        normative_force = "MUST_NOT"
    elif re.search(r"\bMUST\b", text, re.I):
        normative_force = "MUST"
    elif re.search(r"\bSHALL NOT\b", text, re.I):
        normative_force = "SHALL_NOT"
    elif re.search(r"\bSHALL\b", text, re.I):
        normative_force = "SHALL"
    elif re.search(r"\bSHOULD NOT\b", text, re.I):
        normative_force = "SHOULD_NOT"
    elif re.search(r"\bSHOULD\b", text, re.I):
        normative_force = "SHOULD"
    elif re.search(r"\bMAY\b", text, re.I):
        normative_force = "MAY"
    else:
        normative_force = "UNSPECIFIED"

    applicability_flags: list[str] = []
    if re.search(r"\bif\b|\bwhere supported\b|\bif selected\b|\bwhen selected\b", text, re.I):
        applicability_flags.append("CONDITIONAL_SELECTION")
    if re.search(r"\btarget.market\b|\bmarket\b|\boperator\b|\bemergency.service\b|\bregional\b|\bjurisdiction\b", text, re.I):
        applicability_flags.append("MARKET_OR_OPERATOR")
    if re.search(r"\bselected\b|\bconfiguration\b|\bsku\b|\bfirmware\b|\baccessor(?:y|ies)\b|\bfinal enclosure\b", text, re.I):
        applicability_flags.append("CONFIGURATION_DEPENDENT")
    if re.search(r"\bsupplier\b|\bcell/pack\b|\bcomponent\b|\bpart\b|\brevision\b", text, re.I):
        applicability_flags.append("SUPPLIER_OR_PART_DEPENDENT")
    if re.search(r"\bwhere supported\b|\bplatform\b|\bhardware\b|\bdriver\b|\bprovider\b", text, re.I):
        applicability_flags.append("PLATFORM_CAPABILITY_DEPENDENT")

    commas = len(re.findall(",", text))
    conjunctions = len(re.findall(r"\band\b", text, re.I))
    repeated_obligations = len(re.findall(r"\b(?:MUST|SHALL)\b", text, re.I)) > 1
    composite = commas >= 2 or conjunctions >= 2 or (conjunctions >= 1 and repeated_obligations)
    process_evidence = bool(re.search(
        r"\b(?:document|assess|evaluat|review|consider|plan|record|traceab|evidence|declare|register|screen|maintain|select|certification)\w*\b",
        text, re.I
    ))
    explicit_test_route = bool(re.search(
        r"end.to.end|integration|interoperability|physical.device|lab(?:oratory)?|testing|test(?:ed|ing)?",
        text, re.I
    ))

    if applicability_flags:
        testability_class = "SCOPE_CLOSURE_REQUIRED"
    elif composite:
        testability_class = "DECOMPOSITION_REQUIRED"
    elif process_evidence and not explicit_test_route:
        testability_class = "INSPECTION_OR_AUDIT_EVIDENCE"
    else:
        testability_class = "BEHAVIORAL_OR_INTEGRATION_TEST_CANDIDATE"

    ambiguity_flags = [
        name for name, pattern in AMBIGUITY_RULES if pattern.search(text)
    ]
    if requirement_id in {"PWR-026", "PWR-027"}:
        acceptance_criteria_state = "PARTIAL_NUMERIC_RULE_EXPLICIT_LEGAL_APPLICABILITY_STILL_REQUIRED"
    elif re.search(
        r"\bIEC\b|\bISO\b|\bETSI\b|\bGSMA\b|\bstandard\b|\bsupplier limits\b|\bcomponent limits\b|\bregulatory framework\b",
        text, re.I
    ):
        acceptance_criteria_state = "EXTERNAL_SOURCE_MENTIONED_BUT_EXACT_CRITERIA_NOT_BOUND"
    else:
        acceptance_criteria_state = "NOT_DEFINED_IN_REQUIREMENT_TEXT"

    if verification_hint:
        verification_routes = [verification_hint]
    elif explicit_test_route:
        verification_routes = [
            "Integration, physical or laboratory verification appropriate to the stated outcome; source clause still lacks full preconditions and pass/fail criteria."
        ]
    elif process_evidence:
        verification_routes = [
            "Controlled document, analysis or compliance audit; define artifact fields, owner, review, approval and completeness rule."
        ]
    else:
        verification_routes = [
            "Behavioral or engineering test design; define stimuli, expected states, fault handling, acceptance criteria and retained evidence."
        ]

    phases = unique(usage["phases"])
    has_p1 = any("P1_CANDIDATE_BOARD_OR_LATER" in phase for phase in phases)
    has_p3 = any("P3_PRODUCTION_QUALIFICATION" in phase for phase in phases)
    if has_p1 and has_p3:
        phase_routing = "P1_AND_P3_REVIEW_DEPENDENCIES"
    elif has_p1:
        phase_routing = "P1_CANDIDATE_BOARD_OR_LATER"
    elif has_p3:
        phase_routing = "P3_PRODUCTION_QUALIFICATION"
    else:
        phase_routing = "PHASE_NOT_ROUTED"

    actions: list[str] = []
    if applicability_flags:
        actions.append("Close applicable market, operator, SKU, hardware, supplier and supported-capability decisions before freezing the verification target.")
    if composite:
        actions.append("Decompose the compound clause into atomic obligations and separate cases; preserve a parent requirement and trace each child back to it.")
    if process_evidence:
        actions.append("Define the controlled evidence artifact, mandatory contents, accountable author/reviewer/approver, revision, update trigger, retention and objective completeness rule.")
    if acceptance_criteria_state == "NOT_DEFINED_IN_REQUIREMENT_TEXT":
        actions.append("Derive pass/fail criteria from selected component/supplier limits, licensed current standards, market/operator rules or approved risk criteria; do not invent thresholds.")
    if acceptance_criteria_state == "EXTERNAL_SOURCE_MENTIONED_BUT_EXACT_CRITERIA_NOT_BOUND":
        actions.append("Bind the exact normative edition/clauses, supplier document revision, applicability rationale and test configuration; a generic standard reference is insufficient.")
    if ambiguity_flags:
        actions.append("Resolve ambiguous or unbounded wording for this use case: " + ", ".join(ambiguity_flags) + ".")
    if not process_evidence or explicit_test_route:
        actions.append("Specify preconditions, stimuli, expected outcome, abnormal/fault response, timing or retry bound where relevant, fallback and evidence record.")

    special_actions = {
        "SAFE-011": "Define the thermal-protection priority order, competing operating states, sensor/control failure behavior and independent protection boundary.",
        "AUD-025": "Define an approved per-market/operator scenario matrix; include supported emergency route, failure/fallback, freshness/audio criteria and approved lab/operator procedure.",
        "RAD-023": "Define an approved per-market/operator scenario matrix; include supported emergency route, failure/fallback, freshness/audio criteria and approved lab/operator procedure.",
        "LOC-014": "Define an approved per-market/operator scenario matrix; include supported emergency route, failure/fallback, freshness/audio criteria and approved lab/operator procedure.",
        "REL-008": "Define retry/error classes, bounded budgets and terminal states from service criticality and workload evidence; explicitly protect safety-path availability.",
        "REL-009": "Define retry/error classes, bounded budgets and terminal states from service criticality and workload evidence; explicitly protect safety-path availability.",
        "REL-010": "Define retry/error classes, bounded budgets and terminal states from service criticality and workload evidence; explicitly protect safety-path availability.",
        "REL-018": "Define retry/error classes, bounded budgets and terminal states from service criticality and workload evidence; explicitly protect safety-path availability.",
        "PROT-024": "Name the decision authority and define the risk vocabulary, evidence completeness rule and release-blocking workflow.",
        "SAFE-006": "Name the decision authority and define the risk vocabulary, evidence completeness rule and release-blocking workflow.",
        "SAFE-035": "Name the decision authority and define the risk vocabulary, evidence completeness rule and claim-approval workflow.",
        "PWR-021": "Define deterministic limit precedence, arbitration, measurement points and behavior when source/cable/charger/cell/thermal inputs are missing or contradictory.",
        "PWR-025": "Enumerate supported powered-off, suspend, recovery and OS-failure states and prove autonomous charging/protection behavior for each.",
        "HW-097": "Identify component temperature limits, measurement locations, tolerances, ambient/load matrix and the battery heat-transfer acceptance rationale.",
        "HW-099": "Select the actual ingress requirement/IP classification and post-service scope before testing the final enclosure.",
        "SAFE-004": "Approve the risk method and define hazard-log fields, misuse/fault/lifecycle coverage, verification strategy and approval rules.",
        "SAFE-005": "Approve the risk method and define hazard-log fields, misuse/fault/lifecycle coverage, verification strategy and approval rules.",
    }
    if requirement_id in special_actions:
        actions.append(special_actions[requirement_id])

    return {
        "requirement_id": requirement_id,
        "source_path": source_path,
        "source_line": source_line,
        "source_blob_sha": source_shas[source_path],
        "source_definition": source_definition,
        "suggested_verification_in_source": verification_hint,
        "normative_force": normative_force,
        "testability_class": testability_class,
        "applicability_flags": applicability_flags,
        "atomicity": "COMPOSITE_REQUIRES_DECOMPOSITION" if composite else "NO_COMPOSITE_FLAG_STATIC_SCREEN_ONLY",
        "acceptance_criteria_state": acceptance_criteria_state,
        "ambiguity_flags": ambiguity_flags,
        "phase_routing": phase_routing,
        "referenced_candidate_phases": phases,
        "direct_allocation_count": usage["direct"],
        "inherited_allocation_count": usage["inherited"],
        "linked_allocation_ids": unique(usage["allocations"]),
        "suggested_reviewer_roles": reviewer_roles(requirement_id),
        "recommended_verification_route": verification_routes,
        "required_refinement_actions": unique(actions),
        "reviewer_disposition": "REVIEW_REQUIRED_DOMAIN_OWNER_QA_PRODUCT_SAFETY",
        "review_basis": "STATIC_TEXT_SCREEN_NOT_QUALIFIED_HUMAN_APPROVAL",
        "test_case_created": False,
        "implementation_or_verification_claimed": False,
    }


def build_register() -> tuple[dict[str, Any], str]:
    allocation_register = read_json(ALLOCATION_PATH)
    allocations = allocation_register["allocations"]
    usage = build_usage(allocations)
    source_paths = sorted({source_path_for(requirement_id) for requirement_id in usage})
    sources = {
        path: (ROOT / path).read_text(encoding="utf-8")
        for path in source_paths
    }
    source_shas = {path: git_blob_sha(text) for path, text in sources.items()}
    findings = [
        assess_requirement(requirement_id, usage[requirement_id], sources, source_shas)
        for requirement_id in sorted(usage)
    ]

    by_class: dict[str, int] = {}
    for finding in findings:
        key = finding["testability_class"]
        by_class[key] = by_class.get(key, 0) + 1
    counts = {
        "unique_requirements": len(findings),
        "direct_allocation_reference_pairs": sum(item["direct_allocation_count"] for item in findings),
        "inherited_allocation_reference_pairs": sum(item["inherited_allocation_count"] for item in findings),
        "requirements_with_applicability_flags": sum(bool(item["applicability_flags"]) for item in findings),
        "composite_requirements_requiring_decomposition": sum(
            item["atomicity"] == "COMPOSITE_REQUIRES_DECOMPOSITION" for item in findings
        ),
        "requirements_without_acceptance_criteria_in_requirement_text": sum(
            item["acceptance_criteria_state"] == "NOT_DEFINED_IN_REQUIREMENT_TEXT" for item in findings
        ),
        "requirements_with_external_source_mention_but_unbound_criteria": sum(
            item["acceptance_criteria_state"] == "EXTERNAL_SOURCE_MENTIONED_BUT_EXACT_CRITERIA_NOT_BOUND"
            for item in findings
        ),
        "requirements_with_ambiguity_flags": sum(bool(item["ambiguity_flags"]) for item in findings),
        "by_testability_class": by_class,
    }

    document = {
        "schema_version": 1,
        "status": "PROPOSED_STATIC_SAFETY_REQUIREMENT_ADEQUACY_SCREEN_NOT_APPROVED",
        "prepared_on": "2026-12-31",
        "source_register": "SPEC/safety-control-allocation-and-verification-traceability.json",
        "source_specs": source_paths,
        "counts": counts,
        "methodology": {
            "nature": "Static text-level adequacy and verifiability screening. Classifications are triage flags, not approved judgments, complete verification specifications or certification findings.",
            "rubric": [
                "SCOPE_CLOSURE_REQUIRED: verification target is conditional on component selection, hardware capability, SKU, market, operator or other applicability decision.",
                "DECOMPOSITION_REQUIRED: one requirement combines multiple conditions, domains or behaviors that should have separate verifiable obligations/scenarios.",
                "INSPECTION_OR_AUDIT_EVIDENCE: primary evidence is a controlled document, assessment, declaration, traceability record or governance decision; it is not a runtime test by itself.",
                "BEHAVIORAL_OR_INTEGRATION_TEST_CANDIDATE: the clause suggests a product behavior, but stimuli, expected outcomes, failure response and pass/fail criteria still need definition.",
            ],
            "dimensions": [
                "Normative force", "Applicability/configuration dependencies", "Atomicity/decomposition",
                "Evidence route", "Acceptance-criteria source", "Ambiguous or unbounded terms",
                "Allocation provenance",
            ],
            "source_of_truth": "Exact source requirement definitions and line references are copied from the canonical SPEC document for each ID. Direct/inherited usage counts and linked allocation IDs come from the safety allocation register.",
            "phase_note": "P1/P3 routing is derived from linked candidate allocations; mixed parent-hazard phase strings are retained and reported as multi-phase, not collapsed.",
            "no_inference": "A hazard link, candidate control, source verification hint or standard name does not prove the requirement is adequate, implemented, tested or passed.",
            "numerical_policy": "No acceptance thresholds are added. PWR-026 and PWR-027 preserve only the source-stated 80%/95% values; legal applicability and the exact source interpretation remain separate review items.",
        },
        "findings": findings,
        "decision_boundary": {
            "g0": "BLOCKED",
            "adr_0031": "PROPOSED",
            "p0": "NOT_STARTED",
            "no_requirement_text_changed": True,
            "no_acceptance_thresholds_invented": True,
            "no_test_cases_created": True,
            "no_implementation_or_verification_claimed": True,
            "no_human_approval_claimed": True,
        },
        "required_human_decisions": [
            "Review the static screening rubric and every requirement flag with qualified Product Safety/Risk, subsystem and QA owners; correct keyword-level classifications where context requires.",
            "Close the target hardware, battery, charger, modem/radio SKU, accessories, manufacturing/repair model, launch markets and operator assumptions before configuration-dependent criteria are approved.",
            "Approve the risk method, severity/likelihood vocabulary, residual-risk authority and release-blocking definitions before treating words such as critical, safe or unacceptable as objective gates.",
            "Decompose composite clauses and define evidence-completeness rules for process requirements.",
            "Approve sourced acceptance criteria only from selected component limits, licensed standards, market/operator rules and documented product risk decisions.",
            "Only after G0 and the relevant phase gate, convert approved requirements into controlled verification cases with exact configuration, preconditions, stimuli, outcomes, method, sample, uncertainty, evidence and reviewer.",
        ],
    }

    csv_stream = StringIO(newline="")
    writer = csv.DictWriter(csv_stream, fieldnames=CSV_FIELDS, lineterminator="\n")
    writer.writeheader()
    for finding in findings:
        writer.writerow({
            field: ";".join(str(value) for value in finding[field])
            if isinstance(finding.get(field), list)
            else json.dumps(finding[field], ensure_ascii=False, separators=(",", ":"))
            if isinstance(finding.get(field), dict)
            else finding.get(field, "")
            for field in CSV_FIELDS
        })
    return document, csv_stream.getvalue()


def validate(document: dict[str, Any], csv_text: str) -> None:
    allocation_register = read_json(ALLOCATION_PATH)
    referenced = {
        item
        for allocation in allocation_register["allocations"]
        for item in allocation["direct_requirement_refs"] + allocation["inherited_requirement_refs"]
    }
    findings = document["findings"]
    found = {item["requirement_id"] for item in findings}
    if found != referenced:
        raise ValueError(f"Requirement inventory mismatch; missing={sorted(referenced-found)}, extra={sorted(found-referenced)}")
    if len(found) != len(findings):
        raise ValueError("Duplicate requirement review rows.")
    if document["counts"]["unique_requirements"] != len(findings):
        raise ValueError("Unique requirement count mismatch.")
    if document["counts"]["direct_allocation_reference_pairs"] != sum(
        item["direct_requirement_count"] if "direct_requirement_count" in item else item["direct_allocation_count"]
        for item in findings
    ):
        raise ValueError("Direct allocation reference count mismatch.")
    if document["counts"]["inherited_allocation_reference_pairs"] != sum(
        item["inherited_allocation_count"] for item in findings
    ):
        raise ValueError("Inherited allocation reference count mismatch.")

    boundary = document["decision_boundary"]
    if boundary != {
        "g0": "BLOCKED", "adr_0031": "PROPOSED", "p0": "NOT_STARTED",
        "no_requirement_text_changed": True, "no_acceptance_thresholds_invented": True,
        "no_test_cases_created": True, "no_implementation_or_verification_claimed": True,
        "no_human_approval_claimed": True,
    }:
        raise ValueError("Project/evidence boundary changed.")
    for item in findings:
        if item["reviewer_disposition"] != "REVIEW_REQUIRED_DOMAIN_OWNER_QA_PRODUCT_SAFETY":
            raise ValueError(f"Unexpected reviewer state: {item['requirement_id']}")
        if item["test_case_created"] or item["implementation_or_verification_claimed"]:
            raise ValueError(f"Overstated verification state: {item['requirement_id']}")
        if not item["source_blob_sha"] or not item["source_line"] or not item["source_definition"]:
            raise ValueError(f"Missing source traceability: {item['requirement_id']}")
        if not item["required_refinement_actions"]:
            raise ValueError(f"Missing refinement action: {item['requirement_id']}")

    rows = list(csv.DictReader(StringIO(csv_text)))
    if len(rows) != len(findings):
        raise ValueError("CSV row count mismatch.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify committed JSON/CSV without rewriting")
    args = parser.parse_args()
    document, csv_text = build_register()
    validate(document, csv_text)
    json_text = json.dumps(document, ensure_ascii=False, indent=2) + "\n"
    if args.check:
        current_json = OUTPUT_JSON.read_text(encoding="utf-8")
        current_csv = OUTPUT_CSV.read_text(encoding="utf-8")
        if current_json != json_text:
            raise SystemExit("JSON review register is stale.")
        if current_csv != csv_text:
            raise SystemExit("CSV review view is stale.")
    else:
        OUTPUT_JSON.write_text(json_text, encoding="utf-8", newline="")
        OUTPUT_CSV.write_text(csv_text, encoding="utf-8", newline="")
    print(f"Validated {document['counts']['unique_requirements']} safety requirement reviews.")


if __name__ == "__main__":
    main()
