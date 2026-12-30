# TALKEN Cross-System Hazard Review and Assurance Plan

- Status: **PROPOSED INTERACTION REVIEW — NOT ASSESSED OR APPROVED**
- Prepared: 2026-12-31
- Parent subsystem hazard review: [Product Safety Hazard Review](product-safety-hazard-review-and-assurance-plan.md)
- Parent hazard catalogue: [product-safety-hazard-register.json](product-safety-hazard-register.json)
- Cross-system machine-readable index: [cross-system-hazard-register.json](cross-system-hazard-register.json)
- Cross-system register: [12-row interaction CSV](../tests/cross-system-hazard-interaction-register.csv)
- Builder and detailed scenario definitions: [build_cross_system_hazard_register.py](../tools/build_cross_system_hazard_register.py)
- Tests: [test_cross_system_hazard_register.py](../tests/test_cross_system_hazard_register.py)
- Canonical safety tracker: [Issue #160](https://github.com/medishen/Talken/issues/160)

## 1. Purpose and non-duplication

The subsystem review identified 12 initial hazard scenarios from the 23-row hardware H1 safety lane. This review looks at the **interfaces between systems**: shared power and thermal budgets, host/charger independence, emergency services, radio and update compatibility, service/repair, manufacturing identity, failure recovery, user warnings and diagnostics.

The 12 cross-system scenarios are linked to 11 existing subsystem-level parent hazard IDs. They are interaction extensions, not 12 additional independent severity ratings and not replacements for the parent register. Where one interaction can contribute to multiple parent hazards, each parent link is retained rather than counting the consequence twice.

This is a preliminary design review. It is not a complete system hazard analysis, approved risk assessment, FMEA/FMECA, fault tree, misuse analysis, safety case, regulatory applicability determination, conformity assessment or certification.

## 2. Snapshot

| Measure | Result |
|---|---:|
| Cross-system interaction scenarios | 12 |
| Linked parent subsystem hazard IDs | 11 |
| P1 candidate-board-or-later scenarios | 10 |
| P3 production-qualification scenarios | 2 |
| Severity assessed | 0 |
| Likelihood assessed | 0 |
| Residual risks accepted | 0 |

The two P3-only scenarios are XS-H-007 (radio/regulatory profile compatibility for production market/SKU release) and XS-H-010 (manufacturing/provisioning configuration traceability). Their design dependencies still need to be prepared earlier; P3 is the earliest candidate production-intent qualification evidence phase, not permission to ignore the issue until production.

## 3. Interaction scenario index

| ID | Interaction | Principal systems | Parent hazard links |
|---|---|---|---|
| XS-H-001 | Concurrent-workload thermal overload with failed/stale thermal input | Battery/charger, SoC, modem/RF, camera, enclosure, sensors, Power Manager | Thermal; battery |
| XS-H-002 | Charging safety while host OS is unavailable | USB-C/PD, charger/PMIC, pack, Linux, recovery | Battery; thermal |
| XS-H-003 | External power negotiation vs system load and cell limits | Source/cable, PD, charger, PMIC, system rails, battery, thermal | Battery; thermal |
| XS-H-004 | Low-energy shutdown vs emergency communication and durable state | Battery, Power Manager, telephony, audio, storage, UX | Emergency audio; emergency location; battery |
| XS-H-005 | Emergency-call audio lost across modem/audio/accessory/power transitions | Telephony, Audio Policy, PipeWire, codec, Bluetooth, power/thermal | Emergency audio; acoustic |
| XS-H-006 | Emergency caller-location blocked by ordinary privacy/power policy or stale data | Telephony, Location/GNSS, Permission Broker, BFU/AFU, Power Manager | Emergency location |
| XS-H-007 | Radio/RF/regional restrictions drift across firmware, host and SKU | Modem/radio firmware, regulatory policy, SKU, antenna, updates | RF exposure; EMC; radio regulation |
| XS-H-008 | Interrupted update/recovery leaves inconsistent safety-critical platform state | A/B OS, bootloader, RAUC, modem firmware, power, recovery | Thermal; radio regulation; emergency audio |
| XS-H-009 | Repair/replacement invalidates coupled safety assumptions | Battery, seals, thermal path/sensors, antenna, audio, calibration | Battery/service; thermal; ingress; RF; acoustic |
| XS-H-010 | Manufacturing binds wrong component, firmware, calibration or market profile | BOM, factory provisioning, part identity, firmware, SKU, evidence | Battery; thermal; RF; EMC; radio; materials |
| XS-H-011 | Retry storms/wake locks/orphaned activity create sustained drain and thermal load | Services, D-Bus, Power Manager, radios, peripherals, diagnostics | Thermal; emergency audio/location |
| XS-H-012 | Safety state/warning becomes stale, invisible or misleading across service/UI/diagnostics | Authoritative services, shell/accessibility, BFU/AFU, diagnostics | Thermal; emergency audio/location; battery service |

## 4. Cross-system invariants to preserve

### 4.1 Independent protection is above product policy

Power Manager, UI settings, service recovery and user preferences may request changes only inside limits enforced by the selected charger, PMIC, pack and other appropriate hardware protection. Hardware protection must remain effective without Linux, userspace or network connectivity. A healthy UI, service process or diagnostic record is not a substitute for an independent protection path.

### 4.2 Thermal protection wins, while critical communication is preserved where physically possible

Thermal and electrical protection must override performance, camera quality, charging preferences and noncritical media work. Emergency call audio and location should not be silently degraded by ordinary power-saving policy. This does **not** authorize bypassing hardware thermal/electrical protection or claiming that a call can continue when the battery, radio, audio hardware or network cannot support it.

### 4.3 Emergency call control, audio and location are separate but coordinated paths

Telephony owns modem call state; Audio Policy owns host route policy; Location Service owns source, age, uncertainty and provider state. Emergency caller-location must not be coupled to ordinary app permission or owner-unlocked content. Call establishment must not be falsely represented as successful two-way audio or valid caller-location. Stale coordinates must never be presented as current.

### 4.4 Updates must preserve a compatible whole-platform configuration

An authenticated OS slot, modem firmware, radio configuration, power/thermal policy, regulatory profile and persistent schema can still be incompatible with one another. The release identity must bind exact components and approved combinations. Rollback must account for separately updated firmware, mutable data, schema compatibility and anti-rollback state; A/B slot success alone is not sufficient.

### 4.5 Repair and manufacturing change control must cross subsystem boundaries

A replacement can alter adjacent battery clearances, seals, thermal interfaces, sensor calibration, antenna tuning, acoustic paths and connector integrity. A manufacturing line can bind a valid component to the wrong SKU, firmware or market profile. The release/serial identity must link hardware, firmware, calibration, accessories and the evidence actually applicable to that configuration.

### 4.6 Failure handling must be bounded and must not starve safety paths

Provider failures, service restarts, scans and retries must have finite budgets and release orphaned power references. Circuit breakers and resource controls must not silently block emergency or safety paths. Optional camera, sensor, GNSS or media failures must not cascade into telephony, recovery or battery protection.

### 4.7 Safety indication must be authoritative, accessible and privacy-preserving

The domain service remains authoritative for actual protective/degraded state. The shell must not infer that a missing signal means "safe". A warning must remain understandable across lock state, language, accessibility mode and service restart. Diagnostics must minimize personal data; exporter failure must not block protective action, and a safety warning must not depend on diagnostic export.

## 5. Scenario review notes

### XS-H-001 — Concurrent thermal load and loss of trustworthy thermal input

The critical interaction is not any one component's heat output. It is concurrent charging, weak-signal radio transmit, sustained camera/video, compute and display load combined with shared thermal paths and a missing, stale or implausible sensor/control input. The review must identify authoritative sensors, freshness semantics, hardware trip paths, safe load-shedding order, recovery hysteresis and whether camera/compute policy can ever obscure a protective event. Evidence requires instrumented final-intent hardware and controlled sensor-fault injection.

### XS-H-002 — Charging while the host is off, suspended or failed

The selected charger/pack architecture must remain safe while Linux is powered off, suspended, resetting, in recovery or unable to run userspace. A Power Manager crash, failed boot, unavailable telemetry or stuck charge-control path must not remove independent cell protection. Evidence must cover powered-off charging, recovery, suspend, kernel/userspace loss, sensor disconnection and charger-control faults on selected hardware.

### XS-H-003 — USB-C/PD, input source, system loads and battery charge limits

Negotiated input capability, cable/connector limits, system-rail demand, charger profile, cell limits and thermal derating are distinct constraints. The integration contract must enforce the most restrictive applicable limit. USB-PD voltage negotiation must not be treated as a battery-cell charging voltage. Source collapse, detach/reattach and unsupported cables need defined safe behavior and data-integrity handling.

### XS-H-004 — Low battery, emergency communication and durable state

The design must define how noncritical work is shed, how call setup/active call is prioritized within the available power envelope, how persistent operations reach a safe commit/abort boundary, and when orderly shutdown begins. No numerical reserve or percentage is invented here. Hardware cutoff remains authoritative; the product must not promise emergency-call availability after it can no longer be physically supported.

### XS-H-005 — Emergency audio across service, route and power transitions

Modem call state and host audio routing have separate owners. PipeWire/WirePlumber restart, Bluetooth loss, route change, suspend/resume, thermal limiting or low battery can produce a call that appears connected but has no reliable two-way audio. Define an explicit emergency-call state/route contract, stale-event rejection, restart reconciliation, validated built-in fallback, and honest user-visible failure. Validation requires approved operator/lab arrangements, not casual live emergency calls.

### XS-H-006 — Emergency caller-location vs ordinary privacy and power policy

Emergency caller-location is a trusted system capability, not an ordinary app location grant. BFU/AFU, app lifecycle, permission denial, GNSS power policy, provider failure and stale cached fixes must not break call establishment or create fabricated/current-looking coordinates. Define a separate trusted request path, freshness/provenance semantics, source fallback and market/operator validation.

### XS-H-007 — Radio/regulatory state drift across host, firmware and SKU

A host software update, modem/radio firmware update, regulatory database, radio SKU, antenna or enclosure change can invalidate the assumptions used for RF exposure, EMC or regional transmit restrictions. A signed but incompatible combination is still unsafe to release. Define an authenticated compatibility manifest tying exact component/firmware/configuration to market-specific evidence; unsupported combinations must fail closed.

### XS-H-008 — Interrupted update/recovery and split firmware state

OS A/B slots do not automatically roll back modem firmware, mutable configuration, calibration or data schemas. Power interruption or partial update may leave authentic components in an invalid combination. Define commit boundaries, pairwise compatibility, authenticated recovery, anti-rollback handling and a post-boot critical-health gate that includes the relevant power/thermal/radio state. Controlled power-cut tests belong after their relevant gates.

### XS-H-009 — Repair changes multiple safety interfaces

Battery, enclosure, seal, thermal interface, antenna, acoustic membrane and calibration may be affected by one repair. Adhesive removal or reassembly can transfer heat/force to adjacent components or change RF, ingress and thermal performance. The service procedure must identify affected interfaces and require only the post-repair checks appropriate to the exact parts changed. Uncertain battery protection, sealing, calibration or part identity keeps the device out of service.

### XS-H-010 — Manufacturing/provisioning variant mismatch

The released unit must match the hardware/software/market configuration used for its evidence. A valid battery, modem or antenna fitted to the wrong variant—or a stale calibration/regulatory profile—can invalidate safety and conformity evidence. A serialized configuration identity must bind SKU/market, board/PMIC/charger/pack, antenna/enclosure, firmware, calibration, OS release, approved accessories and reports. Unknown/mismatched units are quarantined, not assigned a generic profile.

### XS-H-011 — Retry storms and orphaned power resources

Service restart, D-Bus owner change, radio loss, GNSS/provider failure or camera/audio fault can trigger repeated scans/reconnects and leave wake locks or power references active. This can prevent suspend, drain reserve and create sustained heat. Define bounded retries, expiring resource leases, restart reconciliation and isolation; preserve emergency/safety paths while degrading optional providers. Validate with fault injection and current/wakeup/temperature measurement.

### XS-H-012 — Stale/missing safety warnings and diagnostic state

The shell may show cached state after a service restart, miss a protective transition, or present "normal" when the authoritative service is unavailable. Warnings must remain accessible and localized without relying on color alone. Privacy redaction must not be "solved" by collecting raw personal data: keep minimized, typed safety event metadata separate from owner content. Protective actions must proceed even when UI, logging, storage or export is unavailable.

## 6. Evidence strategy

Future verification must use the exact selected configuration and record board/part revisions, battery/charger/PMIC, enclosure/materials, antenna/radio SKU, modem and firmware, OS image, calibration, accessories, operator/market, tools/fixtures, calibration state, procedure revision, acceptance criteria, measured results, uncertainty and evidence location.

- Host/unit/QEMU tests may validate state machines, service contracts, bounded retries, version checks, stale-event rejection, data commit logic and release-manifest consistency.
- Candidate-board evidence is required for charger/PMIC integration, actual power-state transitions, modem audio/location, sensor faults, wake sources and board-specific RF/power interactions.
- Integrated-handset evidence is required for coupled enclosure/thermal/RF/acoustic/repair behavior.
- Production-intent qualification is required for market/SKU radio conformity, manufacturing traceability, serialized configuration and final release evidence.

Host/QEMU evidence does not prove battery, electrical, thermal, acoustic, RF exposure, EMC, physical ingress, deep-suspend or operator emergency-service behavior.

No battery abuse, RF exposure, acoustic, ingress, impact or live emergency-service testing is authorized by this document. Such work requires the selected configuration, relevant project gate, approved procedure, qualified laboratory/operator arrangement and safe fixtures.

## 7. Risk assessment and human decisions

All 12 interaction scenarios record severity and likelihood as **UNASSESSED**, residual risk as **UNASSESSED_NOT_ACCEPTED**, and evidence as **DOCUMENTATION_ONLY_NO_VERIFICATION**. H1 priority is not a safety severity rating. The parent hazard IDs are links, not risk-score inheritance.

Required decisions:
1. Name the Product Safety/Risk Authority and subsystem hazard owners, or record an approved UNSTAFFED risk disposition.
2. Select target hardware, battery/charger, radio SKUs, accessories, service model, manufacturing model and launch markets.
3. Approve a risk method and criteria for cross-system/common-mode failures, including review independence and residual-risk acceptance authority.
4. Review the 12 scenarios for completeness, actual dependency chains, single/common-mode failure points and safety priority conflicts.
5. Approve cross-system control requirements and exact release/configuration compatibility policy.
6. Convert accepted scenarios into controlled verification cases with explicit test authorization, acceptance criteria, exact setup and retained evidence.
7. Keep unresolved unacceptable residual risk as a progression/release blocker.

Role names in this plan are accountability routes only; they do not assign people or assert that an owner has been appointed.

## 8. Phase and G0 boundary

Ten scenarios have P1 candidate-board-or-later evidence routes; two require P3 production qualification. P1 evidence is conditional on the relevant gate and exact candidate board/BSP/part selection. P3 evidence requires production-intent configuration, market scope and qualification controls.

Before G0, this work is limited to documentation, architecture review, dependency mapping and backlog preparation. It authorizes no product Yocto build, runnable image, P0 implementation, QEMU product execution, hardware experiment, battery abuse, RF/SAR, EMC, acoustic, ingress/impact or production qualification.

- G0: **BLOCKED**
- ADR-0031: **PROPOSED**
- P0: **NOT STARTED**

## 9. Regeneration and validation

```bash
python tools/build_cross_system_hazard_register.py
python -m unittest tests.test_cross_system_hazard_register
```

The builder reads the parent subsystem hazard register, verifies that all parent links exist, and deterministically regenerates the 12-row CSV and compact JSON catalogue. The unit tests check output reproducibility, scenario uniqueness, parent linkage, required scenario fields, phase routing and evidence/gate boundaries. These are documentation-structure tests only; they do not assess real-world risk or execute product verification.

## 10. Related specifications and decisions

- [SPEC/06 — Power Architecture](06-power-architecture.md)
- [SPEC/10 — System Services Architecture](10-system-services-architecture.md)
- [SPEC/13 — Mechanical and Industrial Design](13-mechanical-and-industrial-design-architecture.md)
- [SPEC/14 — Battery, Charging and Energy Storage](14-battery-charging-and-energy-storage-architecture.md)
- [SPEC/15 — Connectivity, Radio and RF](15-connectivity-radio-and-rf-architecture.md)
- [SPEC/16 — Audio and Acoustic](16-audio-and-acoustic-architecture.md)
- [SPEC/17 — Camera and Imaging](17-camera-and-imaging-architecture.md)
- [SPEC/18 — Location and Sensor](18-location-and-sensor-architecture.md)
- [SPEC/24 — Device Setup and Lifecycle](24-device-setup-provisioning-and-lifecycle.md)
- [SPEC/25 — Build and Release Engineering](25-build-system-ci-cd-reproducible-builds-and-release-engineering.md)
- [SPEC/27 — Observability and Diagnostics](27-observability-diagnostics-logging-and-crash-reporting.md)
- [SPEC/28 — Reliability and Recovery](28-system-reliability-fault-tolerance-and-recovery-engineering.md)
- [SPEC/31 — Hardware/Software Platform Integration](31-hardware-software-platform-integration-readiness.md)
- [SPEC/32 — Product Safety and Regulatory Readiness](32-product-safety-regulatory-and-compliance-readiness.md)
- [SPEC/34 — Prototype Readiness and Architecture Baseline](34-prototype-readiness-and-architecture-baseline.md)
