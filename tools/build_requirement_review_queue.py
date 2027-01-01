#!/usr/bin/env python3
"""Build a deterministic, planning-only requirement review priority queue."""
from __future__ import annotations
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "tests" / "traceability-gap-register.csv"
OUTPUT = ROOT / "tests" / "requirement-review-priority-queue.csv"

SIGNALS = {
    "SAFETY": ("battery", "thermal", "safety", "hazard", "regulat", "electrical", "charging", "emergency", "exposure", "sar", "emc", "ingress", "impact", "chemical", "flammable", "swelling", "puncture", "crush", "structural"),
    "SECURITY": ("security", "privacy", "secure", "boot", "rollback", "key", "crypt", "identity", "auth", "permission", "isolation", "sandbox", "credential", "provision", "debug", "trust", "attestation", "tamper", "signing", "redact"),
    "DATA": ("data", "storage", "flash", "integrity", "backup", "restore", "erasure", "journal", "durability", "corruption", "persistence"),
    "CONNECTIVITY": ("network", "radio", "rf", "modem", "sim", "cellular", "connectivity", "dns", "vpn", "wifi", "wi-fi", "gnss", "antenna", "bluetooth"),
    "POWER": ("power", "energy", "suspend", "resume", "low-power", "runtime-pm", "battery life"),
}
FLAG_NAMES = {
    "SAFETY": "SAFETY_REGULATORY_OR_PHYSICAL",
    "SECURITY": "SECURITY_PRIVACY_OR_TRUST",
    "DATA": "DATA_DURABILITY",
    "CONNECTIVITY": "CONNECTIVITY",
    "POWER": "POWER_PERFORMANCE",
}
PHASES = {
    "P0_HOST_QEMU_AFTER_G0": ("W1_P0_HOST_QEMU", "P0", "G0_APPROVAL_THEN_HOST_OR_QEMU_ENVIRONMENT"),
    "P0_QEMU_OR_COMPONENT_AFTER_G0": ("W1_P0_COMPONENT", "P0", "G0_APPROVAL_THEN_ISOLATED_COMPONENT_OR_QEMU_ENVIRONMENT"),
    "P0_QEMU_THEN_P2_DEVICE": ("W1_SOFTWARE_THEN_DEVICE", "P0", "G0_APPROVAL_THEN_P0_SOFTWARE_EVIDENCE_THEN_P2_DEVICE_CONFIRMATION"),
    "P1_CANDIDATE_BOARD_OR_LATER": ("W2_CANDIDATE_PLATFORM", "P1", "SELECTED_CANDIDATE_BOARD_BSP_OR_PHYSICAL_COMPONENT"),
    "P2_INTEGRATED_HANDSET": ("W3_INTEGRATED_HANDSET", "P2", "INTEGRATED_HANDSET_AND_CROSS_SUBSYSTEMS"),
    "P3_PRODUCTION_QUALIFICATION": ("W4_PRODUCTION_QUALIFICATION", "P3", "PRODUCTION_CONFIGURATION_AND_MARKET_EVIDENCE"),
}


def has_term(text: str, term: str) -> bool:
    if term in {"rf", "sar", "emc"}:
        return re.search(rf"(?<![a-z0-9]){term}(?![a-z0-9])", text, re.IGNORECASE) is not None
    return term in text.casefold()


def classify(row: dict[str, str]) -> dict[str, str]:
    # Exclude the domain label: categories can contain "security" without the
    # individual requirement having any security-related content.
    signal_text = " ".join((row["requirement_id"], row["requirement_definition"], row["source_section"]))
    signal_groups = [
        name for name, terms in SIGNALS.items()
        if any(has_term(signal_text, term) for term in terms)
    ]
    flags = [FLAG_NAMES[name] for name in signal_groups]

    phase = row["earliest_candidate_phase"]
    if phase not in PHASES:
        raise ValueError(f"unsupported candidate phase: {phase}")
    wave, base_priority, dependency = PHASES[phase]

    high = (
        len(signal_groups) >= 2
        or "SAFETY" in signal_groups
        or ("must" in row["requirement_definition"].casefold() and "SECURITY" in signal_groups)
    )
    tier = "H1_REVIEW_FIRST" if high else "H2_ELEVATED_REVIEW" if flags else "H3_STANDARD_REVIEW"
    priority = "P0-HIGH" if base_priority == "P0" and flags else base_priority
    rationale = (
        "Heuristic high-consequence signal found in requirement ID/text or source section; domain owner and QA must confirm actual consequence and evidence route."
        if high else
        "Heuristic specialist-domain signal found in requirement ID/text or source section; domain owner and QA must confirm applicability and dependencies."
        if flags else
        "No listed keyword signal found in requirement ID/text or source section; this is not evidence of low product risk."
    )
    return {
        **row,
        "review_wave": wave,
        "delivery_priority": priority,
        "risk_review_tier": tier,
        "risk_flags": ";".join(flags) if flags else "NONE_DETECTED",
        "dependency_class": dependency,
        "triage_rationale": rationale,
        "review_state": "UNREVIEWED_HEURISTIC",
    }


def build() -> list[dict[str, str]]:
    with SOURCE.open(encoding="utf-8-sig", newline="") as stream:
        source_rows = list(csv.DictReader(stream))
    if not source_rows:
        raise ValueError("source gap register is empty")
    source_ids = [row["requirement_id"] for row in source_rows]
    if len(source_ids) != len(set(source_ids)):
        raise ValueError("duplicate requirement IDs in source gap register")
    rows = [classify(row) for row in source_rows]
    order = {"H1_REVIEW_FIRST": 0, "H2_ELEVATED_REVIEW": 1, "H3_STANDARD_REVIEW": 2}
    rows.sort(key=lambda row: (order[row["risk_review_tier"]], row["review_wave"], row["requirement_id"]))
    ids = [row["requirement_id"] for row in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate requirement IDs in generated queue")
    return rows


def main() -> None:
    rows = build()
    with OUTPUT.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    counts: dict[str, int] = {}
    for row in rows:
        counts[row["risk_review_tier"]] = counts.get(row["risk_review_tier"], 0) + 1
    print(f"Wrote {len(rows)} rows: {counts}")


if __name__ == "__main__":
    main()
