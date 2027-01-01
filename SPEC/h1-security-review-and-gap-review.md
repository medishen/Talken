# TALKEN H1 Security Requirement Review and Explicit Control Crosswalk

- Status: **PROPOSED DOMAIN-REVIEW WORKING REGISTER — not security assurance evidence**
- Prepared: 2027-01-01
- Input queue: [requirement review priority queue](../tests/requirement-review-priority-queue.csv)
- Row-level crosswalk: [H1 security review crosswalk](../tests/h1-security-review-crosswalk.csv)
- Machine-readable summary: [h1-security-review-crosswalk.json](h1-security-review-crosswalk.json)
- Review tracker: [#170 — H1 security requirement/control mapping review](https://github.com/medishen/Talken/issues/170)
- Normative security requirements: [SPEC/07](07-security-architecture.md) and applicable domain specifications

## 1. Scope and result

This review takes the 454 requirements currently classified H1_REVIEW_FIRST by the corrected content-only triage queue and cross-references them against explicit requirement references in the 24-control Security Control Allocation Matrix. It joins only through declared requirement IDs/ranges in each control's requirements field. It does not infer mappings from similar wording.

| Measure | Result |
|---|---:|
| H1 requirements in scope | 454 |
| Requirements with an explicit SCA requirement reference | 268 |
| Requirements without an explicit SCA requirement reference | 186 |
| Explicit-reference rate | 59.0% |
| Linked logical controls | 24 / 24 |
| Linked threat scenarios | 20 / 20 |
| Linked planned verification scenarios | 41 / 41 |
| Linked data/control flows | 37 / 37 |
| Linked attack surfaces | 30 / 30 |

The 268 mapped requirements create 370 requirement-to-control links because some requirements are explicitly allocated to multiple controls. The 64.7% figure is only explicit-reference presence in this matrix; it is not a security coverage, implementation or verification percentage.

## 2. Domain breakdown

| Review domain | H1 total | Explicit control reference | No explicit reference |
|---|---:|---:|---:|
| Hardware/platform/security integration | 149 | 97 | 52 |
| Build/verification/reliability/lifecycle | 85 | 61 | 24 |
| Security/privacy/identity | 106 | 73 | 33 |
| Software/system | 53 | 10 | 43 |
| Network/connectivity security | 31 | 27 | 4 |
| UX/accessibility/localization | 30 | 0 | 30 |
| **Total** | **454** | **268** | **186** |

Zero explicit mappings in a domain means only that the current SCA matrix does not list those requirement IDs in a control requirement field. It is not proof that no security relevance exists. In particular, UX/accessibility and non-security software/hardware requirements may need other assurance structures as well as security-control references.

## 3. Meaning of an explicit mapping

For each requirement, the CSV shows exact matching control IDs/names, the threat scenarios associated with those controls, their qualitative model severity labels, related planned verification-case IDs, logical data-flow and attack-surface IDs, and the control-owner roles and state fields.

An explicit requirement reference means that the matrix currently claims a logical allocation relationship. It does not prove that a requirement is fully addressed, that the allocation is the right one, or that the control is implemented/enforced. All 24 matrix controls remain NOT_IMPLEMENTED, NOT_RUN and AWAITING_FORMAL_REVIEW. All linked runtime/target verification scenarios remain PLANNED_NOT_EXECUTED.

## 4. The 186 no-explicit-reference items

These rows are deliberately not mapped through keyword similarity. Each is assigned CONTROL_MAPPING_GAP_REVIEW_REQUIRED. The accountable domain owner and QA reviewer must decide whether:

1. an existing control should explicitly include the requirement (with a justified requirement range or exact ID);
2. a separate logical security control or a different assurance mechanism is required; or
3. the requirement has no security-control relationship, with a short rationale and a link to the correct safety, functional, accessibility, reliability or quality assurance mechanism.

The review should check requirement ownership, applicability, intended market/hardware scope, threats/hazards, failure consequence, interfaces, acceptance criteria and evidence level. A requirement should not be force-fitted into a security control merely because it was triaged H1.

## 5. Hardware-domain gap review

The corrected crosswalk leaves 52 hardware/platform/security-domain H1 rows without an explicit SCA matrix reference. The companion [Hardware-Domain H1 Gap Review and Assurance Routing](hardware-h1-subsystem-review-and-assurance-routing.md) breaks them into 15 security-control candidate reviews, 23 safety/regulatory/physical reviews, 8 functional-platform-integration reviews, 2 power/performance reviews and 4 rows awaiting domain-owner/QA route selection. The 15 candidate SCA relationships are proposals only; the remaining requirements route to the appropriate SAFE/INTG/PWR/PERF assurance structure. This avoids treating every hardware gap as a cybersecurity defect.

## 6. Priority for the next human review pass

- First, review the 52 hardware/platform/security integration gaps. Separate genuine security-boundary and hardware-trust gaps from requirements that belong to electrical safety, RF compliance, power, mechanical, camera/audio or other subsystem assurance.
- Second, review the 43 software/system gaps and 30 UX/accessibility/localization gaps. Decide which require explicit privacy/security controls and which need functional/accessibility acceptance criteria instead.
- Third, resolve the 24 build/reliability/lifecycle and 33 identity gaps, ensuring provisioning, updates, restore, erasure and ownership-transfer requirements have clear control/evidence ownership.
- The network/connectivity-security domain has 31 H1 rows: 27 have explicit SCA references and 4 remain without an explicit reference; review each control's scope and test cases.

This is a recommended review sequence based on the size of the unreferenced groups, not a severity ranking or assignment of staff.

## 7. Governance and evidence boundaries

The crosswalk is regenerated by tools/build_h1_security_review_crosswalk.py from the current priority queue, control matrix, threat model and data-flow map. Tests verify exact H1 set preservation, explicit-only mapping, reference integrity, deterministic generation and unchanged control states.

Before G0, permitted work remains documentation review, architecture analysis, backlog/dependency preparation and static consistency checking only. This artifact does not authorize a product Yocto build, runnable image, P0 implementation, QEMU product execution, hardware experiments or qualification.

G0 remains BLOCKED; ADR-0031 remains PROPOSED; P0 remains NOT_STARTED. No Product Owner approval, architecture authority appointment, maintainer assignment, risk acceptance, control implementation, runtime enforcement or independent security assessment is created by this review.

## 8. References

- [System-wide Security Threat Model](system-security-threat-model.md)
- [System Data-Flow and Attack-Surface Map](system-data-flow-and-attack-surface-map.md)
- [Security Control Allocation and Verification Matrix](security-control-allocation-and-verification-matrix.md)
- [Security Implementation Roadmap](security-implementation-roadmap.md)
- [Requirement Traceability Gap Analysis](requirement-traceability-gap-analysis.md)
- [Requirement Review Priority and Dependency Queue](requirement-review-priority-and-dependency-queue.md)
- [Hardware-Domain H1 Gap Review and Assurance Routing](hardware-h1-subsystem-review-and-assurance-routing.md)
- [Hardware-Domain H1 Gap Review and Assurance Routing](hardware-h1-subsystem-review-and-assurance-routing.md)
- [tests/README.md](../tests/README.md)