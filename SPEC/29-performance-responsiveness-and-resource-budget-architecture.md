# 29 — Performance, Responsiveness and Resource-Budget Architecture

- Status: Draft
- Architecture decision: [ADR-0026 — Workload-Based Performance and Resource-Budget Model](decisions/ADR-0026-workload-based-performance-and-resource-budgets.md) (PROPOSED)
- Requirement namespace: `PERF-xxx`
- Depends on: 01–07, 09–12, 14–18, 20–27 and 28
- Supersedes: none

## 1. Purpose

This document defines how TALKEN will set, allocate, measure and protect performance and resource budgets. The product priorities are simplicity, visual quality, low energy consumption and control of the complete hardware/software system. Performance therefore means more than peak benchmark throughput: the phone must feel responsive during representative daily use without excessive wakeups, memory pressure, thermal throttling, storage writes or radio activity.

No CPU frequency, RAM capacity, boot-time, touch-latency, battery-life, frame-rate, power, temperature or storage-throughput target is accepted here. Such values must be derived after workload definition, platform selection and repeatable prototype measurements. An unmeasured number is not an engineering budget.

## 2. Scope and ownership

Performance work is cross-cutting:
- SPEC/06 owns system power-state and energy policy.
- SPEC/10 owns service contracts, process boundaries and service health.
- SPEC/11–12 own UX/display/input behavior and visual interaction.
- SPEC/14–18 own battery, radio, audio, camera and sensor subsystem constraints.
- SPEC/25 owns controlled and reproducible builds.
- SPEC/26 owns test methods and verification evidence.
- SPEC/27 owns observability and measurement overhead.
- SPEC/28 owns fault/recovery behavior under resource pressure.

This document owns the common workload catalogue, budget method, resource arbitration principles and performance acceptance model. Subsystem-specific limits must be traced back here rather than copied as conflicting values.

## 3. Performance model

### 3.1 Dimensions

Every performance requirement must identify the relevant dimension:
- latency: response time from a defined start event to a defined completion event;
- tail latency: percentile and worst-case behavior under stated workload and confidence;
- throughput: completed useful work per time interval;
- jitter: variation in timing where consistency matters;
- responsiveness: user-visible input-to-feedback and task completion behavior;
- memory: steady, peak, transient and retained memory, including kernel/device memory where measurable;
- CPU: utilization, run-queue delay, frequency residency and contention;
- storage: latency, queue depth, writes, flushes, read/write throughput and endurance cost;
- power: energy per operation, average/peak/transient draw and wakeup cost;
- thermal: temperature and throttling under stated ambient/enclosure/workload;
- radio/network: connection setup, idle cost, traffic throughput/latency and signal conditions;
- startup/recovery: time and resource cost to reach a defined readiness state.

A metric is invalid without units, start/end definition, aggregation method, workload, hardware/software identity and measurement uncertainty. p50 alone is insufficient for interactive or critical paths; p95/p99 or a bounded worst-case measure should be selected where meaningful.

### 3.2 User-visible priority

The system should prioritize consistent user-visible responsiveness over background maximum throughput. Foreground interaction, incoming-call handling, owner authentication and safety-critical control have explicit priority classes. Background indexing, app updates, diagnostics export, media analysis, backups and optional synchronization are deferrable and must yield under resource or power pressure.

Priority does not permit an application to bypass authorization or take real-time privileges by default. Scheduling class, CPU affinity, memory protection and I/O weights are implementation controls; each requires justification, kernel support and measurement.

## 4. Workload catalogue

