# ADR-0024 — Observability, Diagnostics, Logging and Crash Reporting

- Status: PROPOSED
- Date: 2026-12-30
- Decision owners: TALKEN maintainers

## Context

TALKEN needs actionable evidence when services fail, the system becomes resource-constrained, updates/recovery fail, hardware providers disappear or the phone behaves unexpectedly. The device must remain diagnosable without a cloud account or constant network connection, while respecting the local-first identity/security model and low-power design.

Existing specifications already separate privacy access history and security events from ordinary operational behavior. The project also requires bounded resources, service readiness, fault recovery, secure release evidence and owner-controlled diagnostics.

## Constraints

- Preserve the accepted Linux/systemd and domain-service architecture.
- Preserve BFU/AFU, DE/CE, app sandbox and service identity boundaries.
- Keep operational logs, security events and privacy access history distinct.
- Exclude secrets, personal content, precise location, biometric data and stable subscriber/device identifiers from default diagnostic signals.
- Bound log, metric, trace, profile, crash and export resource use.
- Avoid permanent high-rate polling or tracing that harms battery life.
- Keep local diagnosis useful offline.
- Do not introduce hidden remote support access or automatic cloud upload.
- Make diagnostics unable to block emergency calling, authentication, safety, update or recovery.

## Options considered

### Option A — General-purpose always-on telemetry stack

Deploy a permanent collector/agent with broad log, metric and trace collection and remote forwarding.

Advantages: familiar operational model and broad signal coverage.

Disadvantages: persistent CPU/memory/storage/network cost; greater attack surface; increased privacy risk; cloud dependence; and poor fit for a local-first, low-power phone.

### Option B — Local bounded signals with optional compatible adapters

Use systemd-journald as the initial system log path; define compact versioned health/metrics interfaces in existing services; enable cross-service traces and deep profiling only when sampled or explicitly activated; retain only bounded crash summaries by default; provide an owner-controlled encrypted/minimized diagnostic bundle. Adopt OpenTelemetry-compatible semantic naming where useful, without requiring the full SDK/Collector on every device.

Advantages: low idle overhead, offline capability, explicit privacy and access control, and replaceable exporters without locking the product to one vendor.

Disadvantages: more deliberate schema and adapter design; less out-of-the-box remote aggregation; requires local diagnostic UI and clear export workflows.

### Option C — Minimal journald-only logging

Use only journal messages and manual shell inspection.

Advantages: minimal components and low initial implementation cost.

Disadvantages: no coherent resource metrics, operation correlation, health contract, crash privacy model or owner-friendly diagnostic export; difficult cross-service failure analysis.

## Decision

**Proposed: Option B.**

TALKEN SHOULD adopt local, bounded and privacy-preserving observability.

- systemd-journald is the initial system-log integration point, subject to Yocto/systemd validation and an explicit storage/rate/retention configuration.
- Critical services expose compact versioned health/readiness contracts; readiness is distinct from process-running state.
- Metrics use documented units and low-cardinality dimensions. Linux PSI is a candidate resource-pressure source where supported.
- Cross-service trace correlation is optional, bounded and privacy-filtered. OpenTelemetry semantic conventions may be adopted for interoperability, but an always-on Collector/SDK is not required by this ADR.
- ftrace/perf/eBPF and other deep diagnostics remain restricted diagnostic/development capabilities; no framework is selected as a production dependency.
- Production crash handling captures bounded metadata and safe stack information. Raw core dumps are not persisted by default; sensitive services should disable raw core generation unless a narrow exception is approved.
- pstore/ramoops or equivalent kernel crash persistence is evaluated only if candidate platform support and privacy/storage behavior justify it.
- A Diagnostics Coordinator logically gathers selected evidence, redacts/minimizes it, prepares owner-authorized encrypted bundles and handles expiry/cleanup; it does not own security, privacy-history or domain data authority.
- Remote analytics/export is off by default. Essential observability works locally and offline.

