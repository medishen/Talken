# ADR-0025 — System Reliability and Fault-Tolerance Policy

- Status: PROPOSED
- Date: 2026-12-30
- Decision owners: TALKEN maintainers

## Context

TALKEN combines Linux services, hardware providers, radio/baseband, persistent owner data, an A/B update design and battery-powered operation. A process restart can restore service availability but may not restore data consistency, trust, or safety. Unbounded retries, watchdog misuse and cascading dependencies can worsen a fault.

## Constraints

- Preserve the accepted Linux/Yocto/systemd architecture and brokered-service boundaries.
- Preserve owner-data authority, BFU/AFU, verified boot, signed updates and independent battery protection.
- Do not select watchdog hardware or numerical recovery targets before platform evidence.
- Treat recovery as a potentially destructive operation with explicit data/trust consequences.
- Align fault testing with SPEC/26 and privacy-aware diagnostics with SPEC/27.

## Options considered

### Option A — Restart-first recovery

Automatically restart failing processes and reboot the device when services do not respond.

Advantages: simple initial implementation. Disadvantages: restart loops, retry storms, lost in-flight work, corruption not repaired, inability to distinguish permanent from transient faults, and device-wide outages from optional failures.

### Option B — Bounded, layered recovery with failure containment

Model failure domains, use meaningful health checks, bounded restart/retry policies, authoritative-state reconstruction, explicit degraded modes, transaction-aware recovery and authenticated system recovery.

Advantages: clearer failure behavior, reduced cascade risk, better preservation of data/security and measurable recovery. Disadvantages: more upfront state modelling, test cases and implementation work.

### Option C — Always-on supervisory controller

Delegate broad recovery decisions to an additional controller/daemon or external management processor.

Advantages: potential independent supervision. Disadvantages: extra hardware/software complexity, another trust boundary and power cost; no evidence that the target platform supports it.

## Decision

**PROPOSED: Option B.** TALKEN should use a bounded, layered recovery architecture. systemd remains the service lifecycle manager. Service watchdogs and restarts are enabled only when the service has safe reconstruction semantics. Hardware watchdog use is conditional on target-platform validation. The device enters explicit degraded states when optional providers fail; reboot, slot rollback and data erasure are not generic first-line recovery actions.

The architecture shall separate:
1. detection and health confidence;
2. containment and dependency isolation;
3. reversible recovery;
4. data reconciliation;
5. authenticated platform recovery;
6. destructive lifecycle operations requiring explicit owner authorization.

Every automatic action has finite limits and an observable outcome. Critical safety and security paths take precedence over availability.

## Consequences

Positive:
- Less chance of cascading failures and retry-induced battery drain.
- Clear separation between service restart, state recovery, OS rollback and factory reset.
- Better traceability of failure and recovery behavior.

Negative:
- Each stateful service must define restart/reconciliation behavior.
- More failure injection and long-duration testing is required.
- Numerical service-level targets remain unavailable until prototype measurements.

Neutral:
- Existing Issues #54 and #146 remain canonical for service health and end-to-end fault testing; they are extended rather than duplicated.

## Validation

- Review failure-domain/dependency graph and criticality assignment.
- Test restart storms, service hangs, stale IPC events, OOM, full/read-only storage and provider loss.
- Interrupt setup, migration, update and persistent transactions at defined commit boundaries.
- Validate RAUC boot success/rollback on an actual bootloader/board.
- Prove recovery does not bypass BFU/AFU, authorization, verified boot or independent battery protection.
- Record hardware-only claims separately from host/QEMU results.

## References

- [SPEC/28 — System Reliability, Fault Tolerance and Recovery Engineering](../28-system-reliability-fault-tolerance-and-recovery-engineering.md)
- ADR-0003, ADR-0004, ADR-0007, ADR-0016, ADR-0021, ADR-0022, ADR-0023, ADR-0024
- [systemd service watchdog and restart documentation](https://www.freedesktop.org/software/systemd/man/258/systemd.service.html)
- [Linux Watchdog API](https://docs.kernel.org/watchdog/watchdog-api.html)
- [RAUC boot success/failure handling](https://rauc.readthedocs.io/en/latest/using.html)
- Issues #31, #34, #54, #146, #151 and #152
