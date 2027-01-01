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
- SPEC/30 owns storage persistence, transaction durability, storage exhaustion and media-fault semantics; this document measures resource cost and pressure without redefining those guarantees.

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

- Catalogue revision: **0.2.0-draft**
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

### 4.2 Workload profile and performance-specific procedure contract

A WKL entry is a stable workload-family and measurement contract. It is not, by itself, a maintained test case or a benchmark execution record. [SPEC/26 §6.1](26-testing-strategy-quality-assurance-and-verification-engineering.md#6-test-case-and-execution-record) owns the canonical test-case definition; [SPEC/26 §6.2](26-testing-strategy-quality-assurance-and-verification-engineering.md#6-test-case-and-execution-record) owns the common execution metadata. A repeatable benchmark must use those records and add only the performance-specific fields defined here. Do not create a parallel test-case or run-record schema in SPEC/29.

Each workload profile shall identify the following workload-level information:

| Field | Required content |
|---|---|
| Identity | Stable workload ID, catalogue revision, profile name/revision and current scope state. |
| Purpose and candidate requirements | User-visible or system behavior being evaluated and the candidate requirement IDs it informs. Requirement links remain subject to the dedicated traceability review; a candidate link is not an executed test mapping. |
| Initial state and comparison boundary | The state that distinguishes this profile from other profiles, the variables held constant and the conditions that make two results comparable. |
| Operating-state classification | For each profile, explicitly mark cold/warm, foreground/background and idle/degraded conditions as applicable. Record a reason when a dimension does not apply; absence of a tag is not an implicit NOT APPLICABLE. Keep unlike state combinations separate for comparison. |
| Performance-specific measurement contract | Metric families, units, event markers, sampling/aggregation approach and the environment/evidence level needed to support the intended claim. |
| Dependencies and limitations | Required subsystem, hardware, market, operator, fixture or software capabilities; known limitations and unsupported claims. |
| Ownership and review | Accountable domain role, Verification/QA review role and approval state. Role labels do not appoint named maintainers or decision authorities. |

Before a profile is used as a repeatable benchmark, it must have a maintained, versioned test case under SPEC/26 §6.1. That test case supplies the complete preconditions, configuration, fixture/equipment, inputs, exact execution steps, expected results, timeout, cleanup, safe-abort behavior, evidence requirements, dependencies and review state. The corresponding execution must use the common SPEC/26 §6.2 record.

The performance-specific extension to those records must preserve, where applicable:

- workload ID, catalogue revision, profile identity/revision and scope state;
- the workload-specific initial state and comparison boundary;
- exact performance start/end markers and their event/clock sources;
- warm-up/settle condition, measurement window, sample interval, independent-run structure and invalid-run policy;
- metric collection configuration, aggregation and evidence boundary;
- instrumentation/profile configuration and the measured observer effect;
- raw measurement references, analysis-tool revision, uncertainty and result summary.

The common source/build/artifact, hardware/software, environment, fixture/instrument, operator, status, raw-evidence and deviation fields remain governed by SPEC/26 §6.2. They are not redefined or replaced here.

**Duration and repetition remain OPEN for the workload families in this draft.** Each concrete test case must set them using a workload-specific rationale before execution. No implicit duration, repetition count, warm-up period or statistical threshold is assumed here. Until the SPEC/26 test case and performance-specific fields are complete and reviewed, the workload is a catalogue entry, not an executable benchmark. Exploratory measurements must be labelled exploratory and must not become a regression baseline.

A workload may have multiple profiles (for example connected-idle and disconnected-idle) only when each profile defines its own initial state, conditions, procedure and comparison boundary. Results from different profiles must not be combined as if they were equivalent.

### 4.3 Initial v1 workload inventory

The following inventory is the first reviewable catalogue baseline. Scope states are provisional candidates and must be confirmed against product scope, market and hardware decisions. Every row inherits the required record in §4.2; unfilled duration/repetition fields block benchmark execution.

#### WKL-001 — Boot and system readiness

- **Scope:** `MANDATORY_V1_CANDIDATE`.
- **Purpose:** Measure the path from power-on or reset to explicitly named readiness milestones.
- **Preconditions:** Record cold-power-off versus warm-reboot state, boot-attempt history, storage state, image identity and attached virtual/physical devices.
- **Test environment:** Select one evidence class per run: host/static, named QEMU/emulator, exact development-board revision, or exact integrated-handset configuration. Pin the virtual machine or physical fixture and record its software/firmware identity. A physical power-on claim requires a physical start marker; a VM-start timestamp is not a substitute.
- **Initial state and profiles:** Keep cold-start and warm-reboot runs separate. For cold start, declare the powered-off condition, power-source/battery state and any retained state. For warm reboot, begin from a declared ready or locked state and record pending update/recovery activity. Do not combine results from different initial states.
- **Procedure and event markers:**
  1. Select and document one T0 source for the claim: an externally observable power-on/reset event for a physical cold-start measurement, or the declared VM-start/reboot event for an emulator run. Do not label a software log timestamp as physical power-on.
  2. Record separately sourced intermediate markers for bootloader entry/handoff, kernel entry, first userspace execution, core-services readiness, shell readiness and (only for a declared profile) owner-authenticated/interactively-usable readiness.
  3. Each readiness marker must reference its authoritative boot, service-health, shell or identity/session state source. If no authoritative marker exists, mark that milestone OPEN rather than inferring it from an unrelated log message.
  4. Use monotonic timestamps for software intervals. If the physical T0 source and software markers use different clocks, document the synchronization method and uncertainty; otherwise report the intervals separately.
  5. End a milestone interval at its own marker. Do not report one undifferentiated “boot time” for milestones with different meanings.
- **Units and metrics:** Report milestone latency in milliseconds and preserve raw timestamps. Collect CPU time/utilization, memory high-water/accounting categories, storage reads/writes and wakeups only with their source and attribution limitations recorded. Report distributions only when the sample count supports them.
- **Duration/repetition:** Event-bounded. The number of independent cold starts and warm reboots, reset/settle policy and invalid-run rules remain OPEN in the procedure revision; execution is blocked until they are justified and reviewed.
- **Expected output:** Per-profile and per-milestone latency samples/distributions, missing or failed milestones, boot failures/retries, critical-path timestamps, CPU/memory/storage/wakeup observations, raw marker references and deviations. Cold and warm results remain separate.
- **Artifact identity:** Use the common benchmark run record in §7.1, including exact source/build manifest, artifact digest, firmware, test tooling and environment identity. Do not create a parallel record schema here.
- **Evidence level and limitations:** Host/QEMU evidence applies only to the named software/virtual environment. It cannot prove physical power-rail-to-ready latency, board firmware timing, panel/touch readiness, energy or physical suspend behavior. Development-board and integrated-handset claims apply only to the recorded hardware revision and setup.
- **Dependencies and approval:** Requires stable definitions for the relevant boot and service-readiness milestones, plus the selected boot/firmware/software artifact for the chosen evidence class. Platform/boot domain review and Verification/QA approval are required; named approvers remain OPEN under the project governance work.
- **Candidate PERF relationships:** See §4.5. These are workload-design associations for review, not test mappings or verification evidence.

#### WKL-002 — First setup, owner enrollment and unlock

- **Scope:** `MANDATORY_V1_CANDIDATE`.
- **Purpose:** Measure first-run setup and the normal locked-to-usable owner journey without exposing personal data.
- **Preconditions:** State whether the profile is absent, newly created, locked or already enrolled; use synthetic test identities and data; record credential and key-provider test boundaries.
- **Test environment:** Use a declared host/emulator or physical evidence class and pin the shell, Identity & Profile, Authentication and session-related software versions. Any physical secure-input, secure-element or production authentication claim requires its own approved hardware/environment evidence; an emulator fixture remains synthetic software evidence.
- **Initial state and profiles:** Keep first setup, owner enrollment, first unlock, repeated unlock and any recovery flow as separate profiles. Record whether the owner profile is absent, partially provisioned, enrolled-and-locked or otherwise in a declared state. A clean-profile reset must be reproducible and must use disposable synthetic identities.
- **Procedure and event markers:**
  1. For first setup, define T0 as the first recorded setup action accepted at the declared input boundary. Record each setup transition separately and the first corresponding visible feedback.
  2. For owner enrollment, record the enrollment request, the authoritative Authentication Service result where applicable, and the authoritative Identity & Profile state transition/commit. The exact service event or interface revision must be cited by the procedure; if no suitable event is exposed, that endpoint remains OPEN.
  3. For unlock, define T0 at the declared unlock-request/input boundary. Record authentication completion separately from the later session/shell state in which the owner can actually use the device. Do not treat credential acceptance as proof that the whole device is ready.
  4. For recovery, define a separate scenario and failure precondition. No fault injection or recovery claim is permitted until the corresponding safe procedure and expected state are approved.
  5. Correlate software timestamps using a monotonic clock. Record input-to-visible-feedback as a separate interval from service/authentication and owner-ready intervals.
- **Units and metrics:** Report each phase and end-to-end latency in milliseconds. Where relevant, record CPU time/utilization, process memory (RSS/PSS where meaningful), system/kernel/device memory, storage writes/flushes, wakeups and failed/retried state transitions. Preserve the distinction between UI feedback, authentication result, profile-state commit and usable-session readiness.
- **Duration/repetition:** Per-flow and event-bounded. The number of clean-profile setup/enrollment runs, first-unlock runs, repeated-unlock runs and recovery repetitions remains OPEN. Define reset and invalid-run rules before execution; do not substitute arbitrary retry counts.
- **Expected output:** A phase-by-phase timing record, first-feedback and owner-ready latency, state-transition outcome, failures/retries, resource observations and privacy-safe diagnostics. Never retain credentials, secrets, biometric material, real owner data or raw identity payloads.
- **Artifact identity:** Use the common benchmark run record in §7.1 and identify the synthetic fixture/data revision. Keep test-only credentials and key-provider boundaries explicit; do not identify them as production signing or authentication evidence.
- **Evidence level and limitations:** P0/emulator results can validate only the synthetic software workflow actually exercised. They do not establish production credential security, secure-element/TEE behavior, physical secure input, production owner enrollment or production authentication readiness.
- **Dependencies and approval:** Requires stable shell, Identity & Profile, Authentication and session readiness/state contracts, plus an approved synthetic test fixture. Identity/authentication and UX domain review, Security review where security boundaries are exercised, and Verification/QA approval are required. Named approvers remain OPEN.
- **Candidate PERF relationships:** See §4.5. These are workload-design associations for review, not test mappings or verification evidence.

#### WKL-003 — Screen-off idle and connected/disconnected idle

- **Scope:** `MANDATORY_V1_CANDIDATE`.
- **Purpose:** Characterize the energy and resource cost of an otherwise idle phone.
- **Preconditions:** Define screen-off state, battery state, radio state, SIM/network presence, notification schedule, background-service set, sync policy and ambient conditions. Keep connected-idle and disconnected-idle as separate profiles.
- **Test environment:** Physical board or integrated handset for battery/rail energy claims, with the measurement point, power source, instrument identity and calibration recorded. Host/QEMU may be used for software wakeup, timer, CPU or service-activity observations only; it cannot establish physical idle power or battery drain.
- **Initial state and profiles:** Define a connected-idle profile for each selected radio/network configuration and a separate disconnected-idle profile. Record actual attach/association or disconnected state, signal/operator/AP conditions where applicable, battery/charger state, display-off confirmation, owner/session state, background service set and pending work. Do not combine profiles or change unrelated conditions between comparisons.
- **Procedure and event markers:**
  1. Establish and verify the selected idle profile. Record all configured notification, sync and maintenance activity; use synthetic data and a fixed schedule.
  2. Wait for the declared settle condition. T0 is the start of the measurement window after that condition is met, not the time at which screen-off was requested.
  3. During the window, record synchronized power/energy samples where physically instrumented, wakeup/IRQ/timer reasons, CPU residency/utilization, radio state/activity, memory and storage writes. Record any user interaction, state transition or unexpected network event as a deviation.
  4. T1 is the predeclared measurement-window end. Record the final device/radio state and any pending work; do not silently discard wakeups or maintenance events that occurred during the window.
  5. Keep suspend/resume out of this workload; its state-entry, dwell and wake behavior is covered separately by WKL-014.
- **Units and metrics:** Where physically measured, report average/peak/transient power in watts and energy in joules or watt-hours, with the exact measurement point and uncertainty. Report wakeups as counts and rates over the declared window, CPU residency/utilization, memory in bytes using non-overlapping accounting, and storage writes in bytes/operations. Software counters and battery-percentage changes are not substitutes for calibrated physical energy evidence.
- **Duration/repetition:** Time-window benchmark. Window length, settle criterion, sample interval, number of independent runs, reset/recharge policy and treatment of external events remain OPEN and must cover the relevant maintenance/wakeup behavior before execution.
- **Expected output:** Separate connected/disconnected result sets with time series and summary statistics for power/energy where measurable, wakeup counts/reasons, CPU residency, memory, radio activity, storage writes, state transitions, interruptions and measurement uncertainty.
- **Artifact identity:** Use the common benchmark run record in §7.1 and retain the exact battery/power configuration, radio/network profile, fixture and calibration references.
- **Evidence level and limitations:** Emulator results are limited to software behavior. Physical idle-energy, modem paging, RF, battery leakage and board power-state claims require the relevant physical hardware and measurement setup. Do not infer deep-suspend behavior from screen-off idle.
- **Dependencies and approval:** Depends on selected battery/PMIC/radio configuration, the approved power-state policy, controllable background activity and a calibrated measurement path for physical energy. Power/platform and relevant radio-domain review plus Verification/QA approval are required. Any physical battery/thermal test must follow the approved safety procedure; named approvers remain OPEN.
- **Candidate PERF relationships:** See §4.5. These are workload-design associations for review, not test mappings or verification evidence.

#### WKL-004 — Shell, display and interaction responsiveness

- **Scope:** `MANDATORY_V1_CANDIDATE`.
- **Purpose:** Measure whether common interactions feel immediate and remain consistent under representative load.
- **Preconditions:** Pin shell/build, display mode, brightness, refresh configuration, input device/controller, app set, cache state and background load.
- **Test environment:** Select host/QEMU, development-board or integrated-handset evidence according to the claim. Record input device, display/controller/panel identity, compositor and shell versions, display profile and measurement instrumentation. Virtual input/display devices must be identified as virtual.
- **Initial state and profiles:** Begin from a declared shell-ready, owner/session and display state. Keep home navigation, Settings opening, app launch, touch/physical-input action, scrolling and animation as separately identified interaction profiles. Record whether app launch/cache state is cold or warm and hold background load and display settings constant within a comparison. Where accessibility settings or alternative input paths are selected product capabilities, include separate profiles for the applicable settings/input path; do not imply that an unselected capability is part of v1.
- **Procedure and event markers:**
  1. Execute a versioned, deterministic input sequence using a declared input source. Define T0 at one specific boundary (for example controller event, kernel input event or compositor-delivered event) and keep that boundary unchanged within a result set.
  2. Define the corresponding feedback endpoint as the first frame/presentation that visibly reflects that input. Record the compositor/presentation event used. A compositor submission timestamp is a software-pipeline marker, not proof that photons reached a physical display.
  3. For app launch, record the launch request, process/application readiness and first presented interactive frame as separate milestones; do not collapse process creation into user-visible launch completion.
  4. For scrolling and animation, record frame production/presentation timestamps and the expected frame cadence for the pinned display profile. Record dropped/missed frames and interruptions.
  5. If a physical touch-to-photon claim is required, use an approved external/physical measurement method and document its synchronization and uncertainty. Do not infer it from virtual input or compositor timestamps.
  6. For each accessibility/alternative-input profile selected by product scope, repeat the same declared user task with the relevant input and feedback path, and report it separately from the default profile. Do not assume equivalence between input modalities.
- **Units and metrics:** Report input-to-feedback and app-launch intervals in milliseconds; frame intervals/frame time in milliseconds; dropped/missed frames as counts and rates over the declared sequence. Record CPU/GPU utilization, memory/buffer use and panel/input power only where the environment can support those measurements. Report refresh/brightness/input mode with every result.
- **Duration/repetition:** Per-interaction samples plus a declared sequence window. Sample count, sequence length, independent run count, warm/cold reset policy and invalid-run rules remain OPEN. Do not report p95/p99 or claim stable tail latency when the sample size or independence does not support it.
- **Expected output:** Per-profile input-to-visible-feedback and launch milestone distributions, frame-time distribution, missed-frame/jitter observations, resource usage, power observations where measurable, raw event/presentation references and deviations. Software presentation results and physical panel/input results must be reported separately.
- **Artifact identity:** Use the common benchmark run record in §7.1, including shell/compositor, app, input/display firmware or virtual device and analysis-tool identity.
- **Evidence level and limitations:** Host/QEMU can show software pipeline trends for the named virtual devices. It cannot prove physical touch-controller latency, panel scanout/photon latency, optical response, panel power or integrated-device smoothness. Do not compare different refresh/display profiles as if they were equivalent.
- **Dependencies and approval:** Depends on stable shell/input/display readiness and presentation markers, a pinned app/input sequence, and an available measurement path for the chosen claim. Shell/UX and platform display/input review plus Verification/QA approval are required; named approvers remain OPEN.
- **Candidate PERF relationships:** See §4.5. These are workload-design associations for review, not test mappings or verification evidence.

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
- **Purpose:** Characterize attach, connected idle, scanning, data transfer, weak-signal behavior, handover and selected concurrent-radio power/performance behavior.
- **Preconditions:** Record the selected radios and supported combinations, band/RAT, operator/AP, channel, signal/attenuation level, traffic endpoint, security mode, firmware/driver, board and antenna/enclosure configuration. State which radios are transmitting, receiving, scanning, connected-idle or in a low-power state.
- **Single-radio profiles:** Keep cellular attach/registration, Wi-Fi association, connected-idle, scan, transfer, weak-signal and handover as separately identified profiles. Record request, association/registration, usable-connectivity and transfer-completion markers.
- **Concurrent-radio profiles:** For each combination selected by the actual hardware/product scope, define a separate profile and comparison boundary. Candidate combinations are drawn from SPEC/15 §13.1 and Issues #17/#26: cellular transmit with Wi-Fi 2.4 GHz traffic; cellular transmit with Bluetooth activity/audio; Wi-Fi with Bluetooth coexistence; cellular with GNSS reception; Wi-Fi scan/association with GNSS acquisition; Bluetooth discovery/scan with Wi-Fi traffic; NFC activity with other selected radios; and multi-band cellular combinations only where the modem supports simultaneous operation. This is a candidate test matrix, not a requirement that every combination be implemented or enabled.
- **Procedure and markers:** Establish each selected single-radio baseline, then exercise the declared concurrent combination without changing unrelated conditions. Record the request and usable-state marker for each participating radio, traffic start/end, network handover or reconnect events, and any radio arbitration/coexistence state exposed by the platform. Keep each combination as its own profile; do not average different combinations together.
- **Metrics:** Report attach/association/handover and usable-connectivity latency, throughput/latency and packet/error behavior where available, per-radio state/activity, CPU/memory, host wakeups, average and peak/transient power, and energy at a documented physical measurement boundary where measurable. Record signal, band, channel, traffic and simultaneous-radio conditions. Attribute RF errors and radio-service failures separately where possible.
- **Duration/repetition:** Per-profile observation and transfer windows; traffic volume, concurrent activity window, settle policy and independent repetitions remain OPEN and must be justified for each selected radio combination.
- **Expected output:** Separate single-radio and concurrent-profile results, including throughput/latency changes under concurrency, attach/handover/failure observations, radio activity, CPU/memory, wakeups, measured energy and uncertainty. The RF front-end/coexistence, receiver-desense, blocking, spurious-emission, antenna and RF-exposure evidence remains governed by SPEC/15 §13 and its verification plan; this workload does not replace Issue #88 qualification.
- **Candidate domain relationships:** PWR-033..PWR-037 and RAD-016/RAD-019 as applicable to selected radios and product scope. These are candidate associations only; actual radio states, combinations and RF verification remain owned by SPEC/15 and the selected hardware review.
- **Evidence boundary:** Host/QEMU may validate only named software/network-path behavior. Physical radio energy and simultaneous RF behavior require the selected hardware, representative antenna/enclosure and controlled RF setup. WKL-009 and WKL-012 retain their own Bluetooth and GNSS domain procedures; their inclusion as a participant in a WKL-008 concurrent profile does not promote an optional or unselected capability to v1.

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

#### WKL-019 — Charging, external power and battery charge behavior

- **Scope:** `HARDWARE_DEPENDENT`.
- **Purpose:** Characterize external-input negotiation, system load while externally powered, battery charge behavior, charging energy/time, telemetry validity and safe policy transitions.
- **Preconditions:** Identify the exact battery/cell-pack revision and condition, charger/power-path/PMIC, board and enclosure revision, input connector, source and cable, supported charging protocol/profile, firmware/kernel/build, starting battery state and temperature, ambient condition, and configured product charge policy. Record whether a fuel-gauge value is estimated, stale, invalid or unknown; a displayed SoC percentage is not a calibrated reference measurement.
- **Test environment:** Physical target hardware and an approved electrical/thermal fixture are required for input power, battery current/energy, charge termination, charger protection and charging safety claims. Host/QEMU may validate only software policy and state-machine behavior using a clearly synthetic supply/gauge model; it cannot establish charge rate, electrical safety, physical thermal response or battery efficiency.
- **Initial state and profiles:** Keep powered-off charging (only where supported), screen-off/connected-idle charging, suspend charging (only where supported), interactive-use charging, and controlled source attach/removal or negotiated-input changes as separate profiles. A profile must state screen behavior, connectivity/radio state, foreground task, background services, battery starting condition, input-source capability and thermal starting state. Keep charge-limit/full-charge management profiles separate and include them only where required by selected market rules or an approved product decision.
- **Procedure and event markers:**
  1. Verify the approved source/cable/connector and the selected cell/charger operating conditions before connecting power. Record the source capability and the negotiated input contract where the selected interface provides one.
  2. Begin synchronized external-input and battery/system measurements before the declared attach/negotiation event. Record source attach, input acceptance/negotiation completion, charger state, charge-current onset and the authoritative system/Power Manager state separately.
  3. Define each profile's end event explicitly: a predeclared reference charge interval, charge-policy transition, full-charge termination, user-selected limit (where in scope), safe test stop or approved fault-response endpoint. Do not use the word “full” without identifying the authoritative hardware/gauge event and its validity.
  4. For interactive-use charging, record the foreground workload and system load alongside external-input and battery measurements. Separate energy entering the device from energy consumed by the system and net battery charge; do not infer charging efficiency from a single input-to-battery ratio that ignores concurrent system load.
  5. Exercise source removal/re-attachment, reduced input capability or temperature-related derating only under the approved safe procedure and supported hardware conditions. Record the transition to battery supply, charger state and any integrity/readiness impact.
  6. Where the hardware supports charging with Linux/user space unavailable, use a separate physical test to verify that protection, charge termination and required thermal behavior remain effective without software policy running. Do not substitute a software simulation for this evidence.
- **Units and metrics:** Record external input voltage/current/power/energy; battery voltage/current and charge/discharge direction; system load/major rail power where accessible; charge time over a declared reference interval; charge/discharge energy and efficiency only where the measurement boundary supports a valid calculation; battery/charger/device temperature; input negotiation and fault/derating events; and SoC/SoH/cycle telemetry quality against controlled references. Average, peak and transient input/current measurements are distinct. Use calibrated instruments and explicit uncertainty; do not double-count input and subsystem-rail energy.
- **Duration/repetition:** Charge interval, starting/ending reference state, settle conditions, independent repetitions, battery rest/reset/conditioning policy and invalid-run criteria remain OPEN until the selected pack, charger, gauge and fixture are known. Charge duration and repetition must be profile-specific; no universal time, input power or battery threshold is assumed.
- **Expected output:** Per-profile input and battery time series, negotiated input state, charge-state transitions, reference-interval charge time/energy, system-load observations, thermal history, telemetry validity/accuracy, interruptions/derating/fault responses, uncertainty and artifact/fixture identity.
- **Safety and policy boundary:** Hardware charger and independent battery protection enforce cell, source and thermal safety. Power Manager owns product-level charge/power policy and uses validated platform telemetry; the UI is a client, not a safety authority. Market-specific charge-limit/full-charge behavior is conditional on the applicable requirements in SPEC/14 and must not be generalized to every market. All physical charging/fault tests require the approved battery/electrical safety procedure.
- **Dependencies and approval:** Requires selected cell/pack, charger/power-path, fuel-gauge, connector/source and platform interfaces; physical measurement-point/instrument design; supplier limits; enclosure/thermal context; applicable target-market requirements; and a reviewed safe test procedure. Power, battery/charging, hardware safety and Verification/QA domain review are required; named owners/approvers remain OPEN.
- **Candidate PERF relationships:** PERF-001, PERF-002, PERF-003, PERF-005, PERF-018, PERF-025, PERF-026, PERF-027, PERF-028, PERF-029, PERF-030, PERF-031 and PERF-034 as applicable. These are workload-design associations only, not test mappings or evidence.
- **Candidate power relationships:** PWR-011, PWR-012, PWR-013, PWR-015, PWR-018..PWR-028, PWR-030..PWR-032 as applicable. EU charge-limit/full-charge behavior is conditional on the applicable market requirements; the workload does not make those features universal.

### 4.4 Catalogue completion boundary

**Catalogue revision history:**

- `0.1.0-draft` — initial WKL-001–WKL-018 workload catalogue introduced by PR #183.
- `0.2.0-draft` — adds WKL-019 for charging/external-power and extends WKL-008 with candidate concurrent-radio profiles in PR #184. This remains a draft catalogue revision, not product-scope approval or an execution-ready benchmark plan.

This draft establishes workload identity, scope candidates and the minimum procedure fields for WKL-001–WKL-019. WKL-008 now includes candidate concurrent-radio profiles, and WKL-019 separately covers charging/external-power behavior. These additions do **not** satisfy the complete benchmark acceptance criteria in #153: duration/repetition values, detailed procedure revisions, calibrated fixture definitions, executable test cases and baseline evidence still require domain-owner and Verification/QA work.

No `TC-PERF` identifiers or rows are added to `tests/traceability.csv` by this catalogue alone. That registry accepts only real maintained tests or approved analysis/inspection records. Catalogue entries must not be counted as implemented tests, executed coverage or passed requirements.


### 4.5 Candidate workload-to-requirement relationships

The table below records which existing PERF requirements a workload family is expected to inform. It is a design/coverage review aid only: a relationship does not mean that a requirement is verified, a test case exists, a capability is approved for v1, or a traceability mapping may be added. Workload relationships remain conditional on each profile's selected scope and evidence level.

The common workload-contract requirements apply across the catalogue: PERF-001, PERF-002, PERF-003, PERF-004, PERF-018, PERF-028, PERF-029, PERF-030, PERF-031 and PERF-034 apply to WKL-001–WKL-019 as relevant to the metric and profile. PERF-035 applies only when a maintained TST case and release-artifact evidence exist; the catalogue alone does not satisfy it. The per-requirement table calls out the principal workload families for the other PERF requirements.

| Requirement | Principal workload relationships | Review finding |
|---|---|---|
| PERF-001 | WKL-001–WKL-019 | Existing §4.1–§4.3 provide stable workload/profile identity; concrete measurement definitions still belong to reviewed procedures. |
| PERF-002 | WKL-001–WKL-019 | Existing §7.2 defines units, source, event pair, aggregation and evidence boundary; each executable procedure must bind these to its actual markers. |
| PERF-003 | WKL-001–WKL-019 | Clarified by the operating-state classification added to §4.2. State dimensions are recorded as applicable, not forced into irrelevant profiles. |
| PERF-004 | WKL-001–WKL-019 | Inventory covers boot, unlock, shell, communication, media, radio, suspend, update and recovery; scope labels remain candidates, not feature approval. |
| PERF-005 | WKL-001–WKL-019 | Workloads provide bottom-up service/subsystem observations for §5.1, including charging behavior in WKL-019; no product envelope or budget value is approved by this catalogue. |
| PERF-006 | — (budget record, not a workload family) | §5.8 defines the versioned budget-record and approval contract for the workload, owner, allocation, margin, test and exception fields. Issue #154 remains open until measured evidence and named approval satisfy that contract. |
| PERF-007 | WKL-002, WKL-004, WKL-013, WKL-015, WKL-017 | These exercise startup, interactive, application, update and pressure paths that consume or depend on protected reserves; reserve values remain OPEN. |
| PERF-008 | WKL-002, WKL-004–WKL-007, WKL-010, WKL-013, WKL-015, WKL-017, WKL-018 | Foreground and critical-path observations inform scheduling priority; priority policy is specified in §5.3, not inferred from one benchmark. |
| PERF-009 | WKL-003, WKL-007–WKL-009, WKL-011–WKL-013, WKL-015–WKL-018 | These include background, idle, media, app and maintenance activity; defer/yield behavior must be checked under approved representative conditions. |
| PERF-010 | WKL-003, WKL-008, WKL-009, WKL-012, WKL-014, WKL-018, WKL-019 | Idle, scanning, sensors, charging attach/state transitions and wake-source profiles can expose polling/wakeup cost; implementation claims still require source inspection and target evidence. |
| PERF-011 | WKL-005, WKL-006, WKL-010, WKL-011 | Call, emergency, audio and media paths may expose deadline-sensitive work; a workload result does not itself justify a privileged real-time policy. |
| PERF-012 | WKL-001–WKL-019, where CPU attribution is available | §7.2 requires CPU time/utilization and attribution limitations; per-service/app attribution is not assumed where the environment cannot provide it. |
| PERF-013 | WKL-001–WKL-019, where memory is relevant and measurable | §5.4 and §7.2 cover transient, shared, kernel, DMA/device and graphics accounting; avoid summing overlapping sources. |
| PERF-014 | WKL-002, WKL-004, WKL-007, WKL-013, WKL-017, WKL-018 | Lifecycle, pressure and soak profiles inform app/service growth and pressure behavior; actual bounds remain dependent on selected platform/runtime. |
| PERF-015 | WKL-002, WKL-004–WKL-007, WKL-013, WKL-015, WKL-017, WKL-018 | These exercise essential paths under startup, communication, update and pressure; OOM victim policy must preserve approved critical functions. |
| PERF-016 | WKL-013, WKL-017, WKL-018 | Application isolation and resource-control behavior can be evaluated only against the selected kernel/runtime; no control mechanism is selected by this mapping. |
| PERF-017 | WKL-002, WKL-007, WKL-011, WKL-013, WKL-015–WKL-018 | Setup, messaging, media, app lifecycle, update, storage and pressure profiles expose I/O, flush, metadata and background-write costs. |
| PERF-018 | WKL-001–WKL-019 | Instrumentation overhead is a cross-cutting measurement property; compare declared low-overhead and instrumented profiles under comparable conditions as specified in §7.5. |
| PERF-019 | WKL-002, WKL-004, WKL-007, WKL-013 | Unlock/setup feedback, shell interaction, notification interaction and app launch inform input-to-feedback and frame-pacing measurements. |
| PERF-020 | WKL-002, WKL-004, WKL-007, WKL-013 | Accessibility and alternative-input profiles are now explicitly called out in WKL-004 where those capabilities are selected; do not infer unapproved v1 scope. |
| PERF-021 | WKL-003, WKL-004 | Screen-off/idle power and interactive shell/display behavior inform brightness, refresh and low-power display profiles. |
| PERF-022 | WKL-003, WKL-005–WKL-009, WKL-015, WKL-018 | The inventory covers connected idle, call/communication, radio attach/scan/handover, the selected concurrent-radio profiles in WKL-008, Bluetooth, update transfer and mixed-use network behavior. |
| PERF-023 | WKL-005, WKL-009–WKL-012 | Call/Bluetooth audio, audio path, camera pipeline and sensor/GNSS workflows cover initialization, active, idle and teardown behavior to the extent each capability is selected. |
| PERF-024 | WKL-003, WKL-008–WKL-012, WKL-014, WKL-018 | Idle and inactive-state behavior is represented; subsystem-specific low-power states still depend on selected hardware and domain contracts. |
| PERF-025 | WKL-005, WKL-008, WKL-010, WKL-011, WKL-013, WKL-015, WKL-017–WKL-019 | Sustained call/radio/media/app/update/pressure/soak and charging profiles can expose throttling; physically meaningful thermal claims require physical evidence. |
| PERF-026 | WKL-003, WKL-005, WKL-008, WKL-010, WKL-011, WKL-017–WKL-019 | Thermal-pressure, charging and sustained workloads can exercise the safety-priority boundary; thermal policy must remain authoritative over benchmark performance. |
| PERF-027 | WKL-003, WKL-004, WKL-005, WKL-006, WKL-008, WKL-010–WKL-012, WKL-014, WKL-018–WKL-019 | Physical-device evidence is required for battery/charging/energy, thermal, acoustic, RF/antenna, display/touch, camera/imaging, GNSS/location and physical-sensor claims. SPEC/12 and SPEC/14–SPEC/18 retain subsystem-specific criteria; SPEC/26 governs evidence level and verification method. |
| PERF-028 | WKL-001–WKL-019 | §7.1 and SPEC/26 §6.2 provide environment, build, board/emulator, firmware, network and fixture identity fields. |
| PERF-029 | WKL-001–WKL-019 | §7.3 requires repeated-run structure, variability and uncertainty; numeric run counts remain OPEN until justified in procedure revisions. |
| PERF-030 | WKL-001–WKL-019 | §7.5 defines observer-effect measurement; no assumed fixed overhead may be subtracted. |
| PERF-031 | WKL-001–WKL-019 | §7.4 and §8 define comparability, versioning and regression boundaries; baselines cannot be created from incomplete catalogue entries. |
| PERF-032 | — (release policy, not a workload family) | §8 already requires owner, rationale, repeatability and approved measurement method for thresholds. Release approval and exception ownership remain separate governance work. |
| PERF-033 | WKL-001–WKL-019 (global guardrail; WKL-017 is the explicit pressure family) | §8 prohibits hiding regressions by disabling security, privacy, accessibility, data-integrity or safety controls. A passing workload cannot waive that guardrail. |
| PERF-034 | WKL-001–WKL-019 | §1 and §8 keep numeric targets OPEN until supported by platform and workload evidence and explicit approval. |
| PERF-035 | WKL-001–WKL-019, only after maintained TST cases and artifacts exist | SPEC/26 owns test IDs and execution evidence. No PERF rows are added to `tests/traceability.csv` by this catalogue review. |

#### Requirement review outcomes

- **Adequately represented in the current architecture:** PERF-001, PERF-002, PERF-004–PERF-019 and PERF-021–PERF-034 have a corresponding catalogue, budget, subsystem, measurement or acceptance-policy location. This is specification-level coverage, not verification evidence.
- **Clarified in this increment:** PERF-003 now has explicit profile-state classification; PERF-020 is reflected in WKL-004 through conditional accessibility/alternative-input profiles.
- **Keep separate from workload IDs:** PERF-006 and PERF-032 concern budget records and release-threshold governance, not benchmark families; they remain relevant to #154 and §8.
- **Physical-evidence boundary clarified:** PERF-027 explicitly enumerates physical-device claim classes; subsystem-specific criteria remain in SPEC/12 and SPEC/14–SPEC/18, while SPEC/26 governs evidence level and verification method.
- **Not yet traceable to executed tests:** PERF-035 cannot be satisfied by the WKL relationship table. No test case, executed result or evidence reference is created here.

## 5. Budget architecture

TALKEN uses workload-based, multidimensional resource budgets. A budget is an engineering constraint tied to a workload and a measurable resource; it is not a chipset benchmark score, a generic “lightweight” label, or an arbitrary fixed number.

The model separates product/platform capacity, protected operating headroom, workload demand, enforceable allocations and measured residual margin. It must be reconciled independently for each resource dimension. CPU time, memory capacity, storage bandwidth, energy and thermal headroom MUST NOT be collapsed into one composite score.

### 5.1 Top-down and bottom-up

Budgets are established in two directions and reconciled per resource dimension.

- **Top-down capacity and envelope:** After the relevant hardware/platform is selected, record the usable capacity and non-negotiable constraints for the exact configuration: firmware and reserved-memory regions, kernel/driver and device allocations, CPU topology and supported operating points, storage/controller capabilities, battery and power-path characteristics, display/radio/media domains, and applicable thermal/safety limits. These inputs establish a platform envelope; they are not inferred from a nominal product specification.
- **Bottom-up demand:** Measure the fixed platform baseline and the incremental demand of services, applications and representative WKL profiles. Include normal idle, active, background, concurrent, degraded, startup/update and sustained conditions where applicable. Attribute demand to the authoritative service/process/device owner only to the degree the measurement source supports.
- **Reconciliation:** Compare the product envelope with fixed platform costs, protected reserves, workload allocations, concurrent peaks, measurement uncertainty and explicit margin. A budget is feasible only when required workloads fit without borrowing from safety, integrity or protected-platform reserves.
- **Conflict resolution:** If the envelope does not reconcile, identify the conflicting workloads and resource dimensions. Revise product scope, architecture, implementation or the proposed target through the proper decision authority. Do not hide the conflict by silently shrinking a protected reserve, removing required background behavior, weakening security/accessibility/safety, or assuming future hardware capacity.

The top-down envelope, bottom-up observations and remaining margin MUST be visible separately. A measured average does not replace peak/high-water analysis; a single worst-case sample does not automatically become a product target. Statistical treatment and uncertainty follow §7 and SPEC/26. Until the hardware/platform and representative measurements are known, allocations and numerical limits remain OPEN.

### 5.2 Resource classes

The following classes organize accounting and policy. They are not a mandated process tree, cgroup layout, Unix identity model or one-daemon-per-service architecture.

- **Platform-fixed and non-app-accounted costs:** Firmware/secure reservations, kernel and driver baseline, reserved/CMA/DMA regions, device/GPU/display buffers and other allocations that are not fully controlled as ordinary user processes. Account for these before distributing controllable application/service capacity; do not silently treat them as free memory.
- **Protected platform reserve:** Minimum capacity and headroom required for kernel/platform operation, trusted control paths, authentication/session integrity, power policy, essential communication, security and trusted update/recovery. Ordinary apps and optional background work MUST NOT consume this reserve by default.
- **Critical interactive allocation:** Capacity for shell/input response, owner-visible interaction and other explicitly critical foreground work above its protected baseline.
- **Core service allocation:** Bounded operating capacity for selected user-facing services and their required dependencies. A service is not unlimited merely because it is part of the system.
- **Per-application allocation:** Explicit, bounded resource policy for each application class or application instance, consistent with its granted capabilities and lifecycle state.
- **Deferrable/background allocation:** Work that can be paused, cancelled, batched, rate-limited or resumed later, including indexing, optional synchronization, media analysis and non-urgent maintenance.
- **Diagnostics and maintenance allowance:** Bounded capacity for logs, metrics, tracing, profiling, crash handling, update preparation and support tasks. Detailed diagnostic profiles require a declared purpose, authorization, duration and measured overhead.
- **Transient/concurrency headroom:** Capacity for short-lived peaks and combinations such as boot, unlock, app launch, camera startup, call setup, package/update staging and recovery. It is not a permanent allowance that background work may occupy.

A class may have different limits or protection semantics for CPU, memory, I/O, wakeups and energy. A class label alone does not create a guarantee: the budget record must state the resource dimension, enforcement or observation mechanism, and evidence level.

### 5.3 CPU and scheduling

The platform shall define foreground, interactive, critical, normal, background and idle/maintenance priorities. The selected Linux scheduler, cgroups v2, cpusets, CPU weight, bandwidth controls, utilization clamps and other scheduler features are candidates to evaluate on the target kernel; none is assumed available or accepted without BSP/configuration validation.

CPU accounting must distinguish process/service CPU time, run-queue or scheduling delay, core/frequency residency and system/kernel/interrupt work where measurable. Record the CPU topology, effective frequency/operating point, thermal state and competing workload; utilization percentages from unlike CPU configurations or frequency states are not directly comparable.

CPU-intensive background work must be cancellable or yieldable when practical. Busy polling is prohibited for ordinary control paths when event-driven notification is available. Interrupt affinity, IRQ storms, kernel threads and driver workqueue behavior must be included where they materially affect the claimed workload.

Real-time scheduling policies are restricted. Any SCHED_FIFO/SCHED_RR or equivalent privileged execution must document the deadline, worst-case execution time, blocking behavior, priority-inversion controls, watchdog interaction, authorized caller and test evidence. A high priority or CPU quota MUST NOT be used as a cosmetic latency fix or as a substitute for a defensible deadline analysis.

### 5.4 Memory and process limits

Memory accounting must distinguish, where measurable and non-overlapping:

- physical memory and firmware/secure/reserved regions;
- kernel, driver, slab and page-table costs;
- per-process anonymous memory and RSS/PSS/USS where meaningful;
- shared mappings and file/page cache, with reclaimability stated;
- socket and other kernel-accounted memory;
- DMA, CMA, contiguous and device-specific buffers;
- compositor, GPU, camera and display allocations;
- protected reserves, transient peaks and unallocated headroom.

Do not add RSS, PSS, cgroup totals, file cache, shared pages, GPU/DMA counters or reserved-memory reports when they overlap. State the accounting source and attribution boundary. A process-only sum is not a complete device memory budget; conversely, reclaimable cache must not be represented as permanently unavailable memory.

The usable-memory envelope must be derived from the exact platform configuration after firmware, secure, kernel, device and other fixed reservations are identified. Protected memory values and app/service ceilings remain OPEN until workload evidence and platform memory accounting exist.

Cgroups v2 is the accepted evaluation direction for app/service resource control, not yet a finalized deployment layout. Candidate memory controls include:
- `memory.low` as best-effort reclaim protection;
- `memory.min` as stronger reclaim protection subject to ancestor limits and overcommit consequences;
- `memory.high` as a throttle/reclaim-pressure boundary rather than a hard allocation ceiling;
- `memory.max` as a hard memory-cgroup limit that can invoke memory-cgroup OOM handling.

These controls have different semantics. Overcommitting protected memory can defeat the intended reserve and cause global pressure/OOM; a high or max limit does not guarantee a workload's latency or successful allocation. Controller coverage does not automatically include every firmware, kernel, DMA, secure, GPU or device allocation. The exact controls, kernel configuration and failure behavior must be verified on the pinned target.

Memory budgets must include peak transitions: app launch, camera preview/capture, image decode, compositor activity, app installation, OTA/update unpacking, diagnostics bundle creation and recovery. Unbounded caches, duplicate media buffers and uncontrolled service copies are prohibited. OOM and reclaim policy must protect essential platform, authentication, critical communication and trusted recovery functions to the extent supported by the hardware and kernel; it must not be inferred from a cgroup limit alone.

### 5.5 Storage and I/O

Storage budgets include capacity headroom, bytes read/written, operation mix, latency distribution, queue depth, small random writes, metadata churn, write amplification where measurable, fsync/flush behavior, log volume, temporary files, app updates and database checkpoints.

The policy must distinguish:
- **capacity reserve:** space needed for normal operation, transactional work, update staging and trusted recovery;
- **throughput/IOPS policy:** the amount or relative share of device I/O a workload may consume;
- **latency and durability contract:** the operation's user-visible timing and documented commit/flush point.

A relative I/O weight is not a latency guarantee; a bandwidth/IOPS cap is not a durability guarantee. Candidate cgroup I/O controls (`io.weight`, `io.max`) depend on the pinned kernel, block device and supported I/O scheduling/throttling path. Their availability and behavior must be tested. Background maintenance, diagnostics, indexing and optional writes must be bounded and deferrable. Storage-full handling, transaction/commit durability, media-fault behavior and storage recovery remain governed by SPEC/30 alongside data ownership in SPEC/10 and system recovery in SPEC/28; logging caps follow SPEC/27. SPEC/29 measures storage resource demand and pressure but does not redefine persistence guarantees. A separate storage-specific architecture baseline and media/filesystem choice remain OPEN.

The system must preserve sufficient operational headroom for authentication, update/recovery and critical transactional work. Exact capacity reserves, write limits and performance targets remain OPEN pending storage selection, workload evidence and owner approval.

### 5.6 Display, interaction and graphics

The target display pipeline must measure touch-to-visible-feedback, frame pacing, dropped frames, animation consistency, display-on transition, compositor scheduling, GPU/CPU load, memory bandwidth and panel power. Resolution, refresh rate, brightness and always-on display options remain hardware/product decisions, not assumed capabilities.

UI feedback must not wait for non-essential background operations. Expensive content should progressively render or expose bounded progress. Animation and high-refresh behavior should reduce under low battery, thermal pressure or explicit reduced-motion/accessibility policy without breaking semantic state or accessibility. A software compositor timestamp is not physical touch-to-photon evidence.

### 5.7 Radio, audio, camera and sensors

Radio workloads must include connected idle, paging, weak signal, scanning, handover, transmit peaks, Wi-Fi/Bluetooth coexistence and background network policy. Audio must include idle route, playback, capture, calls, route changes and wakeup behavior. Camera tests include preview, ISP, encode, still/video, save and thermal sustain. Sensors/location include sampling rate, batching, wakeups, fusion and background permission cases.

The subsystem owner must publish both active and inactive/idle costs, including the cost of remaining initialized. A subsystem that is not in use should enter the lowest supported safe power state. Software power estimates must be distinguished from actual board-level current/energy measurements. Concurrent-radio, media, display and compute workloads must be represented where their interaction is relevant.

Energy budgets must state whether they measure energy per workload (joules or watt-hours), average power, peak/transient power, or a defined combination. Record the measurement boundary (battery input, system input or an identified subsystem rail), instrument/calibration, sampling and uncertainty under SPEC/06 §14 and SPEC/14 §13. Do not sum overlapping battery-input and subsystem-rail measurements or treat software counters/battery-percentage change as calibrated physical energy.

Thermal budgets must identify ambient and enclosure conditions, the physical sensor locations/source, starting thermal state, workload duration, temperature history, throttling/power-limit transitions and relevant user-contact observations. Safety trip points, battery temperature limits and thermal protection thresholds are established by the selected hardware/supplier and the responsible safety authority; SPEC/29 does not invent or relax them. Thermal Protection remains authoritative over every performance/power profile. A thermal budget may describe measured operating headroom and performance behavior, but it cannot authorize operation beyond an independent safety limit.

### 5.8 Budget record and approval contract

Every proposed or accepted resource budget must have a versioned record. At minimum, that record contains:

| Field | Required content |
|---|---|
| Identity and revision | Stable budget identifier and revision; separate record-lifecycle status under §8.1 from feasibility disposition under §5.14.1; change rationale and supersession/review relationship where applicable. |
| Ownership and authority | Accountable domain role, named owner when appointed, technical reviewer and decision approver. Role labels do not constitute appointments. |
| Workload and operating state | WKL ID/profile, cold/warm, foreground/background, idle/degraded state as applicable, and concurrent workload assumptions. |
| Resource and metric | Resource dimension, metric name, unit, measurement source, start/end or sampling definition, aggregation and uncertainty. |
| Budget form | Whether the value is a minimum protected reserve, maximum/ceiling, relative share/weight, rate/IOPS cap, energy/power envelope, latency envelope or another explicitly defined constraint. A weight, cap and reservation are not interchangeable. |
| Allocation and margin | Proposed/approved value or OPEN state, average-versus-peak semantics, allocated amount/share, transient headroom and explicit margin. Identify whether margin is measurement uncertainty, platform variation, growth allowance or a safety-controlled margin. |
| Evidence and test | Maintained SPEC/26 test/analysis/inspection reference, exact environment/artifact identity, raw evidence, result, limitations and required evidence level. A proposed WKL relationship is not evidence. |
| Enforcement and failure behavior | Selected or candidate kernel/platform mechanism, support/configuration evidence, owner that applies policy, expected behavior on breach/unavailability and observable signals. |
| Exception and review | Deviation/risk, rationale, mitigation, affected configurations, authorized approver and review/expiry condition. |

This record implements the Issue #154 acceptance requirement that every accepted budget has a workload, metric, owner, units, allocation, margin, test and evidence. An entry with an OPEN value, no named accountable owner/authorized approver, no comparable evidence or no valid approval remains a proposal; it is not an accepted product budget. Actual individual owners and gate authorities must be appointed through the project governance process. Unstaffed roles must remain explicitly unstaffed rather than being treated as approved.

### 5.9 Shared accounting, concurrency and margin

Resource accounting must avoid double-counting shared work and must distinguish fixed baseline cost from workload-incremental cost. Examples include shared service memory, file cache, compositor/GPU buffers, kernel networking buffers, battery-input power and overlapping subsystem-rail measurements. Each budget must state the chosen accounting boundary and how shared costs are attributed or kept in a separate shared-system pool.

Independent workload maxima must not simply be added when those maxima cannot occur together; nor may plausible simultaneous peaks be ignored. Define representative concurrency profiles and measure combinations such as shell interaction with background sync, call/audio with notifications, camera with storage writes, app install with diagnostics, and update/recovery with required system services. Use WKL-017/WKL-018 and domain-specific profiles where appropriate. Record both per-workload demand and the combined system peak.

Margin is explicit and cannot be used as a hidden allocation for optional work. Keep separate:
- measurement uncertainty and repeatability spread;
- platform/configuration variation;
- transient/concurrency headroom;
- lifecycle/growth allowance;
- independent electrical, battery and thermal safety margins.

Only the authority responsible for a margin may approve its use or revision. Performance optimization must not consume independent safety margins.

### 5.10 Resource-pressure response and authority boundaries

Resource arbitration must preserve the priority order already established in SPEC/06 §4.3: independent electrical/thermal protection; safe handling of critical battery; emergency communication and active critical telephony while safe; integrity-critical update/recovery/storage operations; owner interaction and foreground work; then deferrable background work. This section does not create a competing priority hierarchy.

When pressure is observed, the owning policy component should use bounded, reversible actions appropriate to the resource:
- defer, coalesce, rate-limit, cancel or yield noncritical background work;
- apply approved per-app/per-class controls and backpressure;
- reduce optional media/display/radio activity in accordance with the existing power and subsystem policies;
- reclaim caches or shed explicitly optional features before protected platform and integrity paths;
- enter an explicit degraded state and report the reason, affected capability and recovery condition;
- preserve bounded diagnostic evidence without allowing telemetry failure or log flooding to worsen the incident.

A pressure signal alone does not authorize an arbitrary process kill, permission bypass, data deletion, suspend transition or security-policy change. Memory pressure and OOM handling must follow the selected kernel and system reliability policy; critical service loss must trigger the documented recovery/degraded behavior, not an automatic destructive reset.

Authority remains with existing components: Power Manager owns device power profiles, suspend coordination and wakeup policy; Application Lifecycle Manager owns application lifecycle/resource policy; domain services own their own operations and data; Linux kernel/platform mechanisms enforce supported controls; independent hardware protection remains authoritative for safety. Diagnostics observes and records within its bounds but does not become the resource-policy authority. **No universal Resource Manager service, new per-feature daemon, or one-process-per-logical-service mapping is introduced by this section.** The logical-service/process boundary remains governed by SPEC/10.

### 5.11 Kernel control evaluation boundary

The implementation must evaluate resource controls on the exact pinned kernel and Yocto configuration. The following are candidates, not decisions that a particular controller, scheduler or hierarchy will be deployed:

| Resource | Candidate mechanism | Semantics and review constraint |
|---|---|---|
| CPU distribution | cgroup v2 `cpu.weight` | Relative distribution among active sibling groups; not a dedicated CPU reservation or deadline guarantee. |
| CPU bandwidth | cgroup v2 `cpu.max` | Upper bandwidth/quota limit over a period; may throttle work and harm latency if chosen without workload analysis. |
| CPU placement | cpusets/affinity and supported scheduler controls | Requires CPU-topology, interrupt, isolation and kernel/BSP validation; pinning is not automatically a performance improvement. |
| Memory protection | `memory.low`, `memory.min` | Best-effort versus stronger reclaim protection with ancestor constraints and overcommit consequences; protected values must not exceed the defensible parent/platform envelope. |
| Memory pressure/limits | `memory.high`, `memory.max` | Reclaim/throttling versus hard cgroup limit/OOM behavior; define victim, recovery and protected-service consequences before approval. |
| I/O distribution | `io.weight` | Relative distribution only where the selected device/scheduler path supports it; not a latency or durability guarantee. |
| I/O ceilings | `io.max` | BPS/IOPS throttling where supported; validate device semantics and impact on critical transactional work. |
| Pressure observation | PSI CPU/memory/I/O pressure signals where enabled | Observability of contention/stall pressure, not an allocation, hard limit or automatic policy decision by itself. |

The cgroup v2 controller semantics and availability vary with the pinned kernel, configuration, device and scheduler. The platform evaluation must record enabled controllers, delegation and hierarchy, process-to-control-group mapping, shared-resource attribution, kernel/device allocations outside the relevant controllers, and measured effects on the WKL profiles. Do not assume that every logical service maps to a process or that every process requires its own cgroup.

A control is accepted only after positive and negative tests show its actual effect, boundary behavior, observability, failure mode and interaction with the protected service set. Static presence of a cgroup file or a passing host test does not prove enforcement on the product target. Numeric values and the final control layout remain OPEN until platform selection, representative measurements and authorized review.

### 5.12 Workload-to-resource coverage and ownership matrix

This matrix translates the WKL inventory into candidate resource-budget coverage and the existing logical policy/domain owners. It complements §4.5, which maps workloads to PERF requirements; it does not replace the workload procedure, the SPEC/26 test record, domain requirements, or an approved budget.

**Coverage notation and interpretation**

- **Primary:** a principal resource or behavior dimension that the workload is expected to characterize when the profile is in scope.
- **Supporting:** a cross-cutting dimension to collect or correlate when relevant and measurable.
- **Conditional:** depends on selected capability, physical evidence class, or a specific claim.
- A dimension omitted from a row is not an implicit NOT APPLICABLE. Each concrete profile MUST explicitly state applicability and give a reason for every N/A field, following §4.2. A candidate relationship is not evidence that measurement instrumentation, a test case, a numeric allocation or an approved target exists.
- **Storage I/O** means block/filesystem activity and durability-related writes; network transfer and RF activity are separate dimensions. Do not combine network bytes with storage writes.
- Logical services listed below identify the existing domain authority or policy path, not a newly appointed human budget owner. Each accepted budget still requires an explicitly named accountable owner, reviewer and authorized approver under §5.8 and Issue #154.

| Workload | Primary budget coverage | Supporting / conditional coverage | Existing logical policy and domain ownership path |
|---|---|---|---|
| WKL-001 Boot and system readiness | CPU/scheduling; memory high-water and fixed platform memory; storage reads/writes; readiness latency | Energy/power only for a physical power-on/reset claim; wakeups and thermal context where relevant | Boot/firmware/kernel/platform domain; each service owns its readiness state; Diagnostics is observational. Power Manager owns power-state context, not boot-stage authority. |
| WKL-002 Setup, enrollment and unlock | CPU; process/system memory; profile/key storage I/O; phase and owner-ready latency | Wakeups and energy where measurable; privacy-safe diagnostic overhead | Identity & Profile Service owns profile state; Authentication Service owns credential outcomes; Key Broker owns key lifecycle; Session Manager owns interactive-session state. |
| WKL-003 Screen-off connected/disconnected idle | Physical energy/power; wakeup count/rate and reasons; CPU/device residency; selected radio idle state | Steady-state memory; storage writes; ambient/device thermal condition; background service activity | Power Manager owns product power and wake policy. Connectivity, Telephony, Bluetooth, Location, Sensor and Alarm domains report their own actual states and demands where selected. |
| WKL-004 Shell, display and interaction | Input-to-visible-feedback and frame pacing; CPU/GPU scheduling; compositor/display memory and buffers | Panel/input energy; thermal behavior under sustained interaction; accessibility/alternative-input profiles when selected | Shell/compositor/display/input domain owns presentation behavior; Session Manager owns interactive-session state; Application Lifecycle Manager owns application lifecycle policy. Power Manager supplies power-policy context. |
| WKL-005 Voice telephony and call handling | Call setup/state/route latency; CPU and memory; cellular/radio activity; call energy | Wakeups; audio-path power; sustained thermal behavior; network/operator variability | Telephony Service owns modem transport and active call-session state; Audio Policy Service owns audio routing/focus; Power Manager owns product power arbitration. Modem/operator behavior remains a separately identified provider boundary. |
| WKL-006 Emergency communication and caller-location exercise | Emergency-path state/latency and availability; cellular/radio and location-provider activity | CPU/memory; wakeups; energy/power and thermal context under approved lab conditions | Telephony Service owns call-session/transport state; Location Service owns location-provider state; Power Manager coordinates policy. Evidence requires the approved operator/lab procedure; ordinary app policy is not the emergency authority. |
| WKL-007 Messaging, notification and contact lookup | CPU/memory; storage transaction/flush I/O; lookup, commit and notification latency | Network transfer; wakeups; energy; background-to-foreground transition cost | Messaging Service owns durable message records; Contacts Service owns contacts; Notification Service owns notification delivery state; Telephony Service owns SMS transport state. Power Manager mediates wake policy. |
| WKL-008 Cellular, Wi-Fi and network connectivity | Radio/network states; attach/association/handover latency and transfer throughput; energy and transient power, including separate selected concurrent-radio profiles | CPU/memory; wakeups; thermal and coexistence effects; per-radio activity/error observations; storage I/O only where the workload writes data | Connectivity Service owns product-level connectivity policy; Telephony Service owns cellular modem state; Bluetooth/Location/NFC domains own their selected radio states; RF hardware/coexistence authority remains in SPEC/15. Power Manager owns product power policy. |
| WKL-009 Bluetooth discovery, pairing and accessory operation | Bluetooth scan/connection/active/idle energy; wakeups; discovery/reconnect latency | CPU/memory; RF coexistence; audio-path resources and power only for selected audio profiles | Bluetooth service/provider and controller/driver own their state; Power Manager owns product power coordination. Audio Policy Service participates only for audio routes. Bluetooth remains OPTIONAL_V1_CANDIDATE. |
| WKL-010 Audio playback, capture and route changes | Audio startup/route/stream latency; CPU/DSP and memory; audio-path energy; wakeups | Thermal/overcurrent state; xrun/underrun behavior; acoustic measurement under a calibrated physical fixture | Audio Policy Service owns product routing/focus; PipeWire/WirePlumber and ALSA/ASoC/codec layers implement the media path. Telephony Service retains call-session ownership. |
| WKL-011 Camera preview, capture and media processing | CPU/GPU/ISP; memory/DMA/buffers; storage writes; energy; sustained thermal behavior | Startup/frame/capture latency; wakeups; concurrent display/radio load; calibrated image quality as a separate domain procedure | Camera Service owns enumeration, authorized capture sessions and lifecycle; kernel media/ISP and selected sensor providers supply hardware behavior; durable media storage remains with its data owner. Power Manager coordinates policy. |
| WKL-012 GNSS, location and motion/environmental sensors | Sensor/GNSS active-versus-idle energy; wakeups; acquisition/sample/delivery timing; CPU/memory | RF conditions, batching/buffer behavior, thermal drift and concurrent-radio effects | Location Service owns location requests/provider arbitration; Sensor Service owns discovery/sampling/buffering; Power Manager coordinates power/wakeup policy. |
| WKL-013 Application lifecycle and application resource isolation | Per-app/class CPU; memory/process limits; storage I/O; lifecycle/launch latency | Wakeups and background energy; protected-service impact; install/update transient peaks | Application Lifecycle Manager owns app lifecycle/resource policy; kernel/cgroup controllers enforce only validated controls; domain services retain their own data and capability authority. |
| WKL-014 Suspend, resume and wake-source behavior | Physical/declared-state energy; suspend residency; wake counts/reasons; entry/resume/readiness latency | CPU/device residency; memory retention; radio state; failed/spurious wakeups | Power Manager owns suspend coordination and wake policy; kernel/platform implements the selected sleep state; each wake-source owner reports its state and constraints. |
| WKL-015 System update, reboot, health gate and recovery | CPU/memory peaks; storage/network I/O; phase/readiness latency; energy | Thermal behavior; wakeups; write/flush cost; rollback and recovery resource peaks | Update & Recovery Manager owns update authorization/status and recovery coordination; storage, network and critical services retain their own operations and durable state. |
| WKL-016 Storage transactions, backup, restore and erasure | Storage capacity/headroom; read/write/flush latency; bytes written and transaction durability; CPU/memory | Energy during I/O and recovery; cache/metadata effects; integrity across interruption | Each domain service remains authoritative for its durable data. Document & Storage Broker owns only its scoped document/file-handle contract; filesystem/controller provide storage behavior; Key Broker participates in key lifecycle where applicable. |
| WKL-017 Resource pressure and degraded operation | CPU/scheduler; memory/reclaim/OOM; storage/I/O pressure; foreground/critical latency; protected-service availability | Energy/wakeups; thermal state; provider/network degradation; recovery and integrity outcome | Application Lifecycle Manager owns app policy; Power Manager owns power/wakeup policy; kernel/platform enforces validated controls; domain services own operation state; SPEC/28 governs degraded/recovery behavior. Diagnostics observes and reports but does not enact policy. |
| WKL-018 Long-duration mixed-use and idle soak | Time-series CPU/memory growth; storage-write churn; wakeup rate; energy and thermal history; service stability/task completion | Mixed radio/media/app/display concurrency; instrumentation overhead; restart/recovery and data-integrity trends | Each participating domain service remains owner of its workload/state. Power Manager and Application Lifecycle Manager retain their respective policies. Diagnostics observes within its bounded budget and its observer effect is measured separately. |
| WKL-019 Charging, external power and battery charge behavior | Physical external-input and battery charge energy/current; charge-time over a defined reference interval; system load; charging state transitions and thermal behavior | CPU/memory while interactive; telemetry validity/SoC/SoH accuracy; source negotiation/removal; charge-policy behavior where market/product scope applies | Charger and independent battery protection hardware own electrical safety; Power Manager owns product-level charge/power policy and normalizes validated telemetry; hardware/power-path owners provide physical charge/input behavior. |

#### Applying the matrix to actual budget records

The matrix is a coverage index, not a single aggregate budget per WKL. One workload profile may require multiple separately owned budget records: for example, WKL-011 has distinct CPU/GPU, memory/DMA, storage-write, energy and thermal evidence boundaries; WKL-003 has physical energy, wakeup and radio-state observations that must not be collapsed into a single software counter.

For each selected WKL profile, the budget derivation MUST:

1. Select the applicable resource dimensions and record explicit N/A reasons for the rest.
2. Separate platform-fixed/shared demand from workload-incremental demand and attribute only what the measurement source can support, as required by §5.9.
3. Identify the existing logical policy owner and domain data/state owner without transferring one service's authority to another.
4. Identify the actual measurement source and evidence class. A service that owns a state is not automatically the calibrated measurement instrument or the owner of every budget dimension.
5. Create one or more versioned records under §5.8, each with a named accountable human owner, reviewer, authorized approver, allocation, margin, test and evidence.
6. Keep hardware-dependent and optional profiles conditional until the capability, platform, market and safe fixture are selected. In particular, WKL-005, WKL-006 and WKL-008..WKL-012 contain hardware-dependent or optional profiles; they must not be used to imply hardware selection or v1 capability approval.

The existing Power Manager and Application Lifecycle Manager remain policy authorities only within their specified domains. The subsystem services remain authoritative for their own state and data, and the kernel/platform enforces only controls demonstrated on the pinned target. No central service is inferred to own every resource dimension.

#### Cross-issue coverage and remaining work

- **Issue #17:** WKL-019 covers charging and external-power behavior; WKL-003/018 retain idle and mixed-use battery-life profiles, and WKL-008 covers selected concurrent-radio profiles. Battery/charger/fuel-gauge and independent-protection design remains in SPEC/06 and SPEC/14. No cell, PMIC, charge profile or battery-life target is selected.
- **Issue #26:** WKL-019 and WKL-008 require calibrated input/battery/rail and simultaneous-radio measurement for physical energy claims. The measurement-point diagram, shunts/telemetry access, analyzer bandwidth, sampling capability, synchronization, fixture, calibration and uncertainty remain hardware/verification outputs. Software telemetry, QEMU and battery-percentage change are not substitutes for calibrated battery/rail evidence.
- **Issue #48:** App-level CPU/memory/process/I/O allocations belong to the Application Lifecycle Manager policy path and validated kernel controls. Protected services, kernel/device memory outside cgroups, shared page cache, GPU/DMA and transient peaks must remain visible; a cgroup hierarchy or prototype enforcement is not selected here.
- **Issue #153:** WKL-019 adds one workload family, while WKL-008 adds candidate concurrent-radio profiles. Duration/repetition, detailed procedure revisions, safe test plans, selected radio/charging fixtures and baselines remain incomplete as stated in §4.4. These definitions do not close the workload-catalogue issue.
- **Issue #154:** This matrix provides candidate workload/resource/owner coverage only. No accepted numeric budget exists until measurement, named ownership, margin, test and approval criteria in §5.8 are met.

#### Explicit coverage gaps and unresolved dependencies

The cross-issue review identifies the following gaps. They are recorded for review and routing; this change does not create new workload IDs, select optional capabilities, or claim that the gaps are resolved.

1. **Charging procedure and physical measurement readiness (Issues #17 and #26):** WKL-019 now provides a distinct charging/external-power workload. Its duration/repetition, selected battery/charger/PMIC, input/battery measurement points, fuel-gauge reference accuracy, safe powered-off/OS-unavailable procedure, charge-profile and physical fixture remain OPEN until hardware and supplier data exist. The workload definition does not select a cell, pack, charger, PMIC, input profile or numeric charge target.
2. **Concurrent-radio matrix and qualification (Issues #17, #26 and #88):** WKL-008 now defines separate candidate profiles for selected simultaneous-radio combinations and references SPEC/15 §13. The exact supported combinations, bands/channels, signal and traffic conditions, antenna/enclosure configuration, coexistence controls and safe fixtures remain OPEN until radio hardware and product scope are selected. WKL-008 power/connectivity results do not establish receiver desense, blocking, spurious-emission, antenna, OTA, SAR or EMC acceptance; those remain under SPEC/15 and Issue #88.
3. **Physical measurement-point and instrument design (Issue #26):** SPEC/06 defines the measurement families, but the battery-input/subsystem-rail measurement-point diagram, shunt/telemetry access, analyzer bandwidth for transients, sample capability, fixture, calibration method and uncertainty budget remain hardware-design/verification outputs. They cannot be finalized before the PCB, PMIC, battery/power path and prototype fixture are known.
4. **Process-to-control-group mapping (Issue #48):** WKL-013/WKL-017 cover app isolation and pressure behavior, but the final process grouping, cgroup hierarchy/delegation, controller availability and BSP enforcement remain OPEN until the target kernel/runtime and service-process baseline are pinned. Logical services must not be assumed to map one-to-one to processes; kernel, DMA, GPU and device memory outside a controller remain separate accounting items.
5. **Executable procedure and fixture maturity (Issue #153):** All WKL duration/repetition fields remain OPEN, as do several hardware-dependent environments, safe-abort procedures and instrument/fixture definitions. The coverage table is not an execution-ready benchmark plan and does not create regression baselines.
6. **Named budget ownership and approval (Issue #154):** The table identifies existing logical policy and domain authorities only. It does not appoint a person, reviewer or approver. Each accepted record must still name the accountable owner and authorized approver through the project governance process.

These gaps require issue/domain-owner disposition before quantitative allocation or release-threshold work. They MUST NOT be closed by inventing numeric values, assuming unselected hardware, treating host/QEMU data as physical evidence, or adding a speculative service/process boundary.

### 5.13 Budget derivation method

This section defines how a proposed resource budget is derived from a selected workload and reconciled against a platform envelope. It is a method, not a set of product targets. It does not populate numerical allocations, choose hardware, appoint owners or approve a release threshold.

A budget calculation is valid only when its resource dimension, unit, measurement boundary, workload profile, operating state, time window and platform/artifact configuration are all explicit. A value without those dimensions is not comparable and MUST remain OPEN.

#### 5.13.1 Derivation unit and required inputs

The smallest reviewable derivation unit is:

`(WKL profile, resource dimension, metric, operating state, configuration, evidence boundary)`

A single WKL may therefore produce several budget records, and one budget record may cover multiple WKL profiles only when the profiles share the same resource semantics, measurement boundary and approved operating envelope. Do not combine unlike profiles merely to reduce the number of records.

Before deriving an allocation, collect the following inputs:

1. **Product/configuration identity:** selected hardware revision, board/BOM, battery/power-path, memory topology, storage device, radio and media capabilities, enclosure, firmware, bootloader, kernel/Yocto configuration, image/build and relevant service/runtime versions. Unknown or unselected items remain OPEN.
2. **Workload/profile identity:** WKL ID and revision, concrete profile and test-case revision, initial state, foreground/background/idle/degraded state, screen/radio/audio/camera/sensor state, dataset, competing workload, duration, settle and repeat policy.
3. **Resource metric definition:** dimension, unit, sampling/event boundary, aggregation, peak/steady/transient semantics, attribution source, clock/instrument and calibration/uncertainty.
4. **Evidence eligibility:** host/QEMU, development-board, integrated-device or approved HIL/lab level; state exactly which product claim that evidence can support.
5. **Authority:** logical policy owner, domain state/data owner, measurement/instrument owner, named accountable budget owner, reviewer and authorized approver. A logical service role is not a named human appointment.
6. **Constraint sources:** supplier/platform limits, independent safety constraints, existing product requirements, legal/market requirements where applicable, protected service set and explicit product-scope decisions.

Missing inputs do not receive assumed defaults. They are recorded as OPEN dependencies, and the resulting budget remains a proposal.

#### 5.13.2 Top-down envelope and bottom-up demand

For each resource dimension, establish two independently visible views.

- **Top-down envelope:** the capacity or constraint available to the exact platform/configuration and the relevant operating state/window. Record its source and distinguish a hardware capability, a product-selected envelope, an externally imposed limit and a safety limit.
- **Bottom-up demand:** the measured fixed platform cost, workload-incremental demand, shared-system cost and transient/concurrent peak under the exact WKL profile. Record the raw measurement and attribution limits, not only a derived number.

The measurement plan MUST include a matched baseline/reference condition. A baseline must use the same hardware, firmware, image, power/thermal starting state, measurement boundary and other controlled conditions, except for the declared workload variable. Where subtraction is meaningful, workload-incremental demand may be reported as:

`incremental demand = workload-profile observation − matched reference observation`

This difference is a diagnostic/accounting aid, not a replacement for the absolute platform observation. Do not subtract values collected at different measurement points, on different instruments without a validated normalization, or under unlike initial states. If the baseline is not separable or subtraction would misrepresent shared activity, report the complete observed profile and keep the shared contribution explicitly unattributed.

A reconciliation must show at least: platform envelope; fixed/non-workload cost; protected reserve; workload allocation; shared/unattributed pool; transient/concurrency allowance; operational margin; and remaining headroom. Each term must use the same unit, time/window and accounting boundary, and terms must not overlap. Where a dimension cannot be expressed as an additive capacity, use its specific constraint method in §5.13.4 rather than forcing it into this sum.

If the top-down envelope cannot accommodate measured demand and required protection, record the deficit and affected profiles. Route it to product scope, hardware/platform, architecture or implementation review. Do not erase the deficit by lowering a protected reserve, ignoring a peak, relabelling a workload as optional, or consuming an independent safety margin.

#### 5.13.3 Baseline, attribution and shared-cost treatment

Use the following cost classes consistently:

- **Platform-fixed:** costs present in the declared baseline independent of the tested workload, such as firmware/secure reservations, kernel/driver baseline and mandatory platform services.
- **Workload-incremental:** the difference attributable to a workload only when matched measurements support that attribution.
- **Shared-system:** costs serving multiple workloads or owners, including shared services, page cache, networking buffers, compositor/GPU pools, common radio activity and shared power rails.
- **Transient:** short-lived demand during transitions such as boot, unlock, camera start, app install, update staging, source attach or recovery.
- **Unattributed:** measured cost whose owner cannot reliably be determined with the available instrumentation.

Every measured quantity MUST be assigned to exactly one accounting bucket for a given budget calculation, or explicitly marked as overlapping and excluded from the sum. Do not turn an unattributed cost into an arbitrary per-service charge. Improve the instrumentation or retain it in a separate shared/unattributed pool.

Use absolute device-level measurements to validate the total. Use process/service/subsystem attribution to explain or allocate that total, subject to the limits of the measurement source. A sum of per-process RSS, cgroup memory, shared pages, GPU/DMA counters and kernel memory is not a valid total when those sources overlap.

For energy, battery-input measurements and subsystem-rail measurements are separate boundaries. A battery-input total already includes downstream subsystem consumption; adding those rail values to the input total double-counts energy. Subsystem rail measurements can explain attribution, but may only be summed when the rails are non-overlapping, synchronized and cover the same interval.

#### 5.13.4 Resource-specific derivation rules

There is no universal arithmetic model for all resources. Apply the relevant method below and keep distinct constraints as separate budget records.

| Resource dimension | Derivation method | Invalid shortcut |
|---|---|---|
| Physical memory capacity | Derive effective physical capacity from the exact platform map after hardware/firmware/secure reservations. Account for fixed kernel/driver/device allocations on a non-overlapping basis. Derive protected reserve and workload peaks from the full relevant accounting view, including shared, kernel, DMA/CMA, GPU/compositor and camera buffers where measurable. Validate high-water and transition peaks, then test reclaim/OOM behavior. | Treating marketed RAM as application capacity; summing overlapping RSS/PSS/cgroup/cache/GPU reports; assuming memory.high is a hard limit; assuming cgroups cover all device memory. |
| CPU/scheduling | Define capacity for the exact CPU topology and operating/frequency/thermal state. Measure useful work, CPU time, scheduling delay, run-queue contention, interrupt/kernel work and end-to-end workload latency under isolated and concurrent profiles. Derive priorities/limits only after verifying foreground/critical service outcomes and background yield behavior on target. | Comparing utilization percentages across different CPU topologies/frequency states; treating cpu.weight as a reservation; assuming cpu.max or high priority guarantees latency; granting real-time policy without deadline/WCET and blocking analysis. |
| Storage capacity | Derive usable capacity from the selected medium, partition/filesystem layout and reserved system/recovery/update space. Measure workload peaks for install/update, database, logs, diagnostics and recovery, and retain a protected free-space allowance with explicit owner. | Treating nominal device capacity as freely allocatable; allowing logs/apps to consume recovery headroom; using an I/O weight as capacity reservation. |
| Storage performance and endurance | Derive separate constraints for throughput/IOPS, latency/queueing, flush/durability, write volume/churn and endurance. Measure read/write mix, metadata, fsync/flush, write amplification where available and background contention on the selected device. | Collapsing capacity, throughput, latency, durability and endurance into one “storage budget”; assuming io.weight or io.max guarantees durability or user-visible latency. |
| Energy and power | Integrate synchronized voltage/current over a declared interval at one explicit physical boundary; report energy, average power and peak/transient current separately. Use WKL-specific matched references and capture battery/source state, load, RF/display/media activity, temperature and uncertainty. For WKL-019 keep external input energy, system load and battery charge/discharge/energy observations distinct. | Treating battery percentage or software counters as calibrated energy; subtracting unlike baselines; summing battery-input and overlapping rail measurements; using average power to hide transient peaks. |
| Thermal | Identify physical sensor location/type, ambient/enclosure conditions, initial thermal state, duration, temperature history and throttling/power-limit events. Compare only against the applicable supplier/platform/safety limit for the same sensor and operating condition. Derive operating headroom only within that valid comparison; safety authority remains independent. | Averaging unlike sensor locations; inventing a universal temperature limit; treating a performance target as permission to exceed a safety limit; inferring surface temperature from SoC temperature alone. |
| Wakeups and background activity | Measure event counts/rates, wake reasons, active/residency duration and the responsible source over a declared window. Where energy-per-wakeup is required, measure it under a declared physical profile and distinguish fixed baseline from workload-attributable wake energy. | Assuming every wake has the same energy cost; using count alone as energy; inferring a hardware wake source from a userspace timer or incomplete log. |
| Responsiveness/latency | Derive end-to-end event-pair distributions for the user-visible or service contract, including the relevant cold/warm and loaded states. Set an acceptance threshold only from a product requirement, user study, platform evidence and owner approval. Evaluate resource controls against this outcome. | Converting a CPU quota, utilization target or average frame rate directly into a latency guarantee; mixing process-ready and first-visible/usable completion markers. |
| Radio/media subsystem demand | Measure each selected capability's off/idle/scan/active/transition state and only the concurrent combinations supported by selected hardware. Keep per-radio/per-route observations and aggregate system input separately; attach RF/acoustic/image-quality qualification to the domain procedure that owns it. | Treating single-radio tests as coexistence evidence; inferring RF quality from current draw; treating software audio loopback or camera pipeline timing as physical acoustic/image-quality evidence. |

Where a resource has both a capacity limit and a service-quality limit, maintain separate linked records. For example, a memory maximum and an app-launch latency objective are related but not interchangeable; a radio peak-current ceiling and handover interruption objective are separate; a storage free-space reserve and fsync latency are separate.

#### 5.13.5 Workload increments and concurrency envelopes

Derive allocations from the required set of individual profiles and reviewed concurrency profiles, not from a sum of unrelated maximum observations.

1. Measure the matched baseline and each selected WKL profile independently, preserving its initial state and operating conditions.
2. Identify workload pairs/groups that can actually coexist under product policy and hardware capability. Record why an apparently possible pair is excluded (for example, mutually exclusive power state or unselected radio capability).
3. Measure the combined profile directly where the claim requires concurrency. Capture the full device total and per-domain observations at the same time.
4. Compare the observed combined demand with the individual observations to identify interaction/overlap. Do not use a sum of individual peaks as the combined demand unless simultaneity and independence are demonstrated.
5. Retain transition peaks separately from steady-state demand. A camera-start or OTA-stage peak cannot be hidden by a long-window average; nor should a brief peak be treated as a sustained plateau without evidence.
6. Define the protected-service set and acceptance observations for pressure tests. Demonstrate that the shell, authentication, critical communication and trusted update/recovery paths retain their required behavior under approved app/background pressure.

The concurrency set must be versioned with the selected capabilities, WKL profiles and hardware configuration. A change to radio combination, display mode, memory topology, storage device, app runtime, service grouping or power policy requires review of affected profiles and allocations.

#### 5.13.6 Uncertainty, variation, headroom and safety margin

These quantities are distinct and MUST be reported separately:

- **Measurement uncertainty:** calibration, instrument accuracy, sampling, synchronization, quantization, clock alignment and analysis uncertainty.
- **Repeatability/observed variation:** spread between independent runs under nominally comparable conditions, including the selected statistical treatment.
- **Platform/configuration variation:** supported board/BOM, firmware, battery-age, component, ambient or enclosure variation included in the product envelope.
- **Transient/concurrency headroom:** capacity reserved for measured transitions and approved simultaneous workloads.
- **Lifecycle/growth allowance:** explicitly approved allowance for foreseeable software/data growth or product lifecycle change.
- **Independent safety margin:** supplier, electrical, battery, thermal, RF or other safety reserve controlled by its own authority; it is not a performance allocation and MUST NOT be consumed by optimization.

Do not add percentages from unlike sources or count the same variation in both the measured upper bound and a separate margin. Select and document a resource-appropriate uncertainty/statistical method under SPEC/26 §17 and the performance record in §7.3. Where evidence is insufficient to quantify a component, state that the margin is unresolved; do not set it to zero or invent a percentage.

For additive capacity budgets, a reconciliation may use a symbolic balance only when all terms are disjoint and share the same unit and boundary:

`usable capacity = fixed cost + protected reserve + workload allocations + transient headroom + approved lifecycle/growth reserve + unallocated headroom`

This identity is an accounting check, not a prescribed percentage split. Include only disjoint capacity buckets that are applicable to the resource and declared boundary. Report measurement uncertainty alongside the balance and explain how the conservative bound was selected; uncertainty is not an allocatable capacity pool. Where an independent safety reserve is represented as a capacity bucket, show it separately and keep it unavailable to ordinary workloads. Otherwise treat the safety limit as an external constraint on the balance. Neither case makes safety margin available for performance allocation.

For non-additive constraints such as latency distributions, I/O service curves, thermal transients and radio coexistence, provide the appropriate separate constraint/evidence model rather than applying the capacity identity.

#### 5.13.7 Reconciliation and disposition

Each proposed budget record shall pass the following review sequence:

1. **Defined:** WKL profile, metric, unit, measurement boundary, configuration, owner roles and applicability are complete; no silent N/A fields remain.
2. **Measured:** required baseline, workload and concurrency observations exist at an evidence level appropriate to the claim, with raw evidence and uncertainty.
3. **Attributed:** fixed, incremental, shared, transient and unattributed costs are separated without overlap.
4. **Reconciled:** top-down envelope, protected reserve, workload allocation, margins/headroom and residual capacity or service-quality constraint agree for the same resource boundary.
5. **Enforcement reviewed:** any proposed kernel/platform control is available on the pinned target, its semantics are understood, and positive/negative behavior plus breach/failure handling are tested.
6. **Approved:** named accountable owner, domain reviewer and authorized decision approver accept the record and any trade-off/exception. Safety margins remain approved by their independent authority.
7. **Baselined:** the accepted record is versioned and linked to maintained SPEC/26 cases/evidence and the applicable release configuration. A change in workload, platform, evidence, metric or allocation triggers impact review.

An entry may be labelled proposed or measured while earlier stages are incomplete, but it MUST NOT be represented as an accepted allocation or release threshold until all applicable stages pass. A failed reconciliation is a design/product decision to resolve, not permission to make the arithmetic balance by weakening protected or safety constraints.

#### 5.13.8 Worked derivation structure (symbolic only)

The examples below show the expected reasoning shape. They intentionally contain no numeric values and are not approved TALKEN budgets.

- **Memory / WKL-011 camera:** begin with the selected platform's effective memory map; separate fixed kernel/device allocations and shared compositor/GPU pools; measure camera/ISP/DMA and encoder peaks for the selected preview/capture profile; measure the same system baseline; identify concurrent shell/display/storage activity; then reconcile the peak and protected reserve without summing duplicate RSS/cgroup/device counters. A camera application limit is not a substitute for the device-level peak.
- **Energy / WKL-003 idle:** define connected-idle or disconnected-idle separately; synchronize a calibrated battery-input measurement with radio state, wake reasons and system activity; establish a settled matched reference; report total interval energy and average/peak power; use subcomponent telemetry only for attribution when boundaries do not overlap. Do not derive battery life from a short idle sample without the approved representative workload mix.
- **Charging / WKL-019:** record external source input, system load and battery charge/discharge at their respective measurement points; declare source/cable negotiation, battery reference state, thermal condition and policy state; report charge-time/energy for the declared interval and preserve source removal/derating/fault cases as separate profiles. Do not call input energy “battery charge energy,” and do not infer charge efficiency without a valid boundary model.
- **Concurrent radio / WKL-008:** first establish the selected single-radio reference profiles; then run one supported combination from SPEC/15's coexistence matrix with simultaneous power/RF/network observations. Keep energy, throughput/latency and RF qualification as linked but distinct evidence. A better average energy result cannot waive a coexistence, exposure or regulatory failure.

The concrete test IDs, run counts, numerical values, allocation owners and approved thresholds remain OPEN until the relevant platform, fixtures, test procedures and decision authorities are established. This section does not close Issue #153 or Issue #154 by itself.

### 5.14 Budget feasibility and conflict analysis

This section defines how TALKEN identifies, contains, records and resolves resource conflicts after the derivation process in §5.13. It does not establish a new scheduling hierarchy, change the criticality classes, create an independent power policy, or authorize a safety/integrity exception. Existing authority remains as specified in §5.10, SPEC/06, SPEC/10 and SPEC/28.

A budget is not feasible merely because its average demand fits the platform envelope. Feasibility requires the relevant workload and approved concurrency profiles to remain within the applicable platform, protected-reserve, service-quality, durability, energy and safety constraints, including transitions and failure behavior.

#### 5.14.1 Feasibility outcome

Every reviewed budget/profile/configuration combination shall receive one explicit feasibility disposition. The disposition applies to the stated evidence and configuration only.

| Disposition | Meaning | Required handling |
|---|---|---|
| **FEASIBLE** | The measured demand and applicable peaks reconcile with the platform envelope and all protected, service-quality, integrity and safety constraints for the declared operating conditions. | May proceed through the §5.8 approval contract. It is not an accepted product allocation until the required owner, reviewer, approver, test and evidence are recorded. |
| **FEASIBLE_WITH_APPROVED_DEGRADED_PROFILE** | The full capability set is not maintained in the affected condition, but a separately specified, safe and reversible degraded profile preserves its declared essential functions. | Record the exact trigger, retained/limited/unavailable capabilities, owner-visible behavior, exit conditions and approval. The full profile remains constrained; the degraded profile is not silently treated as full capability. |
| **INFEASIBLE** | A valid, relevant measurement or platform constraint demonstrates that the required demand cannot fit without violating an applicable envelope, protected reserve, service-quality contract, data-integrity condition or safety constraint. | Stop quantitative allocation for the conflicting scope. Route the conflict to the authority able to change product scope, architecture or platform configuration. |
| **UNPROVEN** | Evidence, procedure, attribution, workload coverage, measurement quality or configuration identity is insufficient to determine feasibility. | Keep the affected budget and claim OPEN. Do not infer feasibility from a host/QEMU result, a nominal datasheet value, an average, or an unmeasured reserve. |
| **PLATFORM_UNSUPPORTED** | A required capability or enforcement mechanism is unavailable or its required semantics cannot be demonstrated on the pinned kernel/BSP/device path. | Do not claim the control or workload is enforced/supported. Route to a supported alternative, platform change or explicit product-scope decision. |
| **BLOCKED_BY_SAFETY_OR_INTEGRITY** | A safety authority, hardware protection, trust boundary or non-interruptible integrity condition prohibits the proposed workload, transition or mitigation. | The blocking authority remains controlling. Do not resume or waive the operation through a performance budget or ordinary exception. |

A disposition must identify which profiles, resource dimensions, operating states, platform revision and evidence it covers. A single device-wide “pass” is not a substitute for per-dimension and per-profile findings. A profile may be FEASIBLE for CPU and UNPROVEN for physical energy; retain those results separately.

#### 5.14.2 Hard constraints and negotiable objectives

The conflict review MUST first distinguish non-negotiable constraints from product objectives that may be traded only through an authorized product decision.

**Hard constraints include:**

- Independent electrical, battery, charging, thermal and other applicable hardware protection limits.
- Verified boot, authentication, key protection, access-control and security requirements.
- Data integrity, durable transaction and trusted update/recovery commit conditions.
- The usable platform envelope and any approved protected platform reserve.
- Critical-service continuity and documented failure/degraded-state obligations.
- Mandatory legal, regulatory, supplier and platform restrictions applicable to the selected product/market.
- Resource-control semantics and failure boundaries that have actually been validated on the selected target.

**Potentially negotiable product objectives** may include optional capability scope, noncritical background freshness, optional media quality/frame-rate behavior, noncritical synchronization timing, or a user-visible performance preference, but only where the owning product/domain authority explicitly permits the trade-off and the resulting behavior remains within all hard constraints.

The following are not negotiable through this process: lowering an independent safety margin to meet a benchmark; consuming protected platform reserve as routine application capacity; weakening authentication, encryption, permission, privacy or accessibility obligations; silently losing durable data; misrepresenting unavailable service capability; or disabling Diagnostics/Observability safeguards to conceal a conflict.

SPEC/28 criticality classes (C0–C4) remain authoritative for service/dependency criticality. The classes do not automatically translate into CPU shares, memory limits, process placement or kernel scheduler priorities. SPEC/06 §4.3 and §5.10 remain the source for the existing arbitration order; this section does not reorder it.

#### 5.14.3 Conflict classification

When observations indicate contention or infeasibility, classify the conflict before choosing a mitigation. Multiple classes may apply to the same incident.

| Conflict class | Typical evidence or symptom | Review question |
|---|---|---|
| **Capacity deficit** | Physical memory, storage capacity, CPU service capacity, input power or another additive envelope cannot contain the required set. | Is the envelope, fixed cost, reserve or workload scope wrong, or is the platform genuinely undersized? |
| **Peak/concurrency conflict** | Individually acceptable profiles exceed a resource or service constraint when they overlap or transition. | Is the combination supported and required? Was it measured directly, and is the peak transient or sustained? |
| **Protected-reserve intrusion** | A workload or shared allocation consumes capacity needed by protected platform/critical paths. | Is the accounting boundary incomplete, is the reserve incorrectly attributed, or is enforcement ineffective? |
| **Service-quality contention** | Input-to-visible latency, call continuity, readiness, audio/camera behavior or another contract deteriorates while aggregate utilization appears acceptable. | Which end-to-end contract is affected, and is the bottleneck scheduling, queueing, dependency, device or policy? |
| **Uncontrolled/shared-resource contention** | Kernel, IRQ, DMA, GPU, shared cache, radio, storage queue, common process or physical rail demand is not controlled by the assumed per-app boundary. | Which costs lie outside the proposed control, and what owner/instrument can observe or contain them? |
| **Energy/thermal conflict** | A workload or combination exceeds an applicable power/thermal envelope, triggers throttling or cannot sustain its declared behavior. | Is the limiting factor battery/source capability, thermal path, radio condition, charging state, ambient/enclosure, or the workload itself? |
| **Storage/integrity conflict** | Full/read-only media, queue saturation, flush delay or update/recovery staging competes with durable operations. | Which operations are in a commit phase, what capacity must be preserved, and what may be deferred safely? |
| **Control/coverage gap** | A controller is unavailable, incomplete, misconfigured, or lacks authority over the measured resource. | Is the proposed control supported on the pinned target and does the actual process/device boundary match the model? |
| **Evidence/attribution conflict** | Measurements overlap, are unsynchronized, use different conditions or cannot identify the responsible workload. | Is the result comparable and attributable, or must the status remain UNPROVEN? |
| **Policy/authority conflict** | Two owning domains have incompatible assumptions, or a proposed mitigation crosses service, safety or integrity authority. | Which existing authority owns the state/policy, and which decision forum is empowered to resolve the product trade-off? |

Pressure metrics (including PSI where enabled), counters, alarms and user-visible symptoms are signals for investigation; they do not independently prove root cause or authorize a destructive action. Record confirmed observations separately from hypotheses, consistent with SPEC/28's fault-record policy.

#### 5.14.4 Conflict triage and response sequence

Every conflict disposition follows this sequence. Skip a step only with a recorded reason.

1. **Verify the observation.** Confirm source freshness/validity, workload and profile identity, affected resource dimension, measurement boundary, platform/artifact configuration, time window and whether instrumentation materially changes the result. Distinguish observed facts from suspected causes.
2. **Bound the impact.** Identify affected and potentially affected WKL profiles, services/dependencies, operating states, concurrency partners, owner-visible capabilities and the applicable SPEC/28 criticality classes. Determine whether the condition is transient, recurring, sustained or unknown; do not invent a severity threshold.
3. **Apply hard constraints first.** Independent hardware protection remains authoritative. Preserve safety, security, critical data integrity and trusted update/recovery requirements. The arbitration order in SPEC/06 §4.3 and SPEC/29 §5.10 remains unchanged.
4. **Use bounded, reversible relief where authorized.** The owning policy component may defer, coalesce, rate-limit, cancel or yield deferrable work; apply already-approved app/class controls; apply backpressure; or reduce explicitly optional activity under the existing power/subsystem policy. Each action must have an observable reason and bounded behavior.
5. **Contain optional failures.** Where a provider/capability cannot continue safely, disable only the affected optional capability and enter its documented degraded state. Follow the least-destructive recovery ladder, finite retry budgets, circuit-breaker rules and data-preservation requirements in SPEC/28. A resource alarm alone does not authorize arbitrary process termination, service restart, reboot, data deletion, permission change or suspend.
6. **Re-measure the affected combined profile.** Validate that the mitigation actually removes the conflict and does not transfer it to another resource, workload, protected service, data path or thermal/power boundary. Preserve both the pre-mitigation and post-mitigation observations.
7. **Reconcile or escalate.** Re-run the §5.13 accounting on the same declared boundary. If the conflict remains, mark INFEASIBLE, PLATFORM_UNSUPPORTED, BLOCKED_BY_SAFETY_OR_INTEGRITY or UNPROVEN as appropriate and route it to the authority identified in §5.14.7. Do not close the conflict by editing an unapproved budget value.

A mitigation is not successful merely because the pressure signal falls. It must also preserve required service outcomes, transaction integrity, security/privacy constraints and safe recovery behavior.

#### 5.14.5 Required conflict and stress-scenario coverage

The following are candidate scenarios for WKL-017/WKL-018 and the relevant domain workloads. They do not create new WKL IDs, TC IDs, product capabilities or numeric targets. Each executable case still requires a maintained SPEC/26 test definition, safe setup/abort criteria, artifact identity, controlled conditions and evidence appropriate to its claim.

| Scenario | Workload anchors | Conflict to expose | Required observation / protection outcome |
|---|---|---|---|
| Runaway application | WKL-013, WKL-017 | App CPU saturation, memory growth/reclaim, process/thread growth, I/O flood or wakeup storm competing with shell, authentication, telephony and update/recovery. | Observe per-app and device-level pressure, foreground responsiveness, critical-service health, kernel/device allocations outside app controls, throttling/OOM behavior and bounded app policy. Do not assume cgroups cover all resources or authorize killing a protected service. |
| Camera + display + storage + interaction | WKL-004, WKL-011, WKL-017, WKL-018 | ISP/DMA/GPU/compositor buffers, CPU, memory bandwidth, media processing and sustained writes peak together. | Record device-wide and non-overlapping memory views, frame/capture outcome, storage durability/queueing, energy and thermal history. Preserve shell/session and data integrity; keep image-quality claims in the camera qualification boundary. |
| OTA/update + diagnostics + ordinary apps | WKL-013, WKL-015, WKL-017, WKL-018 | Update staging, verification, decompression, writes, logs, diagnostics bundle and app activity compete for memory, CPU and storage. | Preserve trusted update/recovery commit and rollback conditions, required free-space/transaction capacity and bounded Diagnostics. Defer optional work before an integrity-critical phase; do not interrupt a non-interruptible commit to satisfy a performance target. |
| Active call + audio + notifications + interaction | WKL-004, WKL-005, WKL-007, WKL-010, WKL-017 | CPU/scheduling, radio/audio wakeups, memory and device activity compete during call setup/active call and owner interaction. | Observe end-to-end call and audio continuity, notification behavior, input response, wakeups and energy. Apply existing emergency/critical-call and audio authority; do not infer call state from UI visibility. |
| Selected concurrent radio workloads | WKL-008, with WKL-009/WKL-012 where selected | Cellular/Wi-Fi/Bluetooth/GNSS/NFC concurrency may increase peak current, wakeups, thermal load or degrade connectivity. | Test only combinations supported and selected by the hardware/product scope. Separate system energy from per-radio attribution and keep RF coexistence, OTA, SAR and EMC evidence under SPEC/15 and its qualification process. |
| Charging while active under thermal/load variation | WKL-019 with WKL-003/WKL-011/WKL-018 where relevant | External source negotiation, system load, battery charge path, radio/media peaks and thermal derating interact. | Keep external-input, system-load and battery charge measurements separate; verify independent protection and allowed behavior with OS/user space unavailable where required. A software policy result cannot replace electrical/safety evidence. |
| Low battery + thermal pressure + background work | WKL-003, WKL-014, WKL-017, WKL-018, WKL-019 | Battery reserve and thermal limits restrict available energy/performance while background and optional activity remain queued. | Preserve hardware safety and staged low-battery behavior in SPEC/06; defer noncritical work and report degraded capability accurately. Do not promise critical communication beyond supported power/radio conditions. |
| Storage full/read-only + update/recovery + diagnostics | WKL-015, WKL-016, WKL-017 | Capacity exhaustion, filesystem errors, slow flushes and log growth threaten transactions and recovery. | Distinguish reserved recovery capacity, user data, logs and temporary staging. Bound retries/diagnostics, preserve authoritative data and follow SPEC/28/SPEC/30 transaction and recovery rules. |
| Instrumentation/diagnostics under pressure | WKL-017, WKL-018 and relevant measured WKL | Tracing, logging, metrics or profiling adds CPU, memory, storage, wakeups and energy, potentially creating the pressure being diagnosed. | Compare declared instrumentation profiles, quantify observer effect under §7.5 and keep diagnostics bounded. Essential operations continue if the exporter is unavailable; diagnostic failure must not become a new outage. |

Scenario selection must cover required product behavior and plausible common-resource interactions. It must not assume every optional radio, media provider, or accessory exists in v1. An excluded combination needs a scope/capability rationale, not merely an absent test.

#### 5.14.6 Degraded profile contract

A degraded profile may be used only when full behavior cannot be maintained and a safe, explicitly bounded fallback exists. It is not a generic state to hide infeasibility.

Every proposed degraded profile must specify:

- **Trigger and evidence:** the observable condition, source, validity/freshness requirement, affected resource and owning policy component. Unknown sensor/counter state must not be interpreted as “no pressure”.
- **Scope:** exact hardware/configuration, WKL profiles and capabilities affected; distinguish an optional feature from the service's essential functions.
- **Preserved behavior:** functions that remain available, required service/dependency state, protected reserves, security/privacy controls and data-integrity guarantees.
- **Reduced or unavailable behavior:** feature quality, frequency, throughput, freshness, background work or provider state that changes; do not report a capability as available when it is not.
- **Action and authority:** the existing component allowed to apply the action, the applicable SPEC/06 power policy or domain contract, and any hardware/kernel mechanism required.
- **Boundedness:** finite duration/retry/backoff where relevant, admission/backpressure behavior and protection against oscillation or resource-consuming recovery loops.
- **Exit/recovery:** observable recovery conditions, revalidation steps, state reconciliation and criteria for returning to the normal profile. Use hysteresis only when its basis is measured and approved; do not invent threshold values here.
- **User/diagnostic semantics:** accurate owner-visible status where relevant and bounded, privacy-safe evidence with a failure category and residual limitation.
- **Approval and expiry:** named owner/reviewer/authorized approver, supported evidence, affected requirements and a review/expiry condition.

The Power Manager continues to own device power profiles, suspend coordination and wake policy. Application Lifecycle Manager continues to own application lifecycle/resource policy. Domain services remain authoritative for their operations and data. The kernel/platform enforces only validated controls. No new universal Resource Manager or per-feature daemon is introduced.

#### 5.14.7 Resolution authority and decision routing

The person or role that observes a conflict is not automatically authorized to change every affected policy. Route the unresolved decision to the existing owner of the affected state or constraint.

| Conflict requiring a decision | Primary route | Boundary |
|---|---|---|
| App admission, app-class limits, background execution or app degradation | Application Lifecycle Manager / application architecture owner | May change app policy only within approved product, security and protected-service constraints; kernel enforcement must be target-validated. |
| Device power profile, low-battery behavior, suspend/wakeup or energy scheduling | Power Manager / power architecture owner | May coordinate product power policy; cannot override hardware battery/thermal protection, emergency policy or integrity constraints. |
| Call, audio, camera, radio, sensor, storage or update operation semantics | Owning domain service and its architecture owner | Retains authority for its own operation/data contract; cannot claim control over unrelated domains. |
| Kernel controller, scheduler, memory reclaim, I/O, driver or platform support | Kernel/BSP/platform owner | Must prove actual support, coverage, semantics and failure behavior on the pinned target. A logical service policy does not itself enforce a kernel limit. |
| Fixed platform envelope, component limit or hardware inability | Hardware/platform architecture and supplier/safety route as applicable | Requires configuration/supplier evidence. A performance review cannot waive a supplier or independent safety limit. |
| Conflict between required product capabilities or user-visible quality objectives | Product architecture/requirements decision authority under project governance | Must explicitly choose scope or trade-off, record affected requirements and validate a resulting profile. The SPEC/29 author does not make this product decision unilaterally. |
| Independent safety, battery, electrical, thermal, radio or regulatory constraint | Applicable independent safety/compliance authority | Remains a hard constraint; no performance exception or ordinary budget override is permitted. |
| Missing procedure, fixture, measurement, uncertainty or traceability | Verification/QA and relevant subsystem owner under SPEC/26 | The result remains UNPROVEN until evidence is sufficient; no numeric acceptance threshold is inferred. |

Cross-domain conflicts require all affected owners and the authorized project decision approver. If the relevant person/authority has not been appointed, record the role as unstaffed and leave the decision OPEN. A role label in the architecture is not evidence of approval.

#### 5.14.8 Conflict disposition record and closure criteria

A conflict may be recorded as an extension/reference in the versioned budget record from §5.8 and the common SPEC/26 test/evidence records. Do not create a second execution-record schema or invent a test identifier. Each disposition must retain, at minimum:

- Conflict identifier/revision and current disposition from §5.14.1.
- Affected budget records, WKL/profile revisions, resource dimensions and exact platform/artifact configuration.
- Observed symptoms, source/validity, measurement boundary, time window and confirmed-versus-suspected cause.
- Affected service/dependency owners, SPEC/28 criticality classes and user-visible impact.
- Applicable hard constraints, protected-reserve effect and the SPEC/06 arbitration/power policy involved.
- Pre-mitigation and post-mitigation evidence, uncertainty, control semantics and known coverage gaps.
- Approved action, degraded profile (if any), authority, decision rationale and any rejected alternatives.
- Residual risk, limitations, owner-visible behavior, monitoring/recovery condition and review/expiry trigger.
- Named accountable owner, relevant domain/verification reviewers and authorized approver, or an explicit UNSTAFFED/OPEN state.

A conflict is **resolved for the declared scope** only when:

1. The cause is sufficiently understood or the remaining uncertainty is explicitly bounded and accepted by the proper authority.
2. The relevant workload/concurrency evidence is comparable and at the evidence level required by the claim.
3. The proposed allocations reconcile under §5.13 without double counting or use of unavailable capacity.
4. Protected reserves, independent safety limits, security/privacy, accessibility, data integrity and critical-service behavior remain satisfied.
5. Any mitigation/control demonstrates positive, negative, boundary and failure behavior on the selected target where enforcement is claimed.
6. A degraded profile, where used, is safe, reversible, observable and approved with clear exit conditions.
7. The authorized owners approve the disposition and the budget record is versioned with its residual limitations and review trigger.

If any criterion is missing, the conflict remains OPEN/UNPROVEN or BLOCKED as appropriate. Repeated pressure, an average below a limit, a successful host test or the absence of a visible failure is not sufficient closure evidence.

#### 5.14.9 Relationship to existing work and scope boundary

- **WKL-017/WKL-018:** remain the main resource-pressure, degraded-operation and long-duration mixed-use workload anchors. The scenarios above refine their candidate coverage; they do not mark their concrete procedures complete.
- **Issue #48:** per-app controls, cgroup hierarchy, OOM behavior, process mapping and prototype enforcement remain unresolved until target-kernel/runtime validation. This section does not implement or select them.
- **Issue #153:** conflict scenarios still require executable procedures, duration/repetition, fixtures, safe-abort rules and approved evidence. The catalogue remains incomplete until those are supplied.
- **Issue #154:** this method defines how feasibility and conflicts are assessed. It does not allocate numeric budgets or close the issue without measured evidence, named ownership, approvals and the acceptance criteria already recorded there.
- **Issues #17/#26:** charging, physical energy and concurrent-radio conflicts remain dependent on selected hardware, safe fixtures, calibrated measurement points and verification procedures.
- **SPEC/06, SPEC/10 and SPEC/28:** remain authoritative for power policy, service ownership and recovery/degraded semantics. SPEC/29 does not duplicate or supersede those contracts.

No new WKL, PERF, TC-PERF, test case, issue, ADR, service, process boundary, hardware selection, numeric target, budget allocation, product capability or release gate is introduced by this section. No implementation, build, benchmark or hardware test is authorized or claimed.

## 6. Thermal and sustained performance

Peak benchmark results must not hide thermal throttling, reduced battery performance, surface temperature or long-term degradation. Sustained tests shall include representative enclosure and ambient conditions on actual hardware. The thermal safety authority can override user performance profiles and shall be independent of app-level preference.

A performance profile may trade performance for energy or thermal headroom, but must be explicit, reversible and observable. The system shall not increase charging, CPU or radio activity beyond hardware safety limits in order to meet a benchmark. No thermal comfort or skin-temperature claim is made without applicable standards and measurement evidence.

## 7. Measurement methodology

### 7.1 Performance-specific benchmark record extension

Every performance execution MUST use the maintained test case and common execution record required by [SPEC/26 §6.1–§6.2](26-testing-strategy-quality-assurance-and-verification-engineering.md#6-test-case-and-execution-record). Those sections remain authoritative for test IDs/revisions, run IDs, requirement and risk links, source/build/artifact identity, platform and software versions, hardware/environment/fixture/instrument identity, operator, outcome, retained evidence, privacy rules and deviations. SPEC/29 does not define a second run-record format.

The performance-specific extension to the common record shall add:

- workload ID, catalogue revision, profile identity/revision and workload scope state;
- the profile's initial state and comparison boundary;
- exact performance start/end markers, marker sources and clock-domain/synchronization notes;
- warm-up/settle condition, measurement window, sample interval, independent-run structure and invalid-run policy;
- metric collection/aggregation settings and the enabled instrumentation profile;
- references to raw performance measurements, analysis-tool and analysis-revision identity, uncertainty, summary results and known measurement limitations.

Where a value is already recorded by SPEC/26 §6.2, reference that common field rather than creating a second copy. Do not overwrite raw evidence when recalculating summaries; retain the source and record the analysis revision.

### 7.2 Metric contract

Each metric must define a unit, source, sampling/collection method, start and end events, aggregation and evidence boundary. Apply only the metrics supported by the workload and environment. This section refines the metric families listed in SPEC/26 §17.1; it does not replace the shared test methodology.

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

For performance test cases, the following fields supplement the general workload-design requirements in SPEC/26 §17.2. The concrete test procedure must predeclare:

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

Budget acceptance, feasibility disposition, test execution outcome and release authorization are separate decisions. This section defines the first and the regression process; §5.14 defines feasibility dispositions; SPEC/26 defines test execution states; SPEC/25 and the approved project gates govern artifact promotion and release. No one state substitutes for another.

A workload or budget may be well documented and still lack physical evidence. A test may PASS for its declared test level while the product-level budget remains unproven. A budget may be accepted for one configuration without authorizing a build, prototype phase, release or claim beyond that scope.

### 8.1 Budget and evidence state model

Every budget record under §5.8 MUST carry distinct fields for:

1. **Record lifecycle status:** where the proposal/record is in its review and approval lifecycle.
2. **Feasibility disposition:** the outcome from §5.14.1 for the exact WKL/profile, resource dimension, operating state and configuration.
3. **Evidence/test status:** references and outcomes from the maintained SPEC/26 test, analysis or inspection records. Use SPEC/26's test-state vocabulary; do not invent a parallel PASS state.
4. **Applicability:** the hardware/software/configuration and workload scope for which the evidence and decision are valid.
5. **Approval decision:** the named authority, decision date, reviewed revision, rationale and any bounded condition/exception.

The applicability field uses a separate scope state; it is not a lifecycle status or a feasibility disposition:

| Applicability state | Meaning |
|---|---|
| **IN_SCOPE** | The exact configuration/profile is covered by the evidence and decision recorded in this revision. |
| **REVIEW_REQUIRED** | A material change or new information may affect validity; do not reuse the prior acceptance for the changed scope until reviewed. |
| **OUT_OF_SCOPE** | The configuration/profile is explicitly not covered by this revision. |
| **NOT_ASSESSED** | Applicability has not yet been established; the budget cannot be accepted for that scope. |

The record lifecycle uses these states:

| Lifecycle status | Meaning |
|---|---|
| **DRAFT** | Working record; required fields may be incomplete. Not submitted for acceptance. |
| **PROPOSED** | Submitted for technical/evidence work or formal review; OPEN values and dependencies remain visible. |
| **EVIDENCE_READY** | Required evidence for the declared claim and evidence level is linked, complete enough for review and reproducible under the declared method. This is not approval. |
| **REVIEWED** | Technical/domain and verification reviews are complete; the authorized decision approver has not yet accepted the record. |
| **ACCEPTED** | An authorized approver has accepted this exact revision, applicability scope, feasibility disposition and any stated conditions. |
| **REJECTED** | The proposal was reviewed and not accepted; retain the decision and rationale. |
| **WITHDRAWN** | The proposal was withdrawn before acceptance; retain why and by whom. |
| **SUPERSEDED** | A successor revision was accepted for the declared replacement scope. Retain the previous revision and its historical applicability. |

A record may advance to EVIDENCE_READY only when the required procedure, raw evidence, analysis revision, uncertainty, applicability and evidence level are available for the claim, and every predeclared required execution has a valid SPEC/26 outcome. A required FAIL, BLOCKED, SKIPPED or INCONCLUSIVE result that remains unresolved prevents EVIDENCE_READY; an explicitly permitted and approved exception must remain visible under §8.6 and SPEC/26 §25. It may advance to REVIEWED only after the responsible technical/domain and Verification/QA reviewers have documented their review. It may advance to ACCEPTED only after the named decision authority approves the exact record revision and the required evidence supports the declared constraint. Missing appointments remain UNSTAFFED/OPEN; a role name or automated check is not an approval.

Only a feasibility disposition of FEASIBLE may support acceptance of the full declared profile. FEASIBLE_WITH_APPROVED_DEGRADED_PROFILE may support acceptance only for the separately specified and approved degraded profile; the full profile remains constrained. INFEASIBLE, UNPROVEN, PLATFORM_UNSUPPORTED and BLOCKED_BY_SAFETY_OR_INTEGRITY cannot support acceptance of the affected full profile. A changed scope requires a new or revised record and fresh review.

The test outcome and budget lifecycle must not be collapsed: a SPEC/26 PASS is scoped to its test definition, run, environment and evidence level; it does not by itself make the budget ACCEPTED. Similarly, ACCEPTED does not imply that every test passed, every optional capability exists, a release gate passed or a higher prototype evidence level was achieved.

### 8.2 Baseline definition and acceptance

A **measured baseline** is a reproducible reference observation. It is not automatically a product target, resource allocation, maximum/minimum limit or release threshold.

A baseline MUST be scoped by the complete comparison identity:

- WKL ID, catalogue revision, profile and procedure/test revision;
- resource dimension, metric, unit, measurement boundary, start/end markers, aggregation and comparison semantics;
- exact hardware/board/BOM and relevant component revisions;
- source commit, resolved build/input manifest, artifact digest, image/profile, kernel, firmware and relevant service/application versions;
- initial operating state and controlled conditions, including battery, ambient/device thermal state, radio/network, display and competing workloads as applicable;
- test fixture, instrument identity/calibration, sampling/synchronization and instrumentation profile;
- analysis tool/revision, raw evidence location, uncertainty and known limitations;
- evidence level and explicit claim boundary under §7.6.

The common SPEC/26 §6.1–§6.2 test and execution records remain authoritative for test/run identity, artifact, platform, fixture, operator, result and retained evidence. SPEC/29 stores the performance/budget linkage and analysis, not a second execution schema. SPEC/25 governs build identity, provenance and immutable release artifacts.

Baseline acceptance requires:
- a maintained and reviewed procedure with predeclared reset, warm-up/settle, measurement window, sampling, independent-run, invalid-run and uncertainty treatment;
- comparable conditions and sufficient independent evidence for the metric's variability and intended claim;
- raw measurements retained, with summaries linked to a versioned analysis; recalculation never overwrites raw results;
- instrumentation overhead, missing samples, attribution limits and environmental deviations disclosed;
- evidence at a level appropriate to the claim; host/QEMU evidence remains host/QEMU evidence;
- mapped requirements and a maintained test/analysis/inspection record;
- acceptance by the accountable owner and Verification/QA reviewer, followed by the authorized approval required for a product baseline.

Keep separate records for the **reference baseline**, the **proposed/accepted budget constraint**, and any **release threshold**. Do not derive a maximum/minimum allocation mechanically from the mean, best run, worst isolated sample or previous release value. The baseline informs the decision; it is not the decision.

### 8.3 Threshold and acceptance-criterion contract

Before a numeric threshold is used for acceptance or release regression, its record MUST define:

1. The requirement, user-visible outcome, risk or platform/supplier constraint that motivates it.
2. The WKL/profile, configuration, operating states and supported product scope to which it applies.
3. Metric, unit, measurement boundary, start/end markers and whether the criterion is a ceiling, floor, allowed range, distribution/tail constraint, rate, capacity, energy envelope or other explicit form.
4. Sampling, measurement window, independent repetitions, aggregation, statistical/uncertainty method, tolerance and invalid-run/outlier policy.
5. Comparison rule, including the reference baseline/revision, normalization (if any), practical significance and how measurement uncertainty is treated.
6. Required evidence level, test/analysis reference, artifact identity and known limitations.
7. Accountable owner, reviewers, authorized approver, decision date, revision and any exception/expiry condition.

Threshold rationale may draw on approved product requirements, user-experience evidence, selected-platform capability, supplier limits, independent safety/regulatory obligations and representative measurements. A threshold must not be created solely because a current prototype happens to achieve it or because a previous release used it.

Use resource-appropriate criteria. A memory high-water ceiling, latency percentile, energy-per-workload envelope, peak current limit, thermal constraint, storage durability condition and wakeup-rate objective are not interchangeable. Where a workload has several material dimensions, maintain linked criteria and evaluate cross-metric trade-offs explicitly.

No universal percentage regression, confidence level, percentile, sample count, tolerance or product-level numeric target is established here. The appropriate method and values remain OPEN until the responsible domain/verification owners justify and approve them for the actual profile and evidence level. Safety, supplier and regulatory limits remain controlled by their independent authoritative sources; performance owners cannot relax them.

### 8.4 Regression classification and disposition

A regression comparison is valid only when the candidate and reference are comparable for the declared claim. Use the same workload/profile and procedure revision, resource metric and boundary, applicable hardware/configuration, controlled initial conditions, instrument/fixture method and analysis semantics. A source/build change is expected in a software regression comparison; all other changed factors must be held constant or explicitly studied and documented.

Use the following analysis dispositions. They classify the comparison; they do not replace SPEC/26 test outcomes such as PASS, FAIL, BLOCKED or INCONCLUSIVE.

| Analysis disposition | Meaning | Required action |
|---|---|---|
| **NO_REGRESSION_OBSERVED** | Comparable evidence shows no deterioration meeting the approved regression rule or threshold. | Retain the comparison, sample/uncertainty information and scope. This is not blanket proof that unmeasured dimensions did not regress. |
| **REGRESSION_SIGNAL** | An observed change may be meaningful, but repeatability, uncertainty, attribution or practical impact is not yet sufficient to confirm it. | Investigate and collect the predeclared additional evidence; do not silently accept or discard the signal. |
| **REGRESSION_CONFIRMED** | Valid comparable evidence demonstrates a repeatable, practically meaningful deterioration or a valid breach of an approved criterion. | Link a defect/decision record, identify affected budgets and workloads, and apply the relevant release policy. |
| **INCONCLUSIVE** | Evidence is insufficient, unstable, contaminated or underpowered for the declared decision. | Keep the outcome visible and resolve the evidence gap; retries do not convert an unexplained failure into a pass. |
| **NOT_COMPARABLE** | Workload, configuration, instrument, measurement boundary, procedure or initial conditions differ enough that the proposed before/after comparison is invalid. | Do not calculate or claim a regression delta. Establish a new baseline or a validated bridge/normalization study. |

Regression assessment MUST consider statistical uncertainty and practical/user-visible significance. A statistically detectable change may be immaterial; a small-sample result may be inconclusive even when its point estimate looks large. Do not invent a universal p-value, percentage or number of repetitions. Apply the method predeclared for the metric and report the raw distribution, sample count, spread and uncertainty.

An approved hard threshold breach under valid evidence remains a failure even when another metric improves. Improvements in average CPU use or energy cannot cancel a call-continuity, input-latency, data-integrity, thermal, safety or accessibility regression. A multi-metric trade-off requires an explicit review by every affected domain owner and the authorized product decision authority; it must not be hidden in a composite score.

Classify the failure source separately where possible: product regression, platform/configuration drift, test/procedure defect, measurement/instrument problem or infrastructure fault. A suspected infrastructure issue may be investigated, but an unexplained failed or flaky test remains failed/inconclusive under SPEC/26 §24; retries do not convert it to PASS.

### 8.5 Baseline applicability and change impact

A baseline and accepted budget are valid only for their declared applicability. Re-evaluate impact when any material input changes, including:

- board/BOM, SoC, memory topology, display, storage, battery, PMIC, charger, radio, antenna, enclosure or other relevant hardware revision;
- bootloader, firmware, kernel, kernel configuration, BSP, Yocto manifest/layers, image profile, driver or platform service change;
- workload definition, test procedure, profile, input dataset, app population, concurrency set, supported capability or power policy change;
- metric definition, marker, accounting boundary, sampling, instrument, fixture, calibration, analysis tool or uncertainty method change;
- supported ambient, battery-age, signal/network, display or thermal operating envelope change;
- newly discovered shared-resource cost, attribution overlap, safety limit, regulatory obligation or material defect.

A trigger does not silently rewrite history or automatically invalidate an old result for the configuration it actually measured. Retain the historical baseline and accepted revision. Mark applicability to the changed configuration as REVIEW_REQUIRED/UNPROVEN until a documented impact assessment determines whether the evidence remains comparable, a bridge study is valid, or fresh measurements and approval are required.

For a new board/firmware/kernel or other materially changed configuration, do not compare results by name alone. A bridge study may preserve a comparison only when common workloads, measurement boundaries, instruments/normalization and overlapping configurations establish a defensible relationship. Otherwise establish a new baseline and keep cross-configuration claims separate.

### 8.6 Release use, waivers and exceptions

Only an explicitly approved release policy may make a budget threshold a release gate. A release-gating performance test MUST map to stable requirements or a documented release policy and to a maintained SPEC/26 test/analysis record. Its result must be tied to the exact candidate source, resolved build inputs, artifact digest, hardware compatibility and release evidence under SPEC/25. An accepted budget is not, by itself, approval to promote an artifact.

Apply the failure and waiver rules in SPEC/26 §24–§25 and the release-promotion rules in SPEC/25 §15. In particular:
- missing, skipped, blocked or inconclusive evidence is not a pass;
- retries do not erase an unexplained failure;
- quarantine requires a named owner, linked issue, risk classification, bounded scope and expiry/review condition;
- a noncritical exception requires documented impact, mitigation, named risk-acceptance authority and bounded release/time applicability;
- safety-critical, unlawful, mandatory regulatory, critical security, data-integrity and essential communication failures MUST NOT be waived through a performance budget or schedule pressure.

Every accepted exception must record affected requirement, budget and configuration revisions; evidence and uncertainty; residual impact; mitigation/workaround; owner and authorized approver; affected release(s); disclosure where relevant; and expiry/review trigger. An exception does not change the underlying measurement, convert a FAIL into a PASS, consume an independent safety margin or make an unsupported profile supported.

This section does not change prototype gates. G0 remains governed by SPEC/34 and its authorized decision records; passing a static check or accepting a budget cannot pass G0, authorize P0 implementation/builds or grant a higher prototype evidence level.

### 8.7 Budget review and re-acceptance

Review a budget when its applicability changes, a regression is confirmed, a conflict remains open, an exception expires, evidence is invalidated, the owning requirement changes or a new safety/platform constraint is introduced. Review may conclude that the existing accepted revision remains valid for its original scope, a successor revision is required, the profile must be narrowed/degraded, or the budget must be withdrawn. Record the conclusion and rationale.

A successor budget revision MUST preserve links to the prior revision, baseline, requirements, WKL/procedure, SPEC/26 evidence and any superseded threshold. The previous accepted revision remains historically retained and is marked SUPERSEDED only when its approved successor is accepted for the relevant replacement scope. Never edit a historical accepted record in place to make an old result appear to match a new target.

The review package must include the budget and feasibility revisions, applicable baseline and threshold, exact evidence/artifact identity, comparability and uncertainty analysis, regression disposition, affected service owners, residual limitations, exceptions and authorized decision. Where an owner, reviewer, approver or evidence source is not available, record the gap explicitly and leave the decision OPEN.

### 8.8 Acceptance boundary

A workload catalogue entry, a measured baseline, a proposed budget, an accepted budget, a release threshold and a promoted release artifact are different maturity objects. Their state transitions require their own evidence and authority. Do not infer one from another.

No product-level latency, memory, energy, thermal, battery-life, throughput or wakeup target is established by this policy. No value is accepted merely because it appears in a benchmark report. Quantitative limits remain OPEN until representative evidence, configuration scope, uncertainty, named ownership and explicit approval satisfy §5.8, §5.13, §5.14 and this section.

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
- **PERF-027** Physical claims for battery, charging and energy, thermal, acoustic, RF and antenna, display and touch, camera and imaging, GNSS and location, and physical sensor performance shall be backed by appropriate physical-device evidence. Software-only or emulated evidence may support only the software behavior actually exercised; it shall not substantiate physical quality, RF, energy, thermal or accuracy claims.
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

- Issues: #17, #26, #48, #54, #88, #91, #103, #153 and #154.
- Related requirements: PWR, AUD, CAM, SNS, LOC, OBS, TST, REL and DUR.
- [Linux kernel cgroup v2 controller documentation](https://docs.kernel.org/admin-guide/cgroup-v2.html) — controller semantics must be checked against the pinned target kernel.
- Next: SPEC/30 — Storage, Persistence and Data Integrity.
