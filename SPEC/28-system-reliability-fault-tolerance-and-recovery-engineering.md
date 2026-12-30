# 28 — System Reliability, Fault Tolerance and Recovery Engineering

- Status: Draft
- Architecture decision: [ADR-0025 — System Reliability and Fault-Tolerance Policy](decisions/ADR-0025-system-reliability-and-fault-tolerance.md) (PROPOSED)
- Requirement namespace: `REL-xxx`
- Depends on: 03, 05, 06, 07, 08, 10, 14, 19, 24, 25, 26 and 27
- Supersedes: none

## 1. Purpose

This document defines how TALKEN detects, contains, reports and recovers from faults without turning an isolated failure into a device-wide failure, silently damaging owner data, weakening security, or exhausting the battery. It covers software, platform, storage, power and hardware-provider failures. It does not claim that a design is fault tolerant merely because it has a restart policy.

Reliability, availability, durability, recoverability, safety and serviceability are different properties. A component can be reliable but unavailable during planned maintenance; a service can be restarted while its durable state is corrupted; a device can recover technically while losing owner data. Requirements and verification must state which property is being demonstrated.

## 2. Scope and boundaries

This document extends, and does not replace:
- ADR-0003 and SPEC/06 for power-state and thermal policy.
- ADR-0004, ADR-0016 and SPEC/07/19 for trusted boot, keys, authorization and security recovery.
- ADR-0007 and SPEC/10 for service ownership, health/readiness and IPC contracts.
- SPEC/14 for cell, charger, protection and electrical safety.
- SPEC/24 for provisioning, owner enrollment, reset, migration and repair lifecycle.
- SPEC/26 for verification methods and test evidence.
- SPEC/27 for logs, events, metrics, traces and crash records.

A service restart is not a data-recovery mechanism. A watchdog is not a substitute for application health. A/B OS slots do not automatically roll back mutable user data, firmware, modem state, keys or calibration. Hardware watchdogs, reset controllers, PMIC facilities, ECC, storage protection and independent power paths are candidate capabilities only until a selected platform proves them.

## 3. Reliability model

### 3.1 Failure classes

TALKEN shall distinguish at least:
1. Transient fault: temporary timeout, packet loss, busy peripheral or short-lived resource pressure.
2. Recoverable component fault: process crash, service deadlock, driver/provider restart or peripheral disconnect.
3. Persistent component fault: repeated failure, corrupt state, incompatible firmware or unavailable hardware.
4. Platform fault: kernel panic, failed boot, memory corruption, thermal shutdown or loss of critical power.
5. Data-integrity fault: incomplete transaction, inconsistent metadata, checksum/format failure or interrupted update.
6. Security/integrity fault: signature failure, unauthorized state change, rollback violation, key-provider failure or tamper indication.
7. Safety fault: battery, charging, thermal, electrical or mechanical condition requiring protective behavior.

A fault record must identify the observable symptom, affected failure domain, detection confidence, duration, recovery action, user-visible impact and evidence. Do not label an inferred cause as confirmed.

### 3.2 Failure domains and containment

Failure domains include: application; app runtime; user session/shell; logical system service; service process group; IPC/bus; kernel subsystem/driver; device/controller; modem/baseband/radio; storage device/controller; power/charging path; thermal path; boot/update slot; trust/key provider; and the complete device.

Logical services may share a process only when trust, lifecycle, resource and failure coupling justify it. Shared processes, buses, kernel interfaces and physical power rails are common-mode dependencies and must be recorded as such. Process separation alone is not proof of isolation.

Optional camera, GNSS, sensor, audio-route, connectivity or app-provider failures MUST NOT cascade into unrelated core services. Failure of an essential service must produce a safe, explicit degraded state rather than a false-ready state.

### 3.3 Criticality classes

Every service and dependency must be assigned a versioned criticality class before implementation:
- C0 — safety/security root: protection, boot trust, key protection, thermal safety and recovery authority.
- C1 — essential device operation: authentication, core shell/session, power policy, update/recovery coordination and the trusted telephony path.
- C2 — core user services: messaging, contacts, call history, connectivity, audio policy and app lifecycle.
- C3 — optional device capabilities: camera, GNSS/location, sensors and non-essential media.
- C4 — ordinary applications and optional integrations.

The list is a classification aid, not a claim that every service inside a category is implemented as an independent process. No C3/C4 failure may starve a C0/C1 function. A dependency graph shall identify service dependencies, shared resources, startup order, readiness gates and permitted degraded fallbacks.

Emergency communications are a high-priority use case, not a guarantee of service. Availability depends on network coverage, operator support, modem, antenna, SIM/eSIM policy, regional requirements, power, firmware and regulatory conditions. The system shall never claim that a software fallback can overcome absent radio service or failed hardware.

