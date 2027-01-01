# TALKEN Requirement Traceability Gap Analysis

- Status: **PROPOSED PLANNING REGISTER — not verification evidence**
- Prepared: 2027-01-01
- Canonical test-to-requirement mapping: [`tests/traceability.csv`](../tests/traceability.csv)
- Unmapped requirement inventory: [`tests/traceability-gap-register.csv`](../tests/traceability-gap-register.csv)
- Governing verification strategy: [SPEC/26](26-testing-strategy-quality-assurance-and-verification-engineering.md)
- Tracker: [#163 — validation and traceability](https://github.com/medishen/Talken/issues/163)

## 1. Purpose and state boundary

This document makes the current requirement-to-verification gap actionable. It inventories every canonical requirement definition that is not currently referenced by `tests/traceability.csv`, preserves its source path and source statement, and proposes an initial verification route for domain-owner review.

The gap register is **not** a test plan approved by domain owners, a test-case catalogue, a set of executed tests, or evidence that any requirement is implemented. Its suggested method, level, phase and owner role are heuristic triage fields. They must be confirmed or replaced by the accountable domain owner and Verification/QA before a real test case or analysis/inspection record is added to the canonical registry.

The canonical mapping remains `tests/traceability.csv`. Do not add placeholder test IDs or map an unmapped requirement merely to improve the coverage percentage.

## 2. Coverage snapshot

The repository validator currently recognizes 811 canonical requirement definitions. The canonical traceability registry maps 17 unique requirement IDs; therefore 794 remain unmapped.

| Measure | Count |
|---|---:|
| Canonical requirement definitions | 811 |
| Unique requirement IDs already mapped | 17 |
| Unmapped requirements in gap register | 794 |
| Duplicate IDs in gap register | 0 |
| Gap-register rows with actual test-case IDs | 0 |
| Gap-register rows claiming execution or pass | 0 |

The gap register was generated from the canonical parser syntax in `tools/validate_spec.py`, across SPEC/00–34, excluding local G0/OPN tracking labels. The 794 identifiers are the exact set difference between the 811 definitions and the 17 IDs in the canonical traceability CSV at this snapshot.

## 3. Initial domain grouping

These group labels are triage conveniences, not a reassignment of requirement ownership.

| Candidate review domain | Unmapped requirements |
|---|---:|
| Hardware/platform/security integration | 292 |
| Build/verification/reliability/lifecycle | 147 |
| Security/privacy/identity | 114 |
| UX/accessibility/localization | 84 |
| Software/system | 116 |
| Network/connectivity security | 41 |
| **Total** | **794** |

## 4. Candidate verification-method distribution

The values below count one heuristic candidate method per gap-register row. They are not approved verification choices and are not execution statistics.

| Candidate method | Rows |
|---|---:|
| Integration | 492 |
| Analysis | 216 |
| Inspection | 65 |
| Qualification | 8 |
| Contract | 8 |
| Integrated-handset test | 3 |
| Development-board test | 2 |
| **Total** | **794** |

The proposed test-level distribution is:

| Candidate test level | Rows |
|---|---:|
| Integration | 413 |
| Development-board | 218 |
| End-to-end | 72 |
| Static | 65 |
| QEMU | 7 |
| Qualification | 8 |
| Contract | 8 |
| Integrated-handset | 3 |
| **Total** | **794** |

A row may nominate a method and level that ultimately prove unsuitable. Hardware-dependent claims must stay on real target hardware or an approved lab path; software emulation is not a substitute for physical evidence.

## 5. Candidate phase routing

| Earliest candidate phase | Rows | Interpretation |
|---|---:|---|
| P0 host/QEMU after G0 | 263 | Software or architecture claims that may be exercised in a host/emulated environment after authorization. |
| P0 QEMU/component after G0 | 155 | Software security/network/service claims requiring an isolated integration or component environment after authorization. |
| P0 QEMU then P2 device | 84 | Initial software/user-workflow evidence may be emulated, but device interaction still needs handset validation. |
| P1 candidate board or later | 279 | A specific candidate board, BSP, firmware or physical subsystem is needed. |
| P2 integrated handset | 5 | End-to-end physical integration or handset-specific behavior is needed. |
| P3 production qualification | 8 | The claim requires production-intent configuration, applicable market assessment or approved qualification evidence. |
| **Total** | **794** | |

These are routing suggestions only. A requirement may need evidence at multiple levels. The final plan must identify the lowest valid level and every higher-level evidence dependency.

## 6. Gap-register row contract

Each row in `tests/traceability-gap-register.csv` carries:

- Requirement ID and canonical source file/section.
- Exact source requirement-definition line.
- Candidate domain, verification method and test level.
- Earliest candidate prototype phase and logical owner role to be assigned.
- The only permitted pre-G0 activity: document analysis, inspection and review.
- `UNMAPPED_PLANNING_ONLY` state and a note requiring owner/QA review.

The register intentionally has no test-case ID, execution status, result, evidence reference or named person. Those fields belong to the canonical registry and must not be fabricated.

## 7. Required workflow for each requirement

1. **Confirm applicability and ownership.** The subsystem owner identifies the accountable requirement owner and whether the requirement applies to the selected product/configuration. Do not treat the candidate owner role as a real assignment.
2. **Check testability.** Confirm that the requirement has one observable outcome, unambiguous conditions, and an acceptance criterion. If it is qualitative or incomplete, raise a requirement clarification/change rather than inventing a threshold.
3. **Review the candidate route.** Domain owner and QA accept or revise the method, test level, target, dependencies, fixtures and safe-abort constraints.
4. **Define the evidence unit.** Choose a test case, approved analysis, inspection record or demonstration record as appropriate. Give it a stable identifier and retain preconditions, expected results, configuration and evidence requirements.
5. **Register honestly.** Add a row to `tests/traceability.csv` only when that real test/analysis/inspection record exists. Use `planned` for a defined but not yet implemented/executed case; do not claim implementation or execution.
6. **Execute at the permitted gate.** Record exact build/board/firmware/fixture identity, result and evidence. Only a real observed pass may use `passed`; failed, blocked, inconclusive, waived and not-applicable dispositions require their own rationale and evidence.
7. **Review residual gaps.** Keep unowned, untestable, hardware-dependent and deferred requirements visible with a decision owner, rationale, dependency and review trigger.

## 8. Pre-G0 restrictions

Before G0 passes, this register permits planning and static review only. It does not authorize a Yocto product build, runnable product image, P0 implementation, QEMU product execution, hardware experiments or P0 qualification.

After formal G0 approval, software-focused P0 test work can be scheduled under #166 and its canonical child issues. Candidate-board, integrated-handset and qualification cases remain gated by the relevant later prototype entry criteria, safe procedures and exact hardware/market evidence.

## 9. Change control and audit

- Rebuild or update this register whenever the canonical requirement inventory or `tests/traceability.csv` changes.
- The register must remain exactly the set difference: all canonical IDs minus mapped IDs.
- Keep source requirement text and source path synchronized; a moved or changed requirement must update its row.
- A row leaves the gap register only when its requirement ID enters the canonical registry through a real test/analysis/inspection record, or when an approved disposition process is designed and recorded. Do not silently delete rows.
- The static test `tests/test_traceability_gap_register.py` enforces the set difference, row uniqueness, source traceability, vocabulary and planning-only boundary.

## 10. Normative references

- [SPEC/26 — Testing Strategy](26-testing-strategy-quality-assurance-and-verification-engineering.md)
- [SPEC/34 — Prototype Readiness and G0/P0 boundary](34-prototype-readiness-and-architecture-baseline.md)
- [TALKEN G0 Decision and Sign-off Pack](g0-decision-and-signoff-pack.md)
- [#163 — validation and traceability tracker](https://github.com/medishen/Talken/issues/163)
