# ADR-0033 — Service Readiness, Health and Failure Containment

- **Status:** ACCEPTED
- **Date:** 2027-01-01
- **Decision owners:** Repository owner through delegated architecture decision; this ADR does not appoint a Product Owner, Architecture Decision Authority or G0 gate approver.

## Context

TALKEN has multiple logical system services with different data ownership, trust, hardware dependencies and failure consequences. A process being alive, a systemd unit being active, or a D-Bus name being acquired does not prove that the service can safely perform every operation it exposes. At the other extreme, making every optional provider a hard startup dependency can turn a missing camera, GNSS receiver or audio backend into a whole-device outage.

The project needs one consistent health contract while preserving domain-service authority, low idle overhead, local-first operation, privacy and the existing BFU/AFU and transaction/lock-barrier guarantees.

## Constraints

- Preserve ADR-0003 power ownership, ADR-0004 security baseline, ADR-0005 local owner-data model and ADR-0007 domain-oriented service boundaries.
- Preserve SPEC/27 separation of operational logs, security events, privacy history, metrics, traces and crash records.
- Preserve SPEC/28 bounded recovery and SPEC/30 transaction durability. A restart is not proof of state recovery.
- Do not require one daemon per logical service; process boundaries remain a separate trust/lifecycle decision under Issue #50.
- Do not invent numeric startup, freshness, retry, watchdog, latency, memory or energy thresholds before the pinned target profile and workload measurements.
- Do not let Diagnostics or a health response become an authorization authority or a required dependency for service operations.
- All hardware-dependent capabilities remain conditional on component selection and appropriate evidence.

## Options considered

### Option A — Process-running or systemd-active means healthy

Advantages:
- Simple and cheap to observe.

Disadvantages:
- `Type=simple`/process existence can precede actual application initialization; a process may be alive with no usable datastore or required peer.
- A bus name or heartbeat can remain present while the event loop, critical worker or provider is unusable.
- Encourages false READY claims and stale authorization.

Rejected.

### Option B — One global all-dependencies-ready state

Advantages:
- One boolean is easy to reason about.

Disadvantages:
- Optional camera, GNSS, modem, audio or portal providers can prevent unrelated core services from becoming ready.
- It conflates product configuration (capability not selected) with runtime failure.
- It creates cyclic hard startup dependencies across security authorities and causes unnecessary restart cascades.

Rejected.

### Option C — Capability-aware service readiness with a read-only common health contract

Advantages:
- Preserves base service readiness while exposing per-capability degradation.
- Keeps direct operation authorization and dependency checks at the owning service.
- Allows Diagnostics to aggregate status without owning it.
- Separates supervisor process lifecycle from service readiness and hardware evidence.

Selected.

## Decision

TALKEN adopts **Option C**.

1. **Service and capability state are separate.** Use the lifecycle taxonomy STOPPED, STARTING, NOT_READY, READY, DEGRADED, QUIESCING, STOPPING, FAILED and UNKNOWN, with the canonical allowed transitions and bounded reason-code registry in the machine-readable matrix. A live service reports its own states; STOPPED/UNKNOWN may be derived only by an observer/supervisor when the process is absent or no trustworthy fresh observation exists. Capability states are READY, DEGRADED, UNAVAILABLE, NOT_CONFIGURED and UNKNOWN. Dependency states are READY, DEGRADED, UNAVAILABLE, STALE and UNKNOWN.
2. **READY has a narrow meaning.** It means the service's declared base contract can accept requests. It does not mean every optional provider or capability works. A missing optional capability yields DEGRADED and is represented explicitly in the capability map. Every operation rechecks its own authorization, live dependency, provider and owned-state prerequisites.
3. **The 24 logical services in SPEC/10 receive explicit readiness profiles.** Their base prerequisites, per-capability dependencies, safe missing-provider behavior and non-cascade boundaries are canonical in `interfaces/dbus/service-readiness-matrix.json`. Settings UI/API remains a client facade, not an authority or separate readiness service.
4. **One common, read-only D-Bus health interface is defined.** `org.talken.Health1.Service` at `/org/talken/Health1/Service` returns lifecycle state, ephemeral process-incarnation ID, process-local generation, CLOCK_MONOTONIC observation time, bounded capability/dependency states and a stable reason code. `StatusChanged` is event-driven. Access is restricted to Diagnostics and explicitly trusted system roles; installable applications have no access.
5. **Health is observational, never authorization.** A health record, event, generation or instance ID cannot grant access. The receiving service remains authoritative and validates every operation at call time. Failure of Diagnostics, journald or the health observer cannot block the service.
6. **Systemd owns process supervision; services own readiness and recovery semantics.** Use `Type=notify` with `READY=1` where the service supports `sd_notify`; readiness is sent only after declared base startup prerequisites and owned-state checks. `Type=dbus` proves bus-name acquisition only; `Type=exec` proves exec only. None of these signals proves every capability is available.
7. **Avoid dependency cycles.** Systemd ordering is used for foundational transport/startup. Runtime capability dependencies are checked through authoritative APIs; they do not automatically become cyclic `Requires=`/`After=` chains. A peer may be unavailable while unrelated capabilities remain usable.
8. **Restart is a new incarnation.** Each process start gets a new opaque `service_instance_id`; its generation is monotonic within that incarnation. Clients invalidate previous references, sender bindings, in-flight authorization, drain acknowledgements and cached state after process or bus restart.
9. **Retries are bounded and classified.** Only transient faults may retry using bounded exponential backoff with jitter and supervisor start-rate limits. Authorization denial, invalid input, corrupt/ambiguous state, integrity failure and unsupported hardware are not retried in a hot loop. Numeric restart limits remain open pending target evidence.
10. **Watchdogs require meaningful progress.** `WATCHDOG=1` is emitted only when service progress has been demonstrated. A separate heartbeat thread must not keep a wedged event loop or critical worker alive. Watchdog intervals remain open until worst-case operation timing is measured.
11. **Failure is contained by domain and capability.** Camera/sensor/location failures do not stop Telephony or Authentication; modem/network failures do not disable offline setup, local auth or recovery; portal backend failures deny only the affected capability; Key Broker failure never unlocks CE or silently downgrades protection; Diagnostics failure never blocks critical services.
12. **Stateful operations remain transaction-aware.** Timeout does not imply rollback, commit, successful lock or successful drain. Clients reconcile uncertain completion with operation identity/expected revision/authoritative reads. Shutdown enters QUIESCING, closes admission, settles or cancels work and preserves the Identity & Profile lock barrier.
13. **No numeric SLO or hardware claim is introduced.** Freshness intervals, startup/recovery deadlines, watchdog intervals, restart burst values, latency and resource budgets are set only after the pinned Yocto/systemd profile and representative measurements exist.

