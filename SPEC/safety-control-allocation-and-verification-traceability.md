# Safety Control Allocation and Verification Traceability

- Status: **PROPOSED — REVIEW REQUIRED**
- Prepared: 2026-12-31
- Scope: documentation-only allocation of candidate safety objectives and verification evidence routes
- Governing boundary: G0 **BLOCKED**, ADR-0031 **PROPOSED**, P0 **NOT STARTED**

## 1. Purpose

This register connects the preliminary subsystem hazard log, cross-system interaction hazards, common-cause hypotheses and qualitative fault trees to candidate safety-control objectives, role-based owners, evidence types and phase-gated verification routes. It is a planning and traceability artifact, not an approved safety case, implemented control set, verification report or compliance declaration.

The canonical record is [safety-control-allocation-and-verification-traceability.json](safety-control-allocation-and-verification-traceability.json). The generated allocation view is [tests/safety-control-allocation-traceability.csv](../tests/safety-control-allocation-traceability.csv); it is built by [tools/build_safety_control_allocation_traceability.py](../tools/build_safety_control_allocation_traceability.py).

## 2. Allocation inventory

| Source class | Records |
|---|---:|
| Subsystem hazard allocations | 12 |
| Cross-system hazard allocations | 12 |
| Common-cause hypothesis allocations | 9 |
| Fault-tree top-event allocations | 7 |
| **Total allocation records** | **40** |
| Direct requirement-reference pairs | 254 |
| Inherited requirement-reference pairs (CCF only) | 110 |
| FTA event/node links | 57 |

These are inventory and reference counts only. They do not measure control coverage, implementation, effectiveness, risk reduction or assurance completeness.

## 3. Traceability rules

1. Subsystem hazard requirement IDs are copied only from the subsystem hazard register.
2. Cross-system requirement references are copied only from the cross-system register.
3. Fault-tree requirement references are copied only from each fault-tree record.
4. CCF hypotheses have no direct requirement allocation. The register lists inherited references as the union of the linked subsystem hazards, clearly marked as inherited. No cross-system or FTA requirements are inferred into CCF records.
5. A requirement reference does not prove that it specifies a complete control, is testable, or is satisfied. The linked source requirement must be reviewed for exact meaning and allocation.
6. Candidate control objectives and barrier positions are proposals. They create no new normative requirement IDs and do not amend the security-control matrix.
7. The separate security-control allocation matrix is not automatically credited as a safety control. Any safety credit requires hazard-specific analysis and explicit approval.

## 4. Control and verification state model

Every allocation is currently:

- Allocation: `CANDIDATE_PROPOSAL`
- Implementation: `NOT_IMPLEMENTED`
- Verification: `NOT_VERIFIED`
- Approval: `REVIEW_REQUIRED`
- Acceptance criteria: `NOT_DEFINED_PENDING_SELECTED_CONFIGURATION_AND_QUALIFIED_REVIEW`

A candidate owner is a role, not an appointed person. No one is assigned by this artifact. No test case IDs have been created, because a proposed evidence route is not yet a controlled verification case.

## 5. Phase-gated evidence

### Before G0

Allowed work is limited to document inspection, requirement and source consistency checks, architecture/dependency reviews, qualitative analysis and preparation of candidate test plans. Do not run a product build, product image, QEMU product execution, runtime test, hardware experiment, laboratory qualification or production test.

### After G0 and the relevant phase gate

Only proceed under an approved plan tied to exact board, battery, charger, modem, antenna, enclosure, firmware, software, SKU and market configuration. Where relevant, use qualified laboratories, calibrated equipment, controlled fixtures, defined samples, uncertainty handling, traceable results and retained reports. P3 radio/configuration and manufacturing allocations remain production-qualification work, not early prototype evidence.

## 6. Acceptance criteria

No numerical thresholds are set here. Criteria must be obtained from the selected component and supplier limits, exact normative requirements, licensed current standards and applicable market/operator rules. A qualified reviewer must document the rationale, method, configuration, acceptance authority and evidence retention. The target market and hardware remain open, so regulatory applicability and final limits cannot be closed in this register.

## 7. Review priorities and decisions

Review first the independent battery/charger protection boundary, combined-load thermal control, emergency-call two-way audio, emergency caller-location freshness/trusted path, radio/SKU/market compatibility, update/rollback compatibility and production configuration integrity. Review CCF links against actual schematics, power/reset trees, buses, sensors, firmware and supplier dependencies. These are review priorities, not assigned risk scores.

Required human decisions are recorded in the canonical JSON. They include appointment of a Product Safety/Risk Authority, approval of candidate objectives, selection of target configuration and market, risk-method approval, acceptance criteria, and later authorization of controlled verification cases.

## 8. Explicit limitations

- Hazard severity, likelihood and residual risk remain unassessed and unaccepted.
- CCF records remain unconfirmed hypotheses; no independence or quantitative common-cause claim is made.
- Fault trees remain qualitative; no probabilities, minimal cut sets, SIL/ASIL or quantitative risk reduction is claimed.
- Candidate safeguards are not implemented or verified.
- No numeric limits or legal applicability conclusions are invented.
- This register does not authorize battery abuse testing or any pre-G0 runtime/hardware work.
- G0 remains BLOCKED; ADR-0031 remains PROPOSED; P0 remains NOT STARTED.

## 9. Sources

- [Product safety hazard register](product-safety-hazard-register.json)
- [Cross-system hazard register](cross-system-hazard-register.json)
- [Common-cause and fault-tree register](common-cause-and-fault-tree-register.json)
- [Hardware H1 control-gap review](../tests/hardware-h1-control-gap-review.csv)
- [SPEC/32 — Product Safety, Regulatory and Compliance Readiness](32-product-safety-regulatory-and-compliance-readiness.md)
- [Issue #160 — Product hazard log and safety verification case](https://github.com/medishen/Talken/issues/160)
