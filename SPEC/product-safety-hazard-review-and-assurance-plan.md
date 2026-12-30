# TALKEN Product Safety Hazard Review and Assurance Plan

- Status: **PROPOSED INITIAL HAZARD IDENTIFICATION — NOT ASSESSED OR APPROVED**
- Prepared: 2026-12-31
- Canonical safety framework: [SPEC/32 — Product Safety, Regulatory and Compliance Readiness](32-product-safety-regulatory-and-compliance-readiness.md)
- Battery: [SPEC/14](14-battery-charging-and-energy-storage-architecture.md)
- Mechanical: [SPEC/13](13-mechanical-and-industrial-design-architecture.md)
- Radio/RF: [SPEC/15](15-connectivity-radio-and-rf-architecture.md)
- Audio: [SPEC/16](16-audio-and-acoustic-architecture.md)
- Camera: [SPEC/17](17-camera-and-imaging-architecture.md)
- Location: [SPEC/18](18-location-and-sensor-architecture.md)
- Requirement-level register: [23-row CSV](../tests/product-safety-hazard-register.csv)
- Machine-readable hazard register: [JSON](product-safety-hazard-register.json)
- Canonical tracker: [Issue #160 — Build TALKEN product hazard log and safety verification case](https://github.com/medishen/Talken/issues/160)

## 1. Purpose and boundary

This document converts the 23 hardware-domain H1 requirements routed to `SAFETY_REGULATORY_PHYSICAL_REVIEW` into an initial, traceable set of hazard scenarios and candidate assurance activities. The purpose is to make foreseeable hazardous situations, initiating conditions, possible harms, existing architecture commitments, candidate safeguards, evidence needs and safe-state questions explicit before product design and verification planning.

This is **not** a complete system hazard analysis, approved hazard log, FMEA/FMECA, fault-tree analysis, legal applicability assessment, conformity assessment, certification, safety case or product approval. It covers the current 23-row source slice only. Further hazard discovery across software, charger/accessories, manufacturing, transport, service, field use and product lifecycle remains necessary.

The source register is a heuristic review route. Its presence does not establish that a requirement is applicable, that the hazard is complete, or that a control exists. Candidate safeguards below are proposals, not approved design decisions or implemented protections.

## 2. Snapshot

| Measure | Result |
|---|---:|
| Source requirements reviewed | 23 |
| Initial hazard scenarios | 12 |
| P1 candidate-board-or-later requirements | 19 |
| P3 production-qualification requirements | 4 |
| Severity assessed | 0 |
| Likelihood assessed | 0 |
| Residual risks accepted | 0 |

The source slice is complete against the 23 IDs in the hardware-H1 safety lane. One requirement may map to more than one hazard, and one hazard may be linked to multiple requirements.

## 3. Initial hazard scenarios

| Hazard ID | Scenario | Source requirements |
|---|---|---|
| H-BATTERY-MECH-001 | Cell/pack puncture, crush, compression, short or out-of-envelope mechanical condition | HW-062, HW-090, HW-091, HW-093 |
| H-BATTERY-SERVICE-001 | Battery removal/replacement or repair creates damage, incompatibility or unsafe post-repair condition | HW-092, HW-100 |
| H-THERMAL-001 | Internal component, cell or user-contact surface overheats under combined workload or failed controls | AUD-023, CAM-018, HW-061, HW-093, HW-096, HW-097 |
| H-ACOUSTIC-001 | Excessive/abrupt acoustic output or unsafe amplifier operation | AUD-023, HW-107 |
| H-EMERGENCY-AUDIO-001 | Emergency call connects but audio is unavailable or unintelligible | AUD-025 |
| H-EMERGENCY-LOCATION-001 | Emergency caller location is unavailable, stale or materially inaccurate | LOC-014, RAD-023 |
| H-MECHANICAL-001 | Impact, torsion, bending or structural deformation creates physical/electrical hazard | HW-098 |
| H-INGRESS-001 | Dust, moisture or contamination enters through enclosure, seals or acoustic openings | HW-099, HW-100, HW-107 |
| H-MATERIALS-001 | Material, coating, adhesive or supplier change creates safety/compatibility/compliance issue | HW-105 |
| H-RF-EXPOSURE-001 | Final antenna/radio/SKU configuration produces RF exposure requiring mitigation or blocks market release | HW-060, HW-123, RAD-017 |
| H-EMC-COEXISTENCE-001 | Emissions, immunity, ESD or radio coexistence disrupts the handset or nearby equipment | HW-123, RAD-017 |
| H-RADIO-REGULATORY-001 | Regional band, channel or transmit-power restrictions are not correctly enforced | HW-125, RAD-009 |

The JSON provides a compact machine-readable catalogue of hazard IDs, domains, titles, linked requirement IDs and review/risk states. The plan below defines the cross-cutting candidate assurance and evidence work; the detailed hazard hypotheses remain preliminary until reviewed against the selected product configuration.

## 4. Risk method and open risk ratings

Every row and hazard currently records:

- Severity: **UNASSESSED**
- Likelihood: **UNASSESSED**
- Residual risk: **UNASSESSED_NOT_ACCEPTED**
- Evidence: **DOCUMENTATION_ONLY_NO_VERIFICATION**

No RPN, detectability score, risk matrix position or residual-risk acceptance is inferred from the H1 priority classifier. H1 is a review-priority heuristic, not a safety severity rating.

A named, qualified Product Safety/Risk Authority must select and approve the risk method, rating scales, decision thresholds, risk-acceptance authority, review independence and escalation path. The work should use the methods appropriate to each domain: component/process FMEA or FMECA, misuse analysis, fault-tree analysis for selected top events, and system-level interaction analysis. Engineering judgement and explicit rationale remain necessary; a numeric score alone cannot authorize acceptance.

Unresolved unacceptable safety risk must block progression or release under SPEC/32 SAFE-006.

## 5. Existing architecture commitments versus candidate safeguards

The register deliberately separates two classes of information:

1. **Documented architecture safeguards** — statements already present in SPEC/32 and subsystem documents, for example independent battery protection, staged thermal mitigation, final-host RF assessment, market/operator-specific emergency validation and post-repair integrity. These are specification commitments, not proof of implementation or verification.
2. **Candidate additional safeguards** — proposals for human review, such as thermal sensor fault handling, controlled acoustic output, emergency-call fallback, quarantine criteria, fail-closed regional radio configuration and supplier-part traceability. These must be approved through the relevant architecture and safety decision process before becoming normative design requirements.

No candidate item automatically changes the canonical specifications or ADRs.

## 6. Verification and evidence plan

Verification must be planned against the selected product configuration, not an abstract handset. Each future test record must identify at least the exact board and revision, battery/pack and supplier part, enclosure/material revision, antenna/radio SKU, modem and firmware, operating system image, accessories, test environment, fixtures, calibration state, procedure revision, acceptance criteria, operator/market where relevant and evidence location.

Candidate evidence routes include:

- **Battery/electrical:** supplier-backed pack envelope, protection schematic and failure analysis, mechanical retention/tolerance analysis, and required abnormal-condition tests only in an approved battery-safety laboratory using controlled fixtures.
- **Thermal:** instrumented final-intent assembly under combined charging, radio, camera and compute workloads, representative ambient conditions and sensor/control fault cases.
- **Audio:** calibrated acoustic measurements, transient/fault cases, amplifier thermal behavior and emergency-call two-way intelligibility through approved test facilities.
- **Emergency services:** market/operator-specific caller-location and call-audio interoperability evidence using authorized test arrangements. Do not place unapproved live emergency calls.
- **Mechanical/ingress/service:** representative final assembly drop/impact/torsion and ingress methods, service-cycle demonstrations, seal replacement and post-repair checks.
- **Materials:** supplier declarations traceable to manufacturer, part number and revision, plus applicable compatibility testing and change-control records.
- **RF/EMC/radio regulation:** qualified final-host RF exposure/SAR, emissions/immunity/coexistence and regional spectrum/power testing for every supported market/SKU/radio combination.

Host-only, QEMU, desktop, simulator or documentation tests cannot prove battery, thermal, acoustic, mechanical, ingress, RF exposure, EMC or emergency-service behavior.

### Battery abuse safety

No improvised cell puncture, crush, short, overcharge or other destructive testing is authorized by this review. Any required destructive test must be justified by the applicable cell/pack standard and approved test plan, and performed by a qualified battery-safety laboratory using controlled fixtures.

## 7. Candidate standards and legal applicability

The source safety framework lists candidate references such as IEC 62368-1, IEC 62133-2, UN Manual of Tests and Criteria 38.3, IEC 60529 where an IP classification is intended, and relevant EN/ETSI radio, EMC and RF-exposure/SAR standards. These are **candidate references only**. The applicable jurisdiction, legal product classification, exact edition/amendments, harmonised citation status, transition dates, test method and conformity route must be checked by qualified specialists for each launch market and SKU.

Likewise, EU instruments in SPEC/32 are an initial applicability screen, not a determination that every provision applies. Product category, market date, manufacturer/economic-operator roles, radio configuration, battery/service strategy, accessories and relevant exemptions must be established before a legal conclusion. Do not convert a candidate reference into a compliance claim.

## 8. Human decisions required

1. Appoint a named Product Safety/Risk Authority and named subsystem hazard owners, or record an explicit approved UNSTAFFED risk disposition.
2. Select target markets, product SKUs, board/SoC, battery/charger, modem/radio/antenna, acoustic components, materials, accessories and service model.
3. Approve the risk methodology, severity/likelihood scales, residual-risk acceptance authority and independent review requirements.
4. Review all 12 hazard scenarios for completeness, applicability, foreseeable misuse, initiating events, safeguards, safe states and cross-subsystem interactions.
5. Resolve candidate safeguards into approved requirements/ADRs or document a reasoned alternative.
6. Convert approved verification plans into controlled test cases with exact acceptance criteria, facilities, fixtures, calibration and evidence retention.
7. Record residual-risk decisions and ensure unacceptable risk blocks progression/release.

No owner is assigned to an individual by this document. Role names are candidate accountability routes only.

## 9. Phase and G0 boundary

The 19 P1 rows require selected candidate-board/BSP/physical-component evidence after the applicable gate. The four P3 rows require production-intent configuration, applicable-market and qualification evidence. No row is moved earlier by this review.

Before G0, work remains documentation review, requirement analysis, hazard discovery, dependency preparation and backlog planning only. This document authorizes no Yocto product build, runnable image, P0 implementation, QEMU product execution, hardware experiment, battery abuse test, RF/SAR test, acoustic test, ingress/impact test or production qualification.

- G0: **BLOCKED**
- ADR-0031: **PROPOSED**
- P0: **NOT STARTED**

## 10. Regeneration and validation

Run:

```bash
python tools/build_product_safety_hazard_register.py
python -m unittest tests.test_product_safety_hazard_register
```

The builder reads the safety-lane rows from `tests/hardware-h1-control-gap-review.csv` and deterministically regenerates the CSV and JSON companions. The unit tests check source-set completeness, exact output reproducibility, hazard linkage, phase preservation and evidence/gate boundaries. These tests validate documentation and register structure only; they do not assess real-world risk or execute product verification.

## 11. Related work

- [Cross-System Hazard Review and Assurance Plan](cross-system-hazard-review-and-assurance-plan.md) — interaction extension linked to these subsystem-level parent scenarios.
- [Issue #160 — product hazard log and safety verification case](https://github.com/medishen/Talken/issues/160)
- [Hardware H1 assurance routing](hardware-h1-subsystem-review-and-assurance-routing.md)
- [SPEC/32 — Product Safety, Regulatory and Compliance Readiness](32-product-safety-regulatory-and-compliance-readiness.md)
- [SPEC/34 — Prototype Readiness and Architecture Baseline](34-prototype-readiness-and-architecture-baseline.md)
