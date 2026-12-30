# ADR-0026 — Workload-Based Performance and Resource-Budget Model

- Status: PROPOSED
- Date: 2026-12-30
- Decision owners: TALKEN maintainers

## Context

TALKEN prioritizes a responsive, beautiful, low-power smartphone. Peak hardware specifications and isolated benchmarks do not predict the quality of a phone under realistic radio, screen, audio, camera, background and suspend workloads. Arbitrary numeric budgets would be misleading before a platform and prototype exist.

## Constraints

- Preserve power architecture, safety, security, accessibility and privacy boundaries.
- Use the selected Yocto/Linux target as the eventual measurement environment; host/QEMU results are not physical-device proof.
- Include service and diagnostic overhead.
- Protect essential system reserves from apps and optional background work.
- Do not invent memory, energy, temperature, latency or battery-life targets.

## Options considered

### Option A — Top-down numeric targets now

Set fixed RAM, boot-time, battery-life, frame-rate and power values before hardware selection.

Advantages: apparent clarity. Disadvantages: unsupported assumptions, misleading comparisons and likely rework.

### Option B — Workload-first budgets reconciled with measurements

Define representative workloads, metric contracts and budget allocation methodology now; populate target values after hardware and prototype evidence.

Advantages: traceable and evidence-based. Disadvantages: quantitative budgets remain partially open during architecture work.

### Option C — Hardware peak benchmarks only

Choose components using peak CPU/GPU/network/storage scores.

Advantages: simple early comparison. Disadvantages: poor representation of sustained thermal behavior, idle energy, responsiveness and system-level contention.

## Decision

**PROPOSED: Option B.** TALKEN shall define workload-based, multidimensional resource budgets. Each target must be traceable to a product workload, subsystem allocation, safety margin and reproducible measurement. Top-down product envelopes must reconcile with bottom-up service/subsystem consumption. The system shall protect critical resources and defer non-essential work under pressure.

No numeric budget is accepted until representative measurements exist and an owner approves the target.

## Consequences

- Product requirements will describe workload/experience before specifying a chipset score.
- Benchmark comparisons must disclose conditions and uncertainty.
- More effort is required to maintain a coherent workload catalogue and instrumentation.
- Exact RAM, display, CPU/GPU, storage and battery selections remain OPEN.

## Validation

- Run host/QEMU tests for software regressions and selected-hardware tests for actual energy/thermal/display/radio performance.
- Measure cold/warm boot, unlock, UI responsiveness, call, radio idle/active, camera/audio, suspend, update and recovery.
- Verify runaway apps cannot starve the shell, authentication, telephony, power or recovery.
- Compare diagnostic-on/off overhead and repeated-run variability.

## References

- [SPEC/29 — Performance, Responsiveness and Resource-Budget Architecture](../29-performance-responsiveness-and-resource-budget-architecture.md)
- SPEC/06, SPEC/10, SPEC/26–28
- Linux kernel RAS and PSI documentation
- Issues #17, #26, #48, #54, #153 and #154
