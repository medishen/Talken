# TALKEN Failure-Domain, Criticality and Recovery-Policy Register

- **Status:** Proposed architecture register; not approved or implemented.
- **Machine-readable source:** [failure-domain-criticality-recovery-register.json](failure-domain-criticality-recovery-register.json).
- **Normative architecture:** [SPEC/28](28-system-reliability-fault-tolerance-and-recovery-engineering.md), [SPEC/10](10-system-services-architecture.md), [service readiness matrix](../interfaces/dbus/service-readiness-matrix.md), [cross-service recovery contract](../interfaces/dbus/cross-service-recovery-contract.md).
- **Evidence boundary:** documentation only. No runtime, target-board, modem, battery, thermal, storage-controller or watchdog behavior is claimed verified.

## 1. Purpose

This register turns the logical service and failure-domain architecture into a reviewable recovery inventory before implementation. It consolidates service criticality, accountable owner roles, readiness prerequisites, failure containment, shared-domain hypotheses and recovery contracts. It does not choose process grouping or assert that logical services are physically independent.

## 2. Criticality

| Class | Meaning |
|---|---|
| C0 | Safety/security root: independent protection, boot trust, key protection and recovery authority |
| C1 | Essential operation: authentication/session, power policy, update/recovery and trusted telephony path |
| C2 | Core user services and system capabilities |
| C3 | Optional device capabilities and supporting services |
| C4 | Ordinary applications and optional integrations |

The service-level mapping is a proposal derived from SPEC/28 and the readiness matrix. It requires first-SKU risk-owner and subsystem-owner approval. A criticality label is not a claim that the service is implemented or independently hosted.

## 3. Service and provider inventory

The JSON is canonical and contains all **25** logical services from the current service-readiness matrix. For each it records:
- C0–C4 mapping and owner role; named owner intentionally remains unassigned.
- Declared readiness prerequisites and degraded states.
- Logical failure domains and containment boundary.
- Recovery profile, trigger, data-preservation effect, idempotency and terminal outcomes.
- Retry policy and explicit OPEN deadline where platform/operation-specific timing has not been established.

Owner roles are proposed accountability boundaries, not appointments. Dependencies copied from capability readiness prerequisites remain logical edges; they are not claims of selected hardware or physical topology.

## 4. Common-mode and shared-resource review

The register links the nine existing CCF hypotheses (CCF-001..CCF-009) to the service/domain inventory. All remain **unconfirmed hypotheses**. In particular:
- shared battery/PMIC/rail/ground/reset dependencies may couple modem, audio, sensors, storage and host operation;
- shared sensor supply/reference/acquisition/calibration may defeat apparently separate thermal readings;
- shared kernel, system bus, supervisor or Power Manager may create correlated software failures;
- modem/audio, update/firmware, storage/power and supplier/manufacturing dependencies require selected-design evidence.

No physical independence, failure probability, common-cause factor, minimal cut set or hardware barrier is asserted. Resolve these using selected schematics, BSP, supplier data and approved verification.

## 5. Recovery contract

Recovery follows the SPEC/28 least-destructive-first ladder:
1. Revalidate authoritative state.
2. Retry only a classified transient, idempotent operation within a bounded budget.
3. Reconnect/re-enumerate only the affected provider.
4. Restart only the affected service when authoritative-state reconstruction is defined.
5. Degrade only the affected capability.
6. Escalate to subsystem restart/reboot only after dependency and safety review.
7. Use authenticated recovery/rollback only.
8. Reset or erase owner data only through an explicit owner-authorized lifecycle operation.

For stateful services, restart requires admission closure, explicit settlement/cancellation of in-flight work, preservation of committed data, authoritative-state reconstruction, operation-ID reconciliation and stale-generation rejection. A timeout or lost reply never proves rollback and never authorizes blind replay.

### Retry and deadline policy

The proposed baseline allows at most one automatic retry for a classified transient operation, and zero for security/integrity failures. Permanent and unknown failures are not hot-loop candidates. Any further retry requires an operation-specific policy and supervisor rate limit.

**Numeric deadlines, restart windows and backoff/jitter values remain OPEN.** SPEC/28 explicitly leaves service-specific values to the pinned platform and measured recovery behavior. Inventing timings before platform selection would create false precision; the register therefore marks these fields OPEN and blocks implementation from treating them as approved values.

## 6. Non-negotiable safety and trust boundaries

- Independent battery, cell, charger and thermal protection must not depend solely on userspace and must not be disabled by ordinary circuit breakers.
- BFU/AFU, Authentication, Key Broker and CE key release remain fail-closed.
- Owner data is never formatted, recreated, silently replaced or erased as crash recovery.
- Cryptographic erasure is NOT_VERIFIED/INCOMPLETE if any key copy/provider slot/recovery artifact is unaccounted for.
- Emergency calling is not guaranteed by software; modem, operator, RF, audio, power and regulatory dependencies remain explicit.
- Diagnostics failure must not block primary service operation or be treated as evidence that a service is healthy.

## 7. Explicit unresolved items

| ID | Open item | Why it remains open |
|---|---|---|
| OPEN-001 | Named service owners and independent reviewers | No named assignments are present in source architecture |
| OPEN-002 | Physical dependency graph | Selected board, schematics, PMIC/rail/reset/clock/bus topology and BSP are unavailable |
| OPEN-003 | Numeric deadlines, restart windows and backoff | Must be operation-specific and validated against selected platform behavior |
| OPEN-004 | C0–C4 approval | First product SKU and risk-authority review remain pending |
| OPEN-005 | Service-specific restart/checkpoint semantics | Requires implementation and authoritative-state contracts |
| OPEN-006 | Independent hardware safety behavior | Requires selected charger/cell/PMIC/thermal/watchdog evidence |
| OPEN-007 | Verification and evidence | Scenarios remain planned; no runtime or hardware execution is claimed |

## 9. Evidence and scope boundary

This register is an architecture/planning deliverable only. It does not close implementation work, approve ADR-0025, unblock G0, authorize P0, or claim product-image, QEMU, prototype or production-hardware validation. All unresolved hardware-dependent behavior remains OPEN.

## 9. Related work

- [Issue #151 — Build TALKEN failure-domain, criticality and recovery-policy register](https://github.com/medishen/Talken/issues/151)
- [Issue #146 — reliability verification and fault injection]
- [Issue #160 — common-cause and fault-tree review]
- [SPEC/28 — System Reliability, Fault Tolerance and Recovery Engineering]