## 4. Detection and supervision

### 4.1 Health is not process existence

Service state must distinguish at least starting, ready, degraded, recovering, unavailable and failed. Health assertions must be based on meaningful progress and the service's authoritative dependencies. A process that exists but cannot answer required requests is not ready. A service whose optional provider is absent may be degraded yet ready for supported operations.

Readiness checks shall be bounded, side-effect-aware and safe to repeat. A health check must not mutate owner data, trigger unbounded wakeups, expose secrets or depend on a diagnostic exporter.

### 4.2 Service watchdogs and restart policy

systemd is the accepted service lifecycle manager, but per-service Restart=, WatchdogSec=, StartLimitIntervalSec= and StartLimitBurst= values remain implementation-specific. Long-running services SHOULD use failure-aware restart only when restart is safe and the service can reconstruct authoritative state. Watchdog keep-alives MUST represent progress of the actual service loop, not a timer thread that remains alive while work is deadlocked.

Restart policy MUST use bounded attempts/rate limits, increasing delay with jitter where repeated attempts are useful, and an explicit terminal degraded/failed state. No service may retry indefinitely at a rate that drains the battery, fills logs or overloads a dependency. A failure that is deterministic (bad configuration, signature failure, incompatible schema, authorization failure) MUST NOT be retried as if it were transient.

Restarting a stateful service requires a defined recovery protocol: close or abandon in-flight operations, reacquire authoritative state, reconcile event sequence/generation, reject stale callbacks, re-register with the broker, and announce readiness only after consistency checks. Long-running D-Bus operations use the existing handle/job model; clients must tolerate timeout, cancellation, service-owner changes and duplicate completion messages.

### 4.3 System watchdog and reset causes

A hardware watchdog may be evaluated only after the target SoC/board exposes a supported driver, reset path and servicing policy. Linux watchdog API behavior and hardware semantics vary by driver. A userspace watchdog must not blindly ping when essential system progress has stopped. A watchdog can reset a wedged platform; it cannot safely repair corrupt persistent state.

The platform shall record a reset cause where the hardware/boot chain exposes trustworthy information: power-on, watchdog, thermal, brownout, software-requested, kernel panic, external reset or unknown. Unknown remains a valid result. Reset-cause storage must be bounded and integrity protected to the degree supported by the platform. Reset cause must not be used as proof of the underlying root cause without corroborating evidence.

## 5. Recovery policy

### 5.1 Recovery ladder

Recovery actions shall be ordered from least destructive to most destructive:
1. Revalidate request and current authoritative state.
2. Retry once or within a small operation-specific retry budget when the error is classified transient.
3. Reconnect/re-enumerate the affected provider or IPC endpoint.
4. Restart the affected service after a bounded shutdown/checkpoint.
5. Enter a degraded mode and disable only the failing optional feature.
6. Restart a subsystem or reboot only when a documented dependency and safety analysis justifies it.
7. Enter trusted recovery or rollback only through the authenticated boot/update policy.
8. Factory reset or owner-data erasure only as an explicit, informed, authorized lifecycle operation; never as an automatic response to an ordinary crash.

Every recovery path must define its trigger, preconditions, timeout, retry budget, data-preservation properties, expected state, user notification, evidence and terminal outcome. Recovery must be idempotent where a process or power interruption can repeat it.

### 5.2 Circuit breakers, timeouts and retry budgets

Requests crossing a process, device or network boundary require finite deadlines and cancellation semantics. Retries must be limited by both attempt count and total elapsed-time budget. Use backoff and jitter for shared or remote dependencies to prevent synchronized retry storms. Do not automatically retry non-idempotent operations unless they carry an idempotency key or a durable operation identifier.

A circuit breaker may temporarily reject new optional requests to a failing provider, but it must have explicit half-open probes, bounded probe rate and a clear recovery signal. It MUST NOT silently block emergency or safety paths; such paths need separate, documented fallback and priority handling.

### 5.3 Degraded operation

The device shall keep unrelated working capabilities available where security and safety permit. Degraded mode must be explicit, observable, reversible when safe, and understandable to the owner. Examples:
- Camera unavailable: disable capture; shell, calls and messaging continue.
- GNSS unavailable: report unavailable/last-known state with age and provenance; do not present stale position as live.
- Audio route unavailable: expose actual supported routes and fail a call setup safely; never route microphone data to an unapproved path.
- Modem unavailable: expose no cellular service; retain offline data and emergency guidance without suggesting a call can be completed.
- Network unavailable: local-first functions continue; cloud-dependent features are marked unavailable.
- Diagnostics unavailable: service operations continue; bounded local critical event handling remains.
- Optional language/font provider unavailable: deterministic fallback, never corrupt stored text.
- Camera/sensor driver crash: restart/re-enumerate only the affected hardware path when safe.

