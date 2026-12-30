# TALKEN Common-Cause Failure Analysis and Qualitative Fault-Tree Review

- Status: **PROPOSED CCF/FTA — NOT ASSESSED OR APPROVED**
- Prepared: 2026-12-31
- Parent subsystem hazard register: [product-safety-hazard-register.json](product-safety-hazard-register.json)
- Parent interaction register: [cross-system-hazard-register.json](cross-system-hazard-register.json)
- Canonical CCF/FTA model: [common-cause-and-fault-tree-register.json](common-cause-and-fault-tree-register.json)
- CCF table: [common-cause-failure-register.csv](../tests/common-cause-failure-register.csv)
- FTA node table: [fault-tree-node-register.csv](../tests/fault-tree-node-register.csv)
- Builder: [build_ccf_fta_register.py](../tools/build_ccf_fta_register.py)
- Tests: [test_ccf_fta_register.py](../tests/test_ccf_fta_register.py)
- Reliability/dependency tracker: [Issue #151](https://github.com/medishen/Talken/issues/151)
- Product hazard tracker: [Issue #160](https://github.com/medishen/Talken/issues/160)

## 1. Purpose and scope

The preceding reviews identified subsystem-level hazards and cross-system interactions. This stage asks two further questions:

1. **Common-cause failure (CCF):** can one shared resource, design assumption, environment, supplier, configuration authority or verification process defeat multiple functions or protections together?
2. **Fault-tree analysis (FTA):** what combinations of initiating events and failed barriers could produce a defined top event?

The analysis is qualitative and based only on the current architecture/specification. Hardware selection, schematics, power/reset/clock trees, supplier data, failure-rate data, manufacturing process flow and measured fault behavior are not available. Every CCF entry is therefore an **unconfirmed common-cause hypothesis**, not a finding that a dependency actually exists.

This is not a complete system safety analysis, approved FTA, FMEA/FMECA, quantitative reliability model, failure-rate prediction, regulatory assessment or safety case.

## 2. Snapshot

| Measure | Result |
|---|---:|
| Common-cause hypotheses | 9 |
| Qualitative fault trees | 7 |
| Fault-tree nodes | 57 |
| Distinct linked subsystem hazard IDs | 11 |
| Quantitative probabilities / CCF factors assigned | 0 |
| Independence assumptions accepted | 0 |

All risk states remain **UNASSESSED_NOT_ACCEPTED**. All evidence states remain **DOCUMENTATION_ONLY_NO_VERIFICATION**.

## 3. Common-cause register

| ID | Candidate shared cause | Functions potentially affected |
|---|---|---|
| CCF-001 | Shared power, ground, PMIC, regulator or brownout domain | Host, modem, audio, GNSS/sensors, storage, charger |
| CCF-002 | Shared thermal sensor supply, ADC/reference, acquisition, calibration or driver | Battery, board, SoC, enclosure thermal policy |
| CCF-003 | Shared host OS, kernel, IPC, systemd or Power Manager failure | Telephony, audio, camera, location, power policy |
| CCF-004 | Shared modem, timing, audio interface, bus, reset or vendor firmware boundary | Call control, emergency audio, location, RF |
| CCF-005 | Shared release manifest, signing, compatibility or rollback process | OS, modem firmware, radio policy, thermal/power configuration |
| CCF-006 | Shared mechanical assembly, material, adhesive, seal or repair change | Battery, thermal, ingress, RF, audio, sensors |
| CCF-007 | Shared factory database, calibration station, golden manifest or test oracle | Provisioning, part identity, calibration, market/SKU evidence |
| CCF-008 | Shared supplier, firmware dependency, manufacturing site or lifecycle decision | PMIC, battery, modem/radio, SoC/BSP, camera/audio |
| CCF-009 | Common external stressor or combined operating condition | Thermal, battery, RF, power, user-contact exposure |

The full JSON records each hypothesis' propagation path, parent hazards, candidate barriers, independence questions, review role, verification route and open scope.

### 3.1 CCF review rules

- Separate processes are not automatically independent. A daemon and its client may share the same kernel, power rail, configuration, firmware or system bus.
- Two sensors are not automatically redundant. They may share supply, ADC reference, bus, calibration, driver or physical placement.
- A hardware protection IC is not automatically independent until its supply, sense path, actuator, configuration and failure behavior are reviewed.
- A second verification station is not an independent check if it consumes the same incorrect golden manifest or calibration record as the programming station.
- Separate module approvals do not establish that the final handset is safe when antenna, enclosure, power, software and accessories interact.
- One physical or supplier change can invalidate several subsystem evidence sets at once.

For every proposed independent barrier, review the complete chain: **sensing → decision → actuation → power/source → configuration → verification**. Shared elements must be disclosed rather than hidden behind subsystem boundaries.

## 4. Qualitative fault-tree catalogue

FTA gates describe logical combinations. In this register, a gate applies to the immediate children of that node: an AND gate requires all child events; an OR gate requires one or more. A basic event has no child nodes.

| Tree | Top event | Root logic | Parent hazards |
|---|---|---|---|
| FTA-001 | Device continues beyond approved thermal envelope | AND: thermal stress AND ineffective mitigation | Thermal, battery |
| FTA-002 | Charging outside cell/pack envelope while host OS unavailable | AND: external input AND unsafe profile path AND ineffective autonomous protection | Battery, thermal |
| FTA-003 | Emergency call appears connected without reliable two-way audio | AND: call connected AND audio-direction failure AND no validated fallback | Emergency audio, acoustic |
| FTA-004 | Required emergency caller-location is unavailable, wrong or stale | OR: blocked trusted path, stale accepted, primary-plus-fallback failure, or market mismatch | Emergency location |
| FTA-005 | Radio transmits outside exact SKU/market authorization | AND: invalid radio configuration AND failure to block it | Radio regulation, RF, EMC |
| FTA-006 | Update/rollback activates mixed safety-critical software/firmware | AND: version skew AND failed compatibility/activation gate | Thermal, radio regulation, emergency audio |
| FTA-007 | Shipped unit differs from the configuration covered by its evidence | AND: actual configuration mismatch AND release/verification detection failure | Battery, thermal, RF, EMC, radio, materials |

The machine-readable tree stores all 57 nodes with unique node IDs, node type, AND/OR gate, parent node, event description, parent hazard IDs, related CCF IDs, requirement references and candidate evidence phase.

### 4.1 FTA-001 — Thermal protection

The top event requires both excessive thermal stress and ineffective protection. Stress contributors include combined charging/radio/camera/compute workload, external conditions and changed thermal interfaces. Mitigation failure contributors include missing or misleading sensor data, unavailable control path, failed actuation/protection or a configuration that no longer matches the hardware.

The tree does not assert that every listed barrier exists or that the barriers are independent. In particular, the host thermal policy and independent cell/pack protection protect different boundaries and must not be conflated.

### 4.2 FTA-002 — Host-independent charging safety

The top event requires external energy to be present, a charge profile or input constraint to become unsafe, and the autonomous charger/pack protection boundary to fail to constrain it. The tree deliberately distinguishes USB-PD source negotiation from chemistry-specific cell charging.

The key question is whether safe charging and fault shutdown remain valid when Linux, userspace, the Power Manager or normal telemetry is unavailable. This must be demonstrated on the selected charger/PMIC/pack architecture, not inferred from a desktop or QEMU test.

### 4.3 FTA-003 — Emergency two-way audio

A modem/network call-control state is not equivalent to usable audio. The top event combines connected call state, loss of at least one audio direction, and failure to restore a validated fallback. Uplink and downlink have different component paths; a headset or media-service fallback is valid only if it is explicitly supported and verified for emergency calls.

Validation requires approved test arrangements with the selected modem/operator and audio path. No casual live emergency calls are authorized.

### 4.4 FTA-004 — Emergency caller-location

The tree separates four mechanisms: ordinary permission/lifecycle coupling, accepting stale data, primary-source loss without a working fallback, and market/operator configuration mismatch. The tree does not imply that a network-derived fallback is available in every market.

Call establishment must remain distinct from location availability. A location failure must not be hidden by fabricating precision or reusing an old coordinate as current.

### 4.5 FTA-005 — Regional radio authorization

The top event requires an invalid band/channel/power or simultaneous-transmit configuration to be active and the compatibility/regulatory control to fail to block it. Invalid configuration can originate from wrong SKU provisioning, firmware/rollback drift or stale regulatory data. The tree intentionally includes a fail-closed barrier rather than assuming a UI country selector is authoritative.

### 4.6 FTA-006 — Update and rollback consistency

The tree separates creation of version skew from acceptance/activation of that skew. A/B OS slots do not automatically roll back independently updated modem firmware, mutable configuration, calibration or persistent schema. Authentic individual artifacts may still form an incompatible system.

The release compatibility manifest and post-boot health gate must bind the exact safety-relevant components. Rollback must preserve anti-rollback and data compatibility.

### 4.7 FTA-007 — Manufacturing evidence mismatch

The top event combines a production-unit mismatch with failure to detect it before release. A shared factory database or golden manifest is a common-cause concern: programming and final test can agree with each other while both are wrong. Verification must bind actual part identity, firmware, calibration and market profile to each serialized unit and to the evidence that covers it.

## 5. Quantitative limits and minimal cut sets

No probabilities, failure rates, common-cause beta factors, diagnostic coverage, SIL/ASIL claims, risk priority numbers or residual-risk scores are assigned. No minimal cut set is approved.

A Boolean path can be syntactically identified from the current gates, but it is not automatically a valid minimal cut set. Establishing one requires a reviewed event boundary, complete tree, valid basic-event definitions, justified dependencies and independence/common-cause assumptions. The current model is not sufficient for quantitative reliability prediction or design certification.

A future quantitative FTA may be justified only when:
- actual components and architecture are selected;
- event definitions and operating mission profiles are agreed;
- supplier and field failure data are suitable and traceable;
- dependent failures and common-cause groups are explicitly modeled;
- uncertainty, test coverage and data limitations are documented;
- the method and acceptance authority are approved by the Product Safety/Risk Authority.

## 6. Required architecture evidence to resolve the hypotheses

| Evidence source | Questions to resolve |
|---|---|
| Power/reset/clock schematics | Shared rails, ground returns, references, resets, brownout propagation, independent protection supply |
| Thermal/sensor design | Sensor location, supply/reference, ADC/bus, calibration, driver, watchdog and safe response to missing/stale data |
| Service/process topology | Common kernel, IPC, process, systemd, Power Manager and policy dependencies |
| Modem/audio/GNSS integration | Shared bus/clock/reset/power/firmware; audio fallback independence; emergency location transport |
| Build/release/update architecture | Signed version compatibility, per-SKU binding, firmware rollback, configuration provenance and post-boot health checks |
| Mechanical/BOM/service records | Shared enclosure, adhesive, seal, thermal interface, antenna and calibration changes |
| Factory and test records | Independent source of truth, serial-level part verification, golden data change approval, calibration traceability |
| Supplier lifecycle evidence | Shared supplier/site/firmware dependencies, EOL, defect notification, security updates and affected-lot traceability |
| Combined workload profile | Concurrent charging/radio/camera/compute, ambient conditions, user grip/case and measurement uncertainty |

These are evidence requests, not claims that the relevant design or records already exist.

## 7. Required human review and decisions

1. Appoint the Product Safety/Risk Authority and independent reviewers, or record the approved UNSTAFFED-risk disposition.
2. Confirm shared dependencies from selected designs and schematics; identify which CCF hypotheses are applicable, absent or unresolved.
3. Review every tree's top-event boundary, AND/OR gate, basic-event definition, missing event and system boundary.
4. Identify any claimed redundant safeguard that shares supply, sensor, reference, code, configuration, supplier, manufacturing station or verification oracle with the primary safeguard.
5. Approve a risk method and decide whether quantitative failure data/minimal cut-set analysis is justified.
6. Assign subsystem owners to close evidence gaps and convert accepted fault paths into verification cases with explicit authorization and expected safe states.
7. Keep unresolved unacceptable residual risk as a progression/release blocker under SAFE-006.

No individual owner is assigned by this document. Roles are reviewer categories only.

## 8. Phase and G0 boundaries

Five trees are routed to P1 candidate-board-or-later evidence. FTA-005 and FTA-007 are routed to P3 production-intent/market/SKU qualification evidence. Their upstream design dependencies must be identified earlier; later evidence phase does not justify postponing the compatibility design.

Before G0, permitted work is limited to documentation, architecture review, CCF hypothesis review, tree review, dependency mapping and backlog preparation. This document authorizes no product Yocto build, runnable image, P0 implementation, QEMU product execution, hardware experiment, battery abuse, RF/SAR, EMC, acoustic, ingress/impact or production qualification.

- G0: **BLOCKED**
- ADR-0031: **PROPOSED**
- P0: **NOT STARTED**

## 9. Regeneration and validation

```bash
python tools/build_ccf_fta_register.py
python -m unittest tests.test_ccf_fta_register
```

The builder generates the two CSV views from the canonical JSON source. Tests check exact CSV regeneration, inventory/ID uniqueness, parent-hazard and CCF links, canonical requirement references, Boolean tree connectivity, gate arity, phase routing and evidence boundaries. Passing these tests validates document structure only; it does not validate the actual physical design or prove risk reduction.

## 10. Related work

- [Issue #151 — failure-domain, criticality and recovery-policy register](https://github.com/medishen/Talken/issues/151)
- [Issue #146 — reliability and fault-injection suite](https://github.com/medishen/Talken/issues/146)
- [Issue #160 — product hazard log and safety verification case](https://github.com/medishen/Talken/issues/160)
- [Cross-System Hazard Review](cross-system-hazard-review-and-assurance-plan.md)
- [SPEC/28 — System Reliability and Recovery](28-system-reliability-fault-tolerance-and-recovery-engineering.md)
- [SPEC/32 — Product Safety and Regulatory Readiness](32-product-safety-regulatory-and-compliance-readiness.md)
- [SPEC/34 — Prototype Readiness and Architecture Baseline](34-prototype-readiness-and-architecture-baseline.md)
