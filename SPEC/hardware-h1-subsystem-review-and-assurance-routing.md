# TALKEN Hardware-Domain H1 Gap Review and Assurance Routing

- Status: **PROPOSED REVIEW ROUTING — not safety approval, security coverage, or platform qualification**
- Prepared: 2027-01-01
- H1 source: [corrected H1 security crosswalk](../tests/h1-security-review-crosswalk.csv)
- Detailed routing: [52-row hardware H1 review register](../tests/hardware-h1-control-gap-review.csv)
- Machine-readable summary: [hardware H1 subsystem review JSON](hardware-h1-subsystem-review.json)
- Tracker: [#171 — hardware H1 gap review](https://github.com/medishen/Talken/issues/171)
- Platform qualification: [SPEC/31](31-hardware-software-platform-integration-readiness.md)
- Product safety: [SPEC/32](32-product-safety-regulatory-and-compliance-readiness.md)

## 1. Corrected scope

The prior priority classifier incorrectly used the broad domain label as a risk-signal input. Since “Hardware/platform/security integration” contains the word “security”, it could promote otherwise ordinary hardware requirements to H1. The corrected generator excludes domain labels, uses requirement ID/text and source section only, separates safety, security, data, connectivity and power/performance signals, and treats RF as a word-boundary token.

The corrected queue contains 452 H1, 129 H2 and 211 H3 rows among 794 unmapped requirements. The rebuilt H1 crosswalk contains:

| Measure | Result |
|---|---:|
| H1 requirements | 452 |
| With explicit SCA matrix requirement reference | 266 |
| Without explicit SCA matrix reference | 186 |
| Explicit-reference rate | 58.8% |
| H1 hardware/platform/security integration domain | 147 |
| Hardware-domain H1 with explicit SCA reference | 95 |
| Hardware-domain H1 without explicit SCA reference | 52 |

This is a reference-presence measure, not a security-coverage or pass rate.

## 2. The 52 hardware-domain rows are not all security gaps

The 52 no-explicit-reference rows are routed by their requirement text and applicable assurance domain:

| Candidate review lane | Rows | Intent |
|---|---:|---|
| Security-control candidate review | 15 | Check whether existing logical security controls should explicitly reference the requirement. |
| Safety/regulatory/physical review | 23 | Route to hazard, battery, thermal, acoustic, mechanical, ingress, RF exposure, EMC or market conformity work. |
| Functional/platform integration review | 8 | Route to subsystem ownership, vendor capability, interface and platform qualification evidence. |
| Power/performance review | 2 | Route to radio/location power states, wakeup behavior and measured energy evidence. |
| Domain-owner/QA route selection required | 4 | Newly added RAD-025..RAD-028 rows remain without inferred SCA, SAFE, INTG, PWR or PERF references pending human review. |
| **Total** | **52** | |

Only the 15 security-control candidate rows contain suggested SCA control IDs. These suggestions do not change the Security Control Allocation Matrix. Domain owner and QA must decide whether to add a reference, revise/create a logical control, or use another assurance route. Conditional NFC, secure-element, SIM/eSIM and other optional capabilities remain conditional on product selection.

## 3. Phase dependency

| Candidate phase | Rows | Interpretation |
|---|---:|---|
| P1 candidate board or later | 47 | Candidate-board/BSP/physical-component evidence is needed after the relevant gate. |
| P3 production qualification | 5 | Production-intent market, regulatory, service or qualification evidence is needed. |

No row is promoted to an earlier phase. Board-dependent tests require a selected board and exact part/revision/BSP/firmware identity; P3 claims require production-intent configuration and applicable market scope. Host/QEMU evidence cannot prove RF, acoustic, battery, mechanical, thermal, ingress or physical safety behavior.

## 4. Assurance routing

- **Security-control candidate review:** privacy state, debug/capture interfaces, metadata, location service/provider trust, credentials, identifier redaction, eSIM/NFC provisioning, regional restriction enforcement and authenticated radio firmware updates against existing SCA controls.
- **Safety/regulatory/physical review:** SAFE requirements and safety case for battery containment/service, thermal paths, amplifier output, emergency-call feasibility, RF exposure/SAR, EMC, ingress, structural loads, material compatibility and market obligations.
- **Functional/platform integration review:** INTG requirements and subsystem specifications for telephony/audio ownership, repairability, mechanical coordination, modem/GNSS capabilities, antenna design and product feature selection.
- **Power/performance review:** PWR and PERF requirements for GNSS tracking, scan/discovery, wakeups, runtime-PM and repeatable current/energy measurements.

These are candidate routes. The row-level register contains suggested SAFE/INTG/PWR/PERF references and rationale for review. Four new RAD rows remain in DOMAIN_OWNER_QA_DISPOSITION_REQUIRED with no inferred references pending human route selection. No test cases or acceptance records are created.

## 5. Required human disposition

1. Confirm requirement applicability to selected product configuration and target market.
2. Confirm whether the suggested assurance route and normative references are appropriate.
3. For security candidates, confirm the proposed SCA relationship and enforcement point. Add matrix references only after explicit architecture/security review.
4. Define measurable acceptance criteria, evidence level, target, fixtures, safe-abort rules and later-phase dependencies.
5. Record an approved disposition: add an explicit control/assurance reference, split or clarify the requirement, or document why another assurance route is sufficient.
6. Do not infer implementation, safety approval, compliance, certification or verification from this register.

## 6. Pre-G0 boundary

Before G0, this work remains documentation review and backlog preparation. It authorizes no Yocto product build, runnable image, P0 implementation, QEMU product execution, hardware experiment, battery abuse test, RF exposure test, acoustic test, ingress test or qualification.

G0 remains BLOCKED, ADR-0031 remains PROPOSED and P0 remains NOT STARTED. Hardware selection, target markets and accountable domain reviewers remain open.

## 7. References

- [H1 security requirement review](h1-security-review-and-gap-review.md)
- [Security Control Allocation Matrix](security-control-allocation-and-verification-matrix.md)
- [SPEC/06 — Power Architecture](06-power-architecture.md)
- [SPEC/14 — Battery, Charging and Energy Storage](14-battery-charging-and-energy-storage-architecture.md)
- [SPEC/15 — Connectivity, Radio and RF](15-connectivity-radio-and-rf-architecture.md)
- [SPEC/16 — Audio and Acoustic](16-audio-and-acoustic-architecture.md)
- [SPEC/17 — Camera and Imaging](17-camera-and-imaging-architecture.md)
- [SPEC/18 — Location and Sensors](18-location-and-sensor-architecture.md)
- [SPEC/29 — Performance and Resource Budgets](29-performance-responsiveness-and-resource-budget-architecture.md)
- [SPEC/31 — Hardware/Software Platform Integration](31-hardware-software-platform-integration-readiness.md)
- [SPEC/32 — Product Safety and Regulatory Readiness](32-product-safety-regulatory-and-compliance-readiness.md)