No degraded mode may weaken verified boot, access control, data encryption, permission checks or battery protection to regain functionality.

## 6. Persistent state, updates and boot recovery

### 6.1 Transaction boundaries

State-changing operations must define a commit point and recovery behavior. Use atomic replace/commit patterns supported by the chosen store, durable ordering where needed, explicit schema versioning and integrity validation. A successful API response must not be emitted before the operation reaches its documented durability level. The exact durability semantics of write, flush, fsync, rename, database commit and storage-controller cache must be verified on selected hardware and filesystem.

### 6.2 Updates and slots

The RAUC A/B update flow is not complete merely because an image was written or booted. The booted candidate must pass a defined critical-health gate before the slot is marked good. The health gate must include integrity/authentication, essential services, data compatibility, power policy, and a time-bounded smoke test; it must not wait for optional peripherals or network connectivity unless explicitly required for the SKU.

Failed boot attempts must be bounded by bootloader/RAUC backend policy. Rollback must not downgrade trusted keys, security version, data schema or firmware independently in a way that violates anti-rollback or leaves incompatible persistent state. Slot rollback cannot be assumed to revert mutable user data. Update design must preserve a compatible migration/recovery strategy for shared data.

### 6.3 Boot loops and recovery

Repeated boot failure enters a bounded boot-loop policy. Recovery UI and repair mode must be authenticated and must not expose owner secrets or bypass BFU/AFU. The system must preserve a minimal forensic summary (subject to Stage 27 privacy limits), identify the last known boot stage, and offer non-destructive recovery first. Factory reset is not the default recovery action.

### 6.4 Power-loss and electrical faults

The device must tolerate interruption at every declared transaction boundary: setup, owner enrollment, data import/export, message persistence, settings update, key provisioning where safely testable, update installation, slot activation, log rotation and diagnostic export. On brownout or low-energy shutdown, software cooperates with hardware protection but must not be treated as the primary battery safety circuit.

Hardware over/under-voltage, over-current, over-temperature and cell protection remain owned by qualified hardware/protection architecture. Software policy may request safe shutdown or inhibit charging, but may not override independent protection. On abrupt power loss, the next boot verifies state and recovers or quarantines uncertain records rather than silently accepting them.

## 7. Data, security and privacy constraints

Recovery must not bypass authentication, SELinux, signed artifacts, key policy, app sandboxing, BFU/AFU or owner consent. No universal repair credential, hidden remote shell, unencrypted diagnostic export or emergency master key is introduced. Diagnostic records follow OBS requirements and exclude owner content/secrets.

Data repair and consistency scans must be read-only initially unless a separately authorized repair transaction is defined. Ambiguous/corrupt owner records are quarantined or surfaced for recovery; do not silently replace authoritative data with stale caches. Any destructive action requires explicit disclosure of what is preserved, what is lost and whether device trust is changed.

## 8. Verification and evidence

Reliability validation is risk-based and workload-based. The test matrix must include:
- process crash, hang, watchdog expiration, restart storm and start-limit exhaustion;
- D-Bus owner change, duplicate/late signals, timeout, stale cache, dependency unavailability and malformed replies;
- CPU/memory/I/O pressure, OOM, descriptor exhaustion, full/read-only storage and diagnostic exporter failure;
- provider unplug/re-enumeration, driver failure and radio loss;
- power cut/brownout at every declared transaction/slot boundary using approved fixtures;
- boot failure, invalid image, interrupted update, rollback, anti-rollback and repeated boot attempts;
- thermal throttling/shutdown and battery protection signaling using controlled approved methods;
- BFU/AFU, authenticated repair, restore, reset and recovery security tests;
- long-duration soak, suspend/resume and repeated call/network/media workloads.

Each test records requirement IDs, hazard/risk, injected fault, setup, exact artifact and hardware, procedure, expected safe state, cleanup, measured result, uncertainty and evidence reference. Host/QEMU evidence does not establish physical electrical, RF, thermal, battery, modem or deep-suspend correctness. See SPEC/26 and Issue #146.

No MTBF, uptime, recovery-time, failure-rate or availability target is accepted in this document. Targets require representative workload definitions, a prototype, measurement method, confidence/variation analysis and explicit owner approval.

## 9. Requirements