This ADR accepts the logical readiness/failure contract only. It does not authorize P0, approve ADR-0031, appoint maintainers, select process boundaries for every service, approve a systemd unit file, or claim runtime/SELinux/hardware verification.

## Consequences

### Positive
- A missing camera, GNSS, modem or portal backend cannot make unrelated core services globally unready by default.
- Health is useful for diagnostics without becoming a privilege or authorization oracle.
- Process lifecycle and capability availability have separate observable semantics.
- Restart invalidation, transaction reconciliation and lock-barrier behavior remain explicit.
- Numeric budgets remain evidence-based instead of fabricated.

### Negative and risks
- Each logical service must maintain a precise capability and dependency registry.
- Diagnostics and supervisor integrations need reliable incarnation/freshness handling.
- Capability-specific degraded UX and retry policy require implementation and fault testing.
- A common interface can itself create privacy or dependency risk if its access policy is too broad; it is therefore system-bus-only and read-only.

## Validation

- Static consistency of the JSON matrix and D-Bus interface is checked in repository tests.
- Runtime scenarios TC-SVC-001..015 are planned under Issue #146 and remain unexecuted.
- Systemd `Type=notify`, D-Bus policy, SELinux domains, unit dependencies and start-rate limits are validated on the pinned Yocto/systemd release under Issue #50 and the gated P0 work.
- Restart/lock-barrier/storage fault injection is validated with real service processes and retained evidence under Issues #146 and #156.
- Boot, restart, idle-wakeup, RSS/PSS and workload latency are measured on the target profile under Issue #153 and the platform qualification work.
- The 24 service profiles are reviewed against the authoritative service ownership map in SPEC/10 as services are implemented; no profile gives a service ownership of another domain's data.

## References

- [SPEC/10 — System Services Architecture](../10-system-services-architecture.md)
- [SPEC/27 — Observability, Diagnostics, Logging and Crash Reporting](../27-observability-diagnostics-logging-and-crash-reporting.md)
- [SPEC/28 — System Reliability](../28-system-reliability-fault-tolerance-and-recovery-engineering.md)
- [SPEC/29 — Performance and Resource Budgets](../29-performance-responsiveness-and-resource-budget-architecture.md)
- [SPEC/30 — Storage and Data Integrity](../30-storage-persistence-and-data-integrity-architecture.md)
- [Service readiness matrix](../../interfaces/dbus/service-readiness-matrix.md)
- [Common Health1 D-Bus interface](../../interfaces/dbus/org.talken.Health1.Service.xml)
- [systemd service unit documentation](https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html)
- [sd_notify documentation](https://www.freedesktop.org/software/systemd/man/latest/sd_notify.html)
- [systemd unit start rate limiting](https://www.freedesktop.org/software/systemd/man/latest/systemd.unit.html)
- [D-Bus API Design Guidelines](https://dbus.freedesktop.org/doc/dbus-api-design.html)
