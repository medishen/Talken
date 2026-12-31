# Safety Requirement Change Proposals — Priority Hazard Packages

- Status: **DRAFT PROPOSALS — NOT APPROVED / NOT NORMATIVE**
- Prepared: 2026-12-31
- Source: [Safety Requirement Adequacy and Verifiability Review](safety-requirement-adequacy-and-verifiability-review.md)
- G0: **BLOCKED** · ADR-0031: **PROPOSED** · P0: **NOT STARTED**

## 1. Purpose

This package converts the highest-priority findings from the safety requirement adequacy review into reviewable child-requirement wording, acceptance-rule templates, candidate verification routes and evidence-artifact expectations.

The proposals are intentionally separate from canonical requirement text. Every child has a temporary `PROP-*` identifier; those identifiers are not product requirement IDs and must not be referenced as approved normative requirements. Existing canonical requirements remain unchanged.

The machine-readable source of truth is [safety-requirement-change-proposals.json](safety-requirement-change-proposals.json). The generated row view is [tests/safety-requirement-change-proposals.csv](../tests/safety-requirement-change-proposals.csv). Regeneration is performed by [tools/build_safety_requirement_change_proposals.py](../tools/build_safety_requirement_change_proposals.py).

## 2. Scope and inventory

The package contains 21 draft child requirements in eight review packages. It addresses four safety topics:

| Topic | Drafts | Parent requirement examples | Hazard/FTA links |
|---|---:|---|---|
| Independent battery protection, charge arbitration and mechanical integrity | 6 | SAFE-007/008, PWR-012/018/019/021/025, HW-090/091/092/093, INTG-024, REL-031 | H-BATTERY-MECH-001, H-BATTERY-SERVICE-001, XS-H-002/003/009, FTA-002 |
| Thermal envelope, combined loads, sensor/control integrity and enclosure paths | 6 | SAFE-008/010/011, PWR-013, CAM-018, HW-061/093/096/097, INTG-025, REL-031 | H-THERMAL-001, XS-H-001/003/009, FTA-001 |
| Emergency-call audio | 5 | AUD-025, INTG-017/020, SRV-030 | H-EMERGENCY-AUDIO-001, XS-H-004/005, FTA-003 |
| Emergency caller-location | 4 | LOC-013/014, RAD-023, SRV-040/042/044, INTG-022 | H-EMERGENCY-LOCATION-001, XS-H-006/007, FTA-004/005 |

This is a focused first batch, not a complete safety requirement rewrite. The parent IDs and hazard references in the JSON record the proposal's source context; they do not imply that each parent already has an approved control or verified implementation.

## 3. What each proposal contains

For each temporary proposal ID, the register retains:
- exact parent requirement IDs and verbatim source definitions, including canonical source path, line and Git blob SHA;
- related subsystem hazards, cross-system hazards, fault trees and common-cause hypotheses;
- separately worded candidate child requirement text;
- acceptance-basis sources, an acceptance-rule template, and open configuration or market inputs;
- proposed verification route, expected evidence artifacts and role-based reviewers;
- explicit status fields showing no canonical requirement was created, no implementation exists and no verification has been performed.

## 4. Acceptance-criteria policy

Acceptance criteria are not frozen until the relevant configuration and applicability decisions are made.

**Battery and charging:** criteria must be bound to the selected cell/pack supplier limits, charger/PMIC/protection component documents, selected USB-C/Power Delivery implementation, controlled schematic and applicable current battery/product safety standards for the final SKU/market. The charge-arbitration proposal uses the existing requirement to respect the most restrictive applicable limit; invalid, missing, stale or contradictory inputs may not increase the selected limit. The actual conservative fault response must be approved against the selected design.

**Thermal:** criteria must be bound to the selected cell, battery pack, SoC, modem/RF, camera/ISP, charger/PMIC, sensor and enclosure limits, with exact source revisions and measurement locations. Combined workload and ambient conditions must be approved from product use cases, supplier limits and applicable standards. No temperature threshold or safety margin is invented here.

**Emergency-call audio:** acceptance requires a per-market/operator test basis and the selected modem/firmware, host interface, codec, amplifier, transducers and acoustic enclosure. The metric, fixture and threshold for two-way intelligibility must come from the applicable operator, standard or approved product requirement. A call reported connected without usable two-way audio is a failure condition. Verification must use authorized test numbers, test networks and operator/lab procedures; unapproved live emergency calls are not a development test method.

**Emergency caller-location:** acceptance requires a per-market/operator basis for supported method, availability, latency, accuracy/uncertainty, freshness and fallback. Source, age, validity, coordinate frame and uncertainty metadata must remain distinguishable. Numeric limits must come from the current applicable law, regulator/operator source and approved product requirement for each launch configuration; no universal cross-market threshold is assumed.

Generic references to a standard or supplier are not enough. Exact edition, clause, document revision, applicability rationale and test configuration must be recorded in the controlled source register before any value is accepted.

## 5. Review and change-control sequence

1. Subsystem owners review the technical decomposition and wording.
2. Product Safety/Risk and QA review hazard coverage, priority, failure behavior and acceptance-rule completeness.
3. Regulatory/operator reviewers establish the applicable current source documents and exact market/SKU scope where relevant.
4. Only approved wording is assigned canonical requirement IDs and merged into normative SPEC documents through normal change control; every child remains traceable to its parents.
5. After G0 and the applicable phase gate, detailed verification cases are registered with configuration identity, preconditions, stimuli, expected result, failure behavior, limits, method, sample, uncertainty, evidence and approvals.

## 6. Boundaries

- No canonical normative requirement was changed by this package.
- Temporary `PROP-*` IDs are proposal-local and must not be used as approved product requirements.
- No numeric safety threshold, margin, severity, likelihood, risk score or residual-risk acceptance was invented.
- No test-case ID was created and no test was executed.
- No product implementation, lab qualification, hardware verification, emergency-service certification or regulatory conformity claim is made.
- G0 remains BLOCKED; ADR-0031 remains PROPOSED; P0 remains NOT_STARTED.