- Catalogue revision: **0.1.0-draft**
- State: **proposed workload inventory; domain and Product Owner review required**
- Tracker: [#153 — workload catalogue and repeatable performance benchmarks](https://github.com/medishen/Talken/issues/153)

This catalogue defines what TALKEN should measure before it defines how fast or efficient the product must be. It is not an approved v1 feature statement, a benchmark execution plan, a hardware selection, or a set of numeric product targets.

### 4.1 Stable workload identity and scope state

Every workload has a stable `WKL-NNN` identifier. The identifier names the workload family; individual test procedures and executions receive their own revision and test/result identifiers under SPEC/26. Renaming or materially changing a workload requires a catalogue revision and a short change record.

Each workload must carry exactly one current scope state:

- `MANDATORY_V1_CANDIDATE` — proposed core-phone workload; still requires product-scope approval.
- `OPTIONAL_V1_CANDIDATE` — proposed optional capability; inclusion in v1 is not accepted.
- `DEFERRED` — deliberately outside the current v1 candidate set.
- `HARDWARE_DEPENDENT` — meaningful only after the corresponding hardware, market, operator or supplier capability is selected.

These are review states, not accepted requirements. A candidate must not be silently promoted to mandatory or treated as a commitment. Market- and hardware-dependent rows remain conditional until their canonical product decisions are recorded.

### 4.2 Required workload record

Before a workload can be used as a repeatable benchmark, its versioned procedure must state all of the following:

| Field | Required content |
|---|---|
| Identity | Workload ID, catalogue revision, procedure revision and scope state. |
| Purpose | User-visible or system behavior being evaluated and the requirements it informs. |
| Preconditions | Device state, owner/session state, application set, cache policy, storage state, battery state and other setup conditions. |
| Controlled environment | Board/revision or virtual machine, firmware, kernel, build, display profile, ambient conditions, network/operator/RF state, fixtures and calibrated instruments as applicable. |
| Procedure | Ordered actions, input dataset, background workload and the exact start/stop events. |
| Duration | A declared measurement window or event-bounded procedure, including warm-up and settle periods where needed. |
| Repetition | A declared number of independent runs/iterations, reset policy and treatment of failed or invalid runs. |
| Metrics | Metric names, units, start/end markers, sampling method, aggregation and supported evidence level. |
| Expected output | Structured result, raw measurements, summary, logs/traces and explicit pass/fail/diagnostic interpretation where an approved threshold exists. |
| Artifact identity | Source revision, build manifest, artifact digest, firmware/software identity, test tooling revision and fixture/instrument identity. |
| Ownership | Accountable domain role, Verification/QA reviewer and approval state. A role label is not a named maintainer. |

**Duration and repetition remain OPEN for the workload families in this draft.** Each concrete test procedure must fill them with justified values before execution. No implicit duration, repetition count, warm-up period or statistical threshold is assumed here. Until these fields are completed, the workload is a catalogue entry, not an executable benchmark. Exploratory measurements must be labelled exploratory and must not become a regression baseline.

A workload may have multiple profiles (for example connected-idle and disconnected-idle) only when each profile defines its own initial state, conditions, procedure and comparison boundary. Results from different profiles must not be combined as if they were equivalent.

### 4.3 Initial v1 workload inventory

The following inventory is the first reviewable catalogue baseline. Scope states are provisional candidates and must be confirmed against product scope, market and hardware decisions. Every row inherits the required record in §4.2; unfilled duration/repetition fields block benchmark execution.

#### WKL-001 — Boot and system readiness

- **Scope:** `MANDATORY_V1_CANDIDATE`.
- **Purpose:** Measure the path from power-on or reset to explicitly named readiness milestones.
- **Preconditions:** Record cold-power-off versus warm-reboot state, boot-attempt history, storage state, image identity and attached virtual/physical devices.
- **Procedure and markers:** Capture the earliest observable power/boot marker; record bootloader/kernel/userspace milestones; end separate intervals at core-services-ready, shell-ready and authenticated-ready as applicable. Do not collapse these milestones into one ambiguous “boot time”.
- **Duration/repetition:** Event-bounded procedure; count, reset and settle policy are OPEN in the test procedure.
- **Expected output:** Per-milestone latency distribution, critical-path timestamps, boot failures/retries, CPU and memory profile, storage activity, wakeups and exact artifact identity.

#### WKL-002 — First setup, owner enrollment and unlock

- **Scope:** `MANDATORY_V1_CANDIDATE`.
- **Purpose:** Measure first-run setup and the normal locked-to-usable owner journey without exposing personal data.
- **Preconditions:** State whether the profile is absent, newly created, locked or already enrolled; use synthetic test identities and data; record credential and key-provider test boundaries.
- **Procedure and markers:** Measure setup steps separately; measure input-to-visible feedback and completion of the declared owner-ready state; repeat normal lock/unlock and recovery paths as distinct profiles.
- **Duration/repetition:** Per-flow event-bounded procedure; number of clean-profile and repeat-unlock runs is OPEN.
- **Expected output:** Step-level latency, UI responsiveness, CPU/RAM/storage activity, failed/retried transitions and privacy-safe logs. Synthetic P0 identity results are not production authentication evidence.

#### WKL-003 — Screen-off idle and connected/disconnected idle

- **Scope:** `MANDATORY_V1_CANDIDATE`.
- **Purpose:** Characterize the energy and resource cost of an otherwise idle phone.
- **Preconditions:** Define screen-off state, battery state, radio state, SIM/network presence, notification schedule, background-service set, sync policy and ambient conditions. Keep connected-idle and disconnected-idle as separate profiles.
- **Procedure and markers:** Start after the declared settle period; record baseline rail/battery measurement, system state, wake reasons and network activity; end at the declared window boundary.
- **Duration/repetition:** Time-window benchmark; window length, settle period and independent runs are OPEN and must cover the maintenance/wakeup behavior relevant to the intended claim.
- **Expected output:** Average and distribution of power/energy where physically measurable, wakeup counts and causes, CPU residency/utilization, memory, radio activity, storage writes and state-transition timeline.

#### WKL-004 — Shell, display and interaction responsiveness

- **Scope:** `MANDATORY_V1_CANDIDATE`.
- **Purpose:** Measure whether common interactions feel immediate and remain consistent under representative load.
- **Preconditions:** Pin shell/build, display mode, brightness, refresh configuration, input device/controller, app set, cache state and background load.
- **Procedure and markers:** Exercise a versioned sequence of home navigation, Settings opening, app launch, touch/physical-input action, scrolling and animation. Record input arrival and the first corresponding visible response; identify frame production and presentation boundaries where available.
- **Duration/repetition:** Per-interaction samples plus a declared sequence window; sample count and run count are OPEN.
- **Expected output:** Input-to-visible-feedback latency, app-launch latency, frame-time distribution, missed/dropped frames, jitter, CPU/GPU/memory use and panel/input power where measurable. Host/QEMU results cannot prove physical touch or panel latency.

#### WKL-005 — Voice telephony and call handling

- **Scope:** `HARDWARE_DEPENDENT`.
- **Purpose:** Measure call setup, call-state transitions and sustained call resource/energy behavior for the declared market/operator configuration.
- **Preconditions:** Selected modem/voice path, operator or approved call-network fixture, SIM/eSIM profile, audio route, signal/RF conditions and test counterpart must be identified.
- **Procedure and markers:** Separate outgoing, incoming, answer, reject, hold/wait, route-change and teardown flows. Capture request, network/call-state and user-visible readiness markers.
- **Duration/repetition:** Each call scenario requires its own declared call window, repetition count and network reset policy; all remain OPEN until the test fixture and market profile exist.
- **Expected output:** Setup and transition latency, call-state errors/drops, audio-route transition, CPU/RAM, wakeups, radio behavior and measured energy. Modem/IMS/operator behavior must be distinguished from TALKEN userspace behavior.

#### WKL-006 — Emergency communication and caller-location exercise

- **Scope:** `HARDWARE_DEPENDENT`.
- **Purpose:** Verify the declared emergency communication and location path under authorized conditions.
- **Preconditions:** Approved operator/lab procedure, qualified counterpart or simulator, declared market and device configuration, safety controls and permission to use the test network.
- **Procedure and markers:** Follow only the approved test procedure for call initiation, network response, location availability/update and termination. Do not place casual live emergency calls or substitute ordinary network tests for emergency-call evidence.
- **Duration/repetition:** Defined by the approved lab/operator procedure; OPEN until the market and test authority are identified.
- **Expected output:** Traceable call-state and location events, timing, failure/degraded states, network/fixture identity and retained lab evidence. A software-only simulation must be labelled as simulation.

#### WKL-007 — Messaging, notification and contact lookup

- **Scope:** `MANDATORY_V1_CANDIDATE`.
- **Purpose:** Measure a representative personal-communication path and its effect on foreground work and idle energy.
- **Preconditions:** Synthetic contacts/messages, pinned application/service versions, defined storage state and controlled network or local test counterpart.
- **Procedure and markers:** Exercise contact lookup, message creation/commit, send/receive where supported, notification delivery, open/read and background-to-foreground transition. Keep local storage timing separate from network delivery timing.
- **Duration/repetition:** Event-bounded message and notification cases; message-set size, arrival schedule and repetitions are OPEN.
- **Expected output:** Lookup/commit/delivery/notification latency, CPU/RAM, storage writes/flushes, wakeups, network activity and privacy-safe logs. Use synthetic content only.

#### WKL-008 — Cellular, Wi-Fi and network connectivity

- **Scope:** `HARDWARE_DEPENDENT`.
- **Purpose:** Characterize attach, connected idle, scanning, data transfer, weak-signal behavior and handover for selected radios.
- **Preconditions:** Record selected radio, supported band/RAT, operator/AP, channel, signal level, traffic endpoint, security mode, location/attenuation setup and coexistence state.
- **Procedure and markers:** Keep cellular attach, Wi-Fi association, connected-idle, scan, transfer, weak-signal and handover as separately identified profiles. Record request, association/registration, usable-connectivity and transfer completion markers.
- **Duration/repetition:** Per-profile observation and transfer windows; traffic volume, window and repetitions are OPEN and depend on the declared radio configuration.
- **Expected output:** Attach/association and handover latency, throughput/latency distributions, reconnect/failure counts, radio state, CPU/RAM, wakeups and physical energy where measurable. RF claims require suitable controlled physical evidence.

#### WKL-009 — Bluetooth discovery, pairing and accessory operation

- **Scope:** `OPTIONAL_V1_CANDIDATE`.
- **Purpose:** Evaluate discovery/pairing, reconnection, active accessory operation and idle scanning cost if Bluetooth is in scope.
- **Preconditions:** Pin controller, firmware, peer/accessory model, profile, RF environment and coexistence workload.
- **Procedure and markers:** Separate discovery, pairing, reconnect, active data/audio and idle-scan profiles; measure from user/system request to declared usable state.
- **Duration/repetition:** Per-profile scan/operation window and repetitions are OPEN.
- **Expected output:** Discovery/pairing/reconnect latency, failures, connection stability, radio activity, wakeups, CPU/RAM and energy where measurable.

#### WKL-010 — Audio playback, capture and route changes

- **Scope:** `HARDWARE_DEPENDENT`.
- **Purpose:** Measure audio startup, route transitions, sustained operation, idle cost and resource usage.
- **Preconditions:** Selected codec/amplifier/microphone/speaker path, ALSA/ASoC and userspace configuration, route, sample format, calibrated audio fixture and ambient/acoustic setup.
- **Procedure and markers:** Exercise playback, capture, notification mixing, earpiece/loudspeaker/headset route changes and call-audio handoff where supported. Mark stream request, first valid samples and stop/teardown.
- **Duration/repetition:** Per-route startup samples and declared sustained windows; duration and repeats are OPEN.
- **Expected output:** Startup/route latency, underrun/xrun/drop counts, CPU/RAM, wakeups, audio-path power and fixture measurements. Software loopback does not prove acoustic quality.

#### WKL-011 — Camera preview, capture and media processing

- **Scope:** `HARDWARE_DEPENDENT`.
- **Purpose:** Measure camera activation, preview, capture, encoding, persistence and sustained thermal/resource behavior.
- **Preconditions:** Selected sensor/ISP/lens, driver/firmware, camera pipeline, resolution/frame-rate profile, storage state, lighting and thermal environment.
- **Procedure and markers:** Separate camera open, first frame, stable preview, still capture, video start/stop, encode and durable media commit. Record preview/encode settings and concurrent workload.
- **Duration/repetition:** Frame/capture sample counts and sustained recording window are OPEN and must be defined per selected module.
- **Expected output:** Startup/first-frame/capture latency, frame drops, encode throughput, CPU/GPU/RAM/DMA use, storage writes, thermal behavior and physical energy. Image quality requires a separate calibrated image-quality procedure.

#### WKL-012 — GNSS, location and motion/environmental sensors

- **Scope:** `HARDWARE_DEPENDENT`.
- **Purpose:** Measure sensor discovery/activation, acquisition, sampling, batching, delivery and inactive-state cost.
- **Preconditions:** Selected sensors/receiver, antenna and placement, driver/provider version, calibration, mounting/orientation, sky/RF environment and assistance-data state.
- **Procedure and markers:** Separate cold/warm GNSS acquisition, steady tracking, sensor sampling, batch delivery, subscription cancellation and transition to inactive state. Preserve source, timestamp, accuracy/uncertainty and calibration metadata.
- **Duration/repetition:** Acquisition observation, sample windows and environmental repeats are OPEN and depend on the declared test environment.
- **Expected output:** Time-to-first-fix where applicable, sample timing/drop rate, delivery latency, wakeups, CPU/RAM, active/idle energy and source/quality metadata. Controlled physical conditions are required for location/sensor performance claims.

#### WKL-013 — Application lifecycle and application resource isolation

- **Scope:** `MANDATORY_V1_CANDIDATE`.
- **Purpose:** Measure application launch, foreground/background transitions, installation/update/removal and resource containment.
- **Preconditions:** Pin application/runtime versions, package size, cache state, app permissions, app population, storage headroom and resource-control configuration.
- **Procedure and markers:** Exercise install, first launch, warm launch, background, resume, update and removal as separate cases. Include an explicitly identified competing workload when testing resource isolation.
- **Duration/repetition:** Per-transition samples and package-size profiles are OPEN.
- **Expected output:** Launch/transition/install latency, CPU/RAM/PSS, I/O and bytes written, process count, wakeups, resource-limit events and impact on protected system services.

#### WKL-014 — Suspend, resume and wake-source behavior

- **Scope:** `MANDATORY_V1_CANDIDATE`.
- **Purpose:** Measure entry/exit reliability, resume latency, wake attribution and energy in supported low-power states.
- **Preconditions:** Exact board/PMIC/kernel/firmware or emulator identity, declared state, allowed wake sources, inhibitor set, battery/charger state and background work.
- **Procedure and markers:** Request the state transition; record request, entry confirmation, wake event, resumed-service readiness and user-visible readiness. Exercise each approved wake source separately before combined cases.
- **Duration/repetition:** State dwell time, settle period and wake repetitions are OPEN and must be explicit for each state.
- **Expected output:** Entry success/failure, time-to-state, resume/readiness latency, wake reason, spurious wakeups, residency and measured energy. QEMU cannot validate physical suspend, PMIC behavior or device leakage.

#### WKL-015 — System update, reboot, health gate and recovery

- **Scope:** `MANDATORY_V1_CANDIDATE`.
- **Purpose:** Measure update resource cost and validate the software update/recovery workflow.
- **Preconditions:** Identified development/release image, update payload digest, slot/state, network/storage conditions, test-only signing material and explicitly isolated recovery fixture.
- **Procedure and markers:** Separate payload retrieval, verification, staging, reboot, health evaluation, successful activation and controlled rollback/failure recovery. Inject faults only under an approved non-production test procedure.
- **Duration/repetition:** Payload sizes, transfer conditions and fault-case repetitions are OPEN.
- **Expected output:** Stage/verify/boot/readiness timing, CPU/RAM, storage writes, energy, slot/state transitions, rollback result and artifact/provenance records. P0 credentials and artifacts must not be represented as production signing evidence.

#### WKL-016 — Storage transactions, backup, restore and erasure

- **Scope:** `MANDATORY_V1_CANDIDATE`.
- **Purpose:** Measure durable application/service data operations and maintenance costs without conflating software tests with flash qualification.
- **Preconditions:** Declared storage medium/filesystem or virtual storage model, dataset, transaction size, encryption state, free-space level and cache/flush policy.
- **Procedure and markers:** Exercise representative read/write/update/delete transactions, explicit commit/flush, export, restore and reset/erasure flows. Distinguish acknowledgment from the documented durability point.
- **Duration/repetition:** Dataset size, operation mix, transaction count and recovery repeats are OPEN.
- **Expected output:** Operation/commit latency, throughput, bytes written, flush/fsync behavior, integrity checks, CPU/RAM and recovery outcome. Emulator tests do not prove controller cache behavior, flash endurance or physical power-loss safety.

#### WKL-017 — Resource pressure and degraded operation

- **Scope:** `MANDATORY_V1_CANDIDATE`.
- **Purpose:** Confirm that foreground responsiveness and essential system functions degrade predictably rather than failing unpredictably under contention.
- **Preconditions:** Declared resource limits, protected service set, synthetic app/workload, memory/storage pressure method, thermal/network condition and recovery criteria.
- **Procedure and markers:** Increase one pressure source at a time (CPU, memory, storage, I/O or provider availability), then run approved combined cases. Record pressure onset, user-visible degradation, recovery and any service restart.
- **Duration/repetition:** Pressure level, hold window, escalation steps and repetitions are OPEN and must be bounded with safe-abort criteria.
- **Expected output:** PSI/resource counters where available, OOM/reclaim events, latency/tail latency, service health, restart/recovery, storage integrity and protected-service availability. Never disable security, privacy, safety or data-integrity controls to improve a result.

#### WKL-018 — Long-duration mixed-use and idle soak

- **Scope:** `MANDATORY_V1_CANDIDATE`.
- **Purpose:** Detect cumulative resource growth, wakeup amplification, service instability, storage churn and degradation across a representative usage cycle.
- **Preconditions:** Versioned workload mix, synthetic owner/app data, fixed software/artifact identity, declared network/radio profile, ambient environment and device power/charging state.
- **Procedure and markers:** Repeat the approved mix of idle, shell, app, communication and maintenance activities; include idle periods and scheduled events. Capture periodic snapshots and final state without changing the workload mid-run.
- **Duration/repetition:** Total soak window, cycle count, sample interval and independent run count are OPEN; they must be justified for the defect class being investigated.
- **Expected output:** Resource/time series, leak/growth trends, crashes/restarts, wakeups, storage writes, thermal/power history, task success and final data-integrity checks.

### 4.4 Catalogue completion boundary

This draft establishes workload identity, scope candidates and the minimum procedure fields. It does **not** yet satisfy the complete benchmark acceptance criteria in #153: duration/repetition values, detailed procedure revisions, calibrated fixture definitions, executable test cases and baseline evidence still require domain-owner and Verification/QA work.

No `TC-PERF` identifiers or rows are added to `tests/traceability.csv` by this catalogue alone. That registry accepts only real maintained tests or approved analysis/inspection records. Catalogue entries must not be counted as implemented tests, executed coverage or passed requirements.


## 5. Budget architecture

### 5.1 Top-down and bottom-up

Budgets are created in two directions:
- Top-down: product-level envelope derived from intended usage, ergonomics, battery capacity, thermal safety, UX and lifecycle goals.
- Bottom-up: measured subsystem and service consumption under representative workloads.

A budget is valid only when both views reconcile. The remaining margin is explicit and reserved for kernel, compositor, radio stack, security controls, diagnostics, transient peaks, platform variation and growth. There must be no double counting or silent use of system reserve by optional apps.

Each allocated budget record includes: identifier, workload, metric and units, target or envelope, maximum/average distinction, measurement conditions, owner, subsystem allocations, safety margin, test procedure, result, revision, and exception/risk. Numeric target fields remain OPEN until approved evidence exists.

### 5.2 Resource classes

Resources must be divided into:
- protected platform reserve for kernel, shell, authentication, essential communication, power, security and update/recovery;
- critical interactive allocation;
- core user-service allocation;
- bounded per-app allocations;
- deferrable/background allocation;
- diagnostic and maintenance allowance with strict caps;
- transient peak reserve for startup, call setup, camera and updates.

No app or optional service may starve the protected reserve. A system service is not automatically unlimited; its own growth must be observable and bounded.

### 5.3 CPU and scheduling

The platform shall define foreground, interactive, critical, normal, background and idle/maintenance priorities. The selected Linux scheduler, cgroups v2, cpusets, CPU weight, utilization clamps and scheduler features are candidates to evaluate on the target kernel; none is assumed available without BSP validation.

CPU-intensive work must be cancellable or yieldable when practical. Busy polling is prohibited for ordinary control paths when event-driven notification is available. Interrupt affinity, IRQ storms and driver workqueue behavior are measured as part of subsystem integration.

Real-time scheduling policies are restricted. Any SCHED_FIFO/SCHED_RR or equivalent privileged execution must document the deadline, worst-case execution time, blocking behavior, priority inversion controls, watchdog interaction and test evidence. It must not be used as a cosmetic latency fix.

### 5.4 Memory and process limits

Memory accounting must distinguish app RSS/PSS where meaningful, shared pages, file cache, kernel slab, DMA/device buffers, compositor/GPU allocations and reserved/contiguous pools. The device must monitor memory pressure without confusing reclaimable cache with unrecoverable exhaustion.

Cgroups v2 is the accepted evaluation direction for app/service resource control. Per-class limits, memory.high/max, CPU/I/O control and OOM behavior depend on selected kernel and runtime integration. Critical system services require protected reserves, not just higher priority. OOM actions must identify a victim class and preserve authentication, call/telephony and trusted recovery functions wherever physically possible.

Memory budgets include peak transitions: app launch, camera preview, image decode, browser-like content, app installation, OTA, update unpacking and diagnostics bundle creation. Unbounded caches, duplicate media buffers and uncontrolled service copies are prohibited.

### 5.5 Storage and I/O

Storage budgets include writes per workload, write amplification where measurable, small random writes, metadata churn, fsync/flush behavior, log volume, temporary files, app updates and database checkpoints. Writes that wake storage from low-power states must be justified.

Diagnostics, metrics, indexing and background maintenance must be bounded and deferrable. Storage-full handling follows SPEC/30; logging caps follow SPEC/27. The OS must preserve sufficient operational headroom for authentication, update/recovery and critical transactional work; exact reserve size is a platform measurement and remains OPEN.

### 5.6 Display, interaction and graphics

The target display pipeline must measure touch-to-visible-feedback, frame pacing, dropped frames, animation consistency, display-on transition, compositor scheduling, GPU/CPU load, memory bandwidth and panel power. Resolution, refresh rate, brightness and always-on display options remain hardware/product decisions, not assumed capabilities.

UI feedback must not wait for non-essential background operations. Expensive content should progressively render or expose bounded progress. Animation and high-refresh behavior should reduce under low battery, thermal pressure or explicit reduced-motion/accessibility policy without breaking semantic state or accessibility.

### 5.7 Radio, audio, camera and sensors

Radio workloads must include connected idle, paging, weak signal, scanning, handover, transmit peaks, Wi-Fi/Bluetooth coexistence and background network policy. Audio must include idle route, playback, capture, calls, route changes and wakeup behavior. Camera tests include preview, ISP, encode, still/video, save and thermal sustain. Sensors/location include sampling rate, batching, wakeups, fusion and background permission cases.

The subsystem owner must publish both active and idle costs, including the cost of remaining initialized. A subsystem that is not in use should enter the lowest supported safe power state. Software power estimates must be distinguished from actual board-level current/energy measurements.

## 6. Thermal and sustained performance

Peak benchmark results must not hide thermal throttling, reduced battery performance, surface temperature or long-term degradation. Sustained tests shall include representative enclosure and ambient conditions on actual hardware. The thermal safety authority can override user performance profiles and shall be independent of app-level preference.

A performance profile may trade performance for energy or thermal headroom, but must be explicit, reversible and observable. The system shall not increase charging, CPU or radio activity beyond hardware safety limits in order to meet a benchmark. No thermal comfort or skin-temperature claim is made without applicable standards and measurement evidence.

## 7. Measurement methodology

### 7.1 Benchmark run record

Every benchmark execution shall emit a structured record linked to the corresponding workload and test-case revision. At minimum, preserve:

- workload ID, catalogue revision, procedure revision and scope state;
- test-case ID and exact requirement IDs, when a real test case exists;
- source commit, build-input manifest, kernel configuration, firmware, userspace/package versions and artifact digest;
- board and revision, SoC/platform identity, device configuration or exact emulator machine/version and virtual devices;
- fixture, instrument identity, calibration state/date and measurement connection point where applicable;
- ambient temperature and other relevant environmental conditions;
- battery state/health, charger/power-supply state, screen state/brightness/refresh, radio/operator/RF and network conditions;
- app/service set, synthetic dataset identity, cache/storage state and background workload;
- start/end markers, warm-up/settle period, measurement window, sample interval and repetition/invalid-run policy;
- raw measurement references, structured result, summary, logs/traces, analysis-tool revision and known deviations.

A result without sufficient configuration and artifact identity is not a comparable baseline. Do not overwrite raw evidence when recalculating summaries; retain the source and record the analysis revision.

### 7.2 Metric contract

Each metric must define a unit, source, sampling/collection method, start and end events, aggregation and evidence boundary. Apply only the metrics supported by the workload and environment.

| Metric family | Required reporting |
|---|---|
| Latency and responsiveness | Named event pair, unit, sample count and distribution. Report p50/p95/p99 where the sample set supports them, plus maximum or bounded worst-case observations where relevant. Keep input-to-visible feedback distinct from process/API completion. |
| CPU and scheduling | CPU time/utilization, run-queue or scheduling delay where available, core/frequency residency when supported, competing workload and attribution limitations. |
| Memory | Per-process RSS/PSS where meaningful, peak/high-water values, shared pages, reclaimable cache, kernel/slab, DMA/device buffers and compositor/GPU pools separately. Do not sum overlapping accounting sources. |
| Storage and I/O | Bytes read/written, operation mix, latency distribution, queue/flush/fsync behavior, metadata churn and free-space/cache state. |
| Wakeups and background activity | Wakeup count and reason, IRQ/timer/source attribution where available, time in active/idle states and the workload component responsible. |
| Energy and power | Energy per declared workload and average/peak/transient power, with the measurement point, instrument, calibration, sampling and uncertainty. Software counters alone are not physical battery-energy evidence. |
| Thermal and sustained behavior | Ambient and measured device/board/surface sensor locations, temperature history, throttling/residency and workload phase. Physical thermal claims require the applicable physical fixture and evidence level. |
| Display and interaction | Input event, first visible response, frame-time distribution, missed frames, animation state, brightness/refresh profile and whether input/panel hardware is physically present. |
| Radio and network | Radio/RAT/band/operator/AP, signal and attenuation conditions, association/registration/handover markers, traffic endpoint, throughput/latency and radio state. |
| Audio, camera and sensors | Selected route/module/profile, initialization and teardown markers, underrun/drop/sample/frame metadata, processing load, wakeups and physical instrument/fixture data where required. |

Percentiles are not meaningful when the sample count or sample independence is insufficient. Report the sample count and raw distribution; label a small-sample result exploratory instead of manufacturing statistical confidence.

### 7.3 Duration, repetitions and uncertainty

The concrete test procedure must predeclare:

1. measurement window or event-bounded completion rule;
2. warm-up and settle policy;
3. number of independent runs and within-run samples;
4. state reset/reinitialization between runs;
5. criteria for invalid runs and treatment of outliers;
6. aggregation, spread and uncertainty method.

Choose these parameters to match the workload and the variability being measured. Record the rationale. Do not discard inconvenient runs without a declared invalidation reason. A single successful run is not a repeatable baseline. Do not compare results collected with different reset, cache, battery, radio or environmental conditions unless the difference is the variable being studied.

### 7.4 Controlled conditions and comparability

- Use fixed and recorded build manifests, kernel configuration, firmware, application versions, board revision and test fixture.
- Define cold/warm state and clear-cache policy; never compare unlike initial conditions.
- Keep connected/disconnected, weak/strong signal, charging/battery and screen-on/screen-off profiles separate unless a combined scenario is intentional.
- Record network/operator/RF setup and do not compare unlike bands, RATs, channels, signal levels or traffic endpoints as the same workload.
- Record ambient temperature, device thermal starting state, battery state and charger/power-supply condition.
- Pin synthetic test inputs, application population and background service activity.
- Record measurement instrument calibration and uncertainty for physical power, thermal, acoustic, RF and display measurements.
- Use the same workload and analysis revision for regression comparisons; otherwise document the migration and avoid a false before/after claim.

### 7.5 Instrumentation overhead

Diagnostics, tracing, profilers, logging and metrics can change scheduling, memory pressure, storage writes, wakeups, power and latency.

For each instrumentation profile:

- identify enabled collectors, sampling rates, buffer sizes and retention;
- compare a declared low-overhead run with the instrumented run under the same workload and initial conditions;
- report CPU, RAM, storage, wakeup and energy deltas where measurable;
- identify dropped events, sampling gaps and observer effects;
- keep diagnostic configuration separate from production configuration.

Do not subtract an assumed fixed overhead from measurements. Report the observed effect and its uncertainty. Instrumented data may explain behavior but must not be presented as an uninstrumented product result.

### 7.6 Evidence level and claim boundary

Every result must be labelled by its actual environment and claim boundary:

- **Static/host:** validates source/configuration logic or host-executable software behavior only.
- **QEMU/emulator:** validates the named virtual machine and software image behavior; virtual peripherals do not establish physical component behavior.
- **Development board:** validates only the exact board revision, attached components, firmware and measurement setup recorded in the evidence.
- **Integrated handset:** validates the exact assembled device configuration and tested conditions.
- **HIL/lab/qualification:** identifies the approved fixture, lab procedure, calibrated instruments and applicable qualification method.

Host/QEMU results may establish software regression baselines for CPU/RAM/latency within that environment. They do not validate battery energy, physical idle leakage, RF performance/exposure, acoustic quality, panel power, touch hardware, physical thermal behavior, flash-controller durability or hardware suspend states. Never promote a lower-level result into a higher-level claim without new evidence.

### 7.7 Data handling and retained evidence

Use synthetic contacts, messages, credentials and media. Do not capture real owner content, subscriber identifiers, location histories or secrets in benchmark logs. Minimize and redact diagnostic data in accordance with SPEC/21 and SPEC/27.

Retain the workload/procedure revision, input dataset identity, exact artifact/configuration manifest, raw measurements, structured results, analysis scripts and output, logs/traces, calibration details, deviations and review disposition. Retention duration and access policy follow the controlled artifact policy in SPEC/25–27; this section does not create a separate retention period.


## 8. Acceptance and regression policy

A workload catalogue entry is ready for domain review when its purpose, scope state, preconditions, procedure outline, expected output and evidence boundary are explicit. A benchmark is ready for execution only when its concrete procedure also supplies duration, repetition, reset policy, metric contracts, fixtures/instrumentation, safe-abort conditions and artifact identity. An unfilled field blocks execution; it is not an invitation to assume a default.

A performance baseline is accepted only when:
- the workload and procedure revisions are fixed and reproducible;
- the run record contains enough configuration to compare like with like;
- repetitions and uncertainty are appropriate to the measured variation;
- diagnostic overhead and measurement limitations are reported;
- the evidence level supports the exact claim being made;
- requirement mapping references a real test or approved analysis/inspection record;
- the accountable owner and Verification/QA reviewer accept the method and evidence;
- any numeric threshold has a documented rationale and explicit approval.

A regression is a statistically and practically meaningful deterioration against a comparable baseline, not every noisy percentage change. Release thresholds require an owner, rationale, measurement repeatability, applicable hardware/software configuration and exception expiry. **No numeric product-level latency, memory, energy, thermal, battery-life or throughput target is established by this catalogue.**

If performance and safety/security conflict, safety and security win. If a target is missed, profile and isolate the bottleneck, revise architecture or transparently revise the product requirement—not silently disable security, diagnostics privacy, accessibility, data integrity or essential background operation.


## 9. Requirements

- **PERF-001** Every performance claim shall reference a versioned workload and measurement definition.
- **PERF-002** Every metric shall include units, start/end points, aggregation and environment.
- **PERF-003** Workloads shall distinguish cold, warm, foreground, background, idle and degraded conditions.
- **PERF-004** A v1 workload catalogue shall cover boot, unlock, shell, communication, media, radio, suspend, update and recovery.
- **PERF-005** Product budgets shall reconcile top-down envelopes with bottom-up measurements.
- **PERF-006** Each budget shall name an owner, allocation, margin, test and exception path.
- **PERF-007** Protected platform reserves shall be explicit and unavailable to ordinary apps.
- **PERF-008** Foreground interaction and critical communication shall have documented scheduling priorities.
- **PERF-009** Background work shall be cancellable, deferrable or yield under pressure where practical.
- **PERF-010** Busy polling shall require a documented reason and power/performance evidence.
- **PERF-011** Real-time scheduling privileges shall be restricted and justified by deadline analysis.
- **PERF-012** CPU accounting shall identify service/app ownership and measurement limitations.
- **PERF-013** Memory budgets shall include transient and device/kernel allocations where measurable.
- **PERF-014** App/service memory growth and pressure shall be observable and bounded.
- **PERF-015** OOM policy shall protect essential platform and recovery paths to the extent supported.
- **PERF-016** App and service resource controls shall be validated on the selected kernel/runtime.
- **PERF-017** Storage budgets shall include writes, metadata churn, flushes and background maintenance.
- **PERF-018** Diagnostics and telemetry overhead shall be included in CPU, RAM, storage, wakeup and energy budgets.
- **PERF-019** UI benchmarks shall measure input-to-feedback and frame pacing, not only average frame rate.
- **PERF-020** Accessibility settings and alternative input paths shall be included in performance tests.
- **PERF-021** Display profiles shall account for brightness, refresh, resolution and low-power states.
- **PERF-022** Radio benchmarks shall cover idle, scan, weak signal, handover and concurrent radio workloads.
- **PERF-023** Audio, camera and sensor benchmarks shall include initialization, active, idle and teardown costs.
- **PERF-024** Every major subsystem shall expose a justified inactive/low-power behavior.
- **PERF-025** Sustained tests shall detect thermal throttling and distinguish peak from sustained performance.
- **PERF-026** Thermal safety policy shall override user-selected performance profiles.
- **PERF-027** Battery, thermal, acoustic and RF claims shall be backed by appropriate physical test evidence.
- **PERF-028** Benchmark conditions shall identify board, firmware, build, network and fixture.
- **PERF-029** Results shall include repeated-run variation and uncertainty.
- **PERF-030** Diagnostic instrumentation overhead shall be quantified.
- **PERF-031** Baselines shall be comparable and versioned with traceable artifacts.
- **PERF-032** Release thresholds shall have an owner, rationale and approved measurement method.
- **PERF-033** Performance failures shall not be hidden by disabling security, privacy, accessibility or safety controls.
- **PERF-034** Quantitative product targets shall remain OPEN until prototype evidence supports approval.
- **PERF-035** Performance evidence shall be traceable to TST cases and release artifacts.

## 10. Open decisions

- SoC, CPU core count/frequency, GPU, NPU and memory topology.
- RAM capacity and protected reserve size.
- Display resolution, refresh rate, brightness and graphics target.
- Storage type, capacity, controller and endurance class.
- Numeric latency, throughput, energy, thermal, memory and boot targets.
- cgroups/scheduler features and target kernel support.
- v1 workload priority and app population.
- Profiling/benchmark tooling and calibrated instrumentation.

## 11. Related work

- Issues: #17, #26, #48, #54, #91, #103, #153 and #154.
- Related requirements: PWR, AUD, CAM, SNS, LOC, OBS, TST and REL.
- Next: SPEC/30 — Storage, Persistence and Data Integrity.