Operational logs, security events, privacy history, metrics, traces, profiles, crash records and product analytics have separate schemas, purpose, access and retention.

## Consequences

### Positive

- The device can explain common failures without a cloud service.
- Diagnostic data is minimized at the source and kept under explicit local access control.
- Idle monitoring and storage pressure can be measured and bounded.
- Cross-service workflows can be correlated without collecting personal payloads.
- Raw memory disclosure is not the default crash-reporting behavior.
- Owner and repair workflows receive useful diagnostics without granting access to owner content.

### Negative and risks

- A useful diagnostic experience needs stable schemas, field classification and maintenance.
- Restrictive privacy policy may reduce the information available for some difficult bugs.
- Persistent journal, crash and trace storage must be sized and validated against flash wear and the actual storage layout.
- Symbol archives and diagnostic bundles need access, retention and integrity controls.
- Hardware-dependent kernel crash persistence and resource metrics may not be available on every candidate SoC/kernel.

### Deferred

- Exact systemd/journald version and journal storage mode/quotas.
- OpenTelemetry SDK/adapter and whether any collector is needed.
- PSI and cgroup metrics availability on candidate kernel/BSP.
- Trace context transport across D-Bus and long-running operations.
- eBPF/perf/ftrace production diagnostic policy.
- Core-dump allowlist and exact systemd-coredump configuration.
- pstore/ramoops or other kernel crash-persistence implementation.
- Diagnostic bundle schema, destination and encryption recipient.
- Remote opt-in analytics, if ever proposed.
- Numeric overhead, storage, retention and power targets.

## Validation

1. Verify structured event schemas, rate limits and per-service isolation.
2. Confirm sensitive values are rejected/redacted at source and absent from default logs, metrics, traces and bundles.
3. Verify ordinary apps cannot read system logs, kernel logs, other apps' logs or diagnostic bundles.
4. Test storage exhaustion/read-only behavior and bounded volatile fallback.
5. Verify health/readiness state against real service/dependency state through crash/restart.
6. Measure normal logging/metrics CPU, RAM, wakeup, storage-write and energy overhead on candidate hardware.
7. Verify trace propagation and bounded drop behavior across asynchronous D-Bus operations.
8. Confirm no raw production core dumps are retained by default and validate any exceptional allowlist.
9. Test stack/build-ID symbolication against the exact release symbols.
10. Validate owner-controlled bundle preview, minimization, encryption, cancel, expiry and temporary-data cleanup.
11. Test offline operation, BFU/AFU redaction, recovery and service/RMA access.
12. Verify that diagnostics cannot interfere with telephony, authentication, safety, update/recovery or emergency behavior.

No implementation, crash-capture, telemetry or hardware result is implied by approval of this ADR.

## References

- [27 — Observability, Diagnostics, Logging and Crash Reporting](../27-observability-diagnostics-logging-and-crash-reporting.md)
- [ADR-0003 — Hierarchical Power Management Architecture](ADR-0003-power-architecture.md)
- [ADR-0004 — Defense-in-Depth Security Baseline](ADR-0004-security-baseline.md)
- [ADR-0005 — Local-First Single-Owner Identity and Data Model](ADR-0005-data-identity.md)
- [ADR-0007 — Domain-Oriented, Brokered System Services](ADR-0007-system-services.md)
- [ADR-0022 — Build System, CI/CD and Release Engineering](ADR-0022-build-and-release-engineering.md)
- [ADR-0023 — Testing Strategy, QA and Verification Engineering](ADR-0023-testing-qa-and-verification-engineering.md)
- [systemd-journald](https://www.freedesktop.org/software/systemd/man/latest/journald.conf.html)
- [systemd-coredump](https://www.freedesktop.org/software/systemd/man/latest/systemd-coredump.html)
- [OpenTelemetry Semantic Conventions](https://opentelemetry.io/docs/specs/semconv/)
- [Linux PSI](https://docs.kernel.org/accounting/psi.html)
- [Linux ftrace](https://docs.kernel.org/trace/ftrace.html)
