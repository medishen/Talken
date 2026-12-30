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

A versioned workload catalogue is the basis for budgets and benchmarks. Each workload defines device state, user activity, network/operator conditions, app mix, duration, repeat count, ambient temperature, battery state, screen brightness/refresh behavior, background services, measurement tools and expected outcome.

The initial catalogue shall include at least:
1. cold boot to authenticated-ready and warm reboot to core-ready;
2. first boot/setup, owner enrollment and unlock;
3. screen-off connected idle, disconnected idle and deep suspend/resume;
4. home-shell navigation, app launch, touch interaction, scrolling and animations;
5. incoming/outgoing call, call waiting, audio route change and emergency-call attempt path;
6. messaging send/receive, notification delivery and contact lookup;
7. Wi-Fi/cellular attach, handover, weak-signal connected idle, data transfer and hotspot if selected;
8. Bluetooth accessory attach/audio and idle scanning if enabled;
9. camera preview, capture, encode, save and gallery review;
10. GNSS acquisition, foreground navigation and background location where permitted;
11. audio playback, capture, notification mixing and call audio;
12. app installation, update, launch, suspend, resume and removal;
13. OS update, reboot, health gate and rollback;
14. backup/export/import, restore, reset and recovery;
15. high memory pressure, storage pressure, thermal stress and provider failure;
16. long idle/soak with realistic notifications, radio paging and scheduled maintenance.

Each scenario must be tagged as mandatory v1, optional v1, deferred or hardware-dependent. A scenario cannot be used to claim support for hardware not present.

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

- Use fixed and recorded build manifests, kernel config, firmware, app versions, board revision and test fixture.
- Define cold/warm state and clear cache policy; never compare unlike initial conditions.
- Use repeated runs and report spread, outliers, confidence and environmental/network variation.
- Collect timestamp-aligned logs, counters, traces and external power/thermal instruments where relevant.
- Measure diagnostic overhead and run a low-overhead baseline.
- Avoid tracing or profiling that materially changes scheduling, power or latency without recording that effect.
- Store test inputs and synthetic datasets; do not capture personal user content.
- Tie every result to test IDs and artifact digests through SPEC/26.
- Host and QEMU results are useful for software regressions but do not validate device energy, RF, thermal, acoustic, panel or physical input performance.

## 8. Acceptance and regression policy

The performance baseline is workload-specific and versioned. A regression is a statistically and practically meaningful deterioration against a comparable baseline, not every noisy percentage change. Critical paths have release gates; other metrics may have monitored thresholds or trend alerts. Thresholds require explicit owner, justification, measurement repeatability and exception expiry.

If performance and safety/security conflict, safety and security win. If a target is missed, the response is to profile, isolate the bottleneck, revise architecture or transparently revise the product requirement—not silently disable security, diagnostics privacy, accessibility, data integrity or essential background operation.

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