- **REL-001** Every critical component shall have a documented failure model and owner.
- **REL-002** Failure domains and shared/common-mode dependencies shall be represented in a maintained dependency graph.
- **REL-003** Each service shall declare criticality, essential dependencies and supported degraded states.
- **REL-004** Process existence shall not be treated as service readiness.
- **REL-005** Health states and transitions shall be versioned and consistent with OBS contracts.
- **REL-006** Readiness checks shall be bounded, safe to repeat and free of owner-data side effects.
- **REL-007** Restart policy shall be explicit per long-running service.
- **REL-008** Automatic restart shall be bounded by a rate/attempt limit and a terminal state.
- **REL-009** Retry policy shall classify transient, permanent, security and safety errors.
- **REL-010** Retry delays shall avoid synchronized retry storms and unbounded wakeups.
- **REL-011** Watchdog keep-alives shall represent meaningful progress.
- **REL-012** System watchdog use shall be conditional on selected-platform driver and reset-path validation.
- **REL-013** Reset causes shall be recorded only where trustworthy platform evidence exists.
- **REL-014** Every recovery action shall define trigger, timeout, retry budget and terminal result.
- **REL-015** Stateful service restart shall include authoritative-state reconstruction and stale-event rejection.
- **REL-016** Cross-boundary requests shall have finite deadlines and cancellation semantics.
- **REL-017** Non-idempotent retries shall use durable operation identity or be disallowed.
- **REL-018** Circuit breakers shall define half-open probes and must not silently block safety paths.
- **REL-019** Optional provider failure shall not cascade into unrelated essential services.
- **REL-020** Degraded capability state shall be surfaced without misrepresenting stale data.
- **REL-021** Recovery shall preserve security controls and trust boundaries.
- **REL-022** Recovery shall not automatically erase owner data after ordinary faults.
- **REL-023** Persistent operations shall declare commit and durability semantics.
- **REL-024** Every critical state-changing operation shall define power-interruption recovery.
- **REL-025** Update success shall require a post-boot health gate before RAUC mark-good.
- **REL-026** Boot attempts and repeated boot failure shall have bounded recovery behavior.
- **REL-027** Rollback shall account for mutable data, schema compatibility and anti-rollback.
- **REL-028** Recovery mode shall preserve BFU/AFU and authenticated service boundaries.
- **REL-029** Full/read-only storage shall not cause unbounded retries or corrupt unrelated state.
- **REL-030** Diagnostics failure shall not block essential service operation.
- **REL-031** Battery/thermal/electrical protection shall not depend solely on userspace.
- **REL-032** Hardware fault injection shall use approved, safe fixtures and procedures.
- **REL-033** Reliability targets shall be derived from representative workload evidence, not invented.
- **REL-034** Tests shall distinguish simulated, emulated, prototype and production-hardware evidence.
- **REL-035** Recovery outcomes and test evidence shall be traceable to requirements and exact artifacts.

## 10. Open decisions

The following remain OPEN pending platform or prototype evidence:
- hardware watchdog presence, driver, timeout range, reset scope and bootloader integration;
- PMIC reset-reason persistence and brownout reporting;
- bootloader attempt-counter backend and exact retry limits;
- service-specific WatchdogSec/restart/backoff values;
- filesystems, mount options, storage controller cache behavior and power-loss guarantees;
- recovery partition/slot topology and firmware/modem rollback semantics;
- quantitative reliability, availability, MTTR and recovery-time goals;
- exact critical-service set for a first product SKU.

## 11. Related work

- Issues: #31, #34, #54, #146 and #151–#152.
- Related requirements: OBS-001..OBS-040, TST-019..TST-040, LIFE-001..LIFE-034, SEC requirements and PWR requirements.
- Next: SPEC/29 performance/resource budgets and SPEC/30 storage durability.


## Cross-service operation recovery (proposed)

Cross-service workflows must preserve domain ownership and must not claim global atomicity across independent service stores. Durable operation identity, participant-side deduplication, reconciliation after lost replies, transactional outbox guidance and explicit partial/compensation outcomes are defined in [cross-service-recovery-contract.md](../interfaces/dbus/cross-service-recovery-contract.md). The contract is PROPOSED and does not claim implementation or runtime evidence.

## Common-cause failure and qualitative fault-tree review (proposed)

The companion [Common-Cause Failure and Fault-Tree Analysis](common-cause-failure-and-fault-tree-analysis.md) identifies 9 unconfirmed common-cause hypotheses and 7 qualitative fault trees (57 nodes) across the power, thermal, host software, modem/audio, update, mechanical/service, manufacturing and supplier boundaries. The machine-readable model is [common-cause-and-fault-tree-register.json](common-cause-and-fault-tree-register.json); generated CSV views and structural tests are documented in [tests/README.md](../tests/README.md). These are candidate dependencies and Boolean event structures, not confirmed hardware dependencies, probabilities, minimal cut sets, independence assumptions or verified controls. The work is tracked in [Issue #151](https://github.com/medishen/Talken/issues/151) and [Issue #160](https://github.com/medishen/Talken/issues/160). G0 remains BLOCKED, ADR-0031 PROPOSED and P0 NOT STARTED.
