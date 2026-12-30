# ADR-0021 — Device Setup, Provisioning and Lifecycle

- Status: PROPOSED
- Date: 2026-12-30
- Decision owners: TALKEN maintainers

## Context

TALKEN needs one coherent lifecycle policy covering controlled manufacturing, production trust provisioning, first owner setup, optional network/SIM onboarding, data migration, reset, authenticated recovery, second-hand ownership transfer, repair/RMA and end of life.

Existing specifications already define local-first ownership, one primary owner profile, distinct device/owner/SIM identities, BFU/AFU behavior, the prohibition of universal recovery secrets, authenticated system updates and the Key Broker boundary. Lifecycle operations must compose these controls without introducing a cloud dependency or granting service personnel implicit access to personal data.

## Constraints

- Preserve accepted ADR-0004 and ADR-0005 decisions.
- Preserve the proposed hardware/key-management direction in ADR-0016 without assuming a TEE, Secure Element, RPMB, SoC, storage medium or key provider.
- SIM/eSIM and network activation remain optional for essential local setup.
- Imported data is untrusted and must be validated by its authoritative data service.
- Reset, OS recovery, bootloader unlock, ownership transfer and retirement are different operations.
- A factory reset cannot be claimed to physically sanitize every flash cell without platform-specific evidence.
- No universal recovery key, factory password or service bypass may decrypt owner data.
- Lifecycle transactions must be restart-safe and coordinate with Power Manager, Update & Recovery and Key Broker.

## Options considered

### Option A — Ad hoc setup, reset and service flows

Implement each flow independently in its owning UI or subsystem.

Advantages: initially simple and low coordination cost.

Disadvantages: inconsistent state transitions, duplicated authorization, ambiguous reset semantics, race conditions between update/recovery and reset, and unclear ownership-transfer guarantees.

### Option B — One lifecycle coordinator with domain-owned authority

Define a single logical Device Setup & Lifecycle coordinator for state transitions, checkpoints and user workflow, while retaining identity, keys, data, telephony, connectivity, recovery and diagnostics authority in their existing services.

Advantages: consistent lifecycle state, resumable transactions, explicit trust boundaries and no duplicate domain data ownership. The coordinator can be hosted in an existing process rather than forcing a new daemon.

Disadvantages: cross-service transaction design is more demanding; the coordinator itself becomes security-sensitive and must remain small.

### Option C — Centralized lifecycle daemon that owns all lifecycle data and keys

Place device identity, owner profile, reset, data migration, recovery and provisioning into one large privileged service.

Advantages: one apparent control surface.

Disadvantages: violates established data/key ownership boundaries, creates an unnecessarily broad trusted computing base and couples unrelated lifecycles.

## Decision

**Proposed: Option B.**

TALKEN SHOULD use a logical Device Setup & Lifecycle coordinator. It owns the lifecycle state machine, setup progress, operation identifiers and cross-service orchestration, but MUST NOT own domain data or raw cryptographic keys.

The coordinator SHOULD share a process with an existing trusted platform component when security, failure and lifecycle boundaries permit. A new daemon is not required by this ADR.

The lifecycle model MUST distinguish:
- manufacturing/provisioning from owner enrollment;
- provisioned/unowned from owned/active;
- lifecycle state from BFU/AFU, screen lock, boot integrity and power state;
- owner-data reset, factory reset, OS recovery, bootloader unlock, ownership transfer and retirement.

First-run setup MUST be local-first, resumable and atomic at owner enrollment. Network, SIM/eSIM and cloud services are optional. Migration is explicit and scoped; device keys, credentials, biometric templates, subscriber secrets and unsupported app-private data are never silently moved.

Reset/transfer MUST invalidate prior owner data access and owner-scoped grants. After the reset commit point, interruption MUST continue erasure and MUST NOT restore the previous owner's access. Cryptographic erasure or physical sanitization claims require evidence on the selected storage/key architecture.

Recovery MUST authenticate software and preserve BFU/AFU boundaries. Repair/service access MUST be authenticated and constrained, and MUST NOT imply owner-data access. Ownership transfer and retirement must include device-trust and subscriber-lifecycle consequences without claiming that offline remote revocation has already completed.

## Consequences

### Positive

- The device follows one explicit lifecycle from factory to retirement.
- First-run setup works offline and can recover from interruption.
- Existing domain services remain authoritative for data and keys.
- Reset and transfer have precise and testable security semantics.
- Repairability is compatible with owner-data confidentiality.
- Hardware-specific choices remain open until evidence exists.

### Negative and risks

- A cross-service lifecycle transaction needs careful idempotency, checkpoint and failure design.
- Secure erase guarantees depend on the eventual storage and key architecture.
- Some repair or board-replacement cases may make owner data unrecoverable by design.
- eSIM transfer, certificate revocation and remote device registry behavior depend on external providers and may be unavailable offline.

### Deferred

- Exact setup screen order and optional fields.
- Manufacturing partner, station hardware and provisioning protocol.
- Device identity certificate format and remote registry/revocation infrastructure.
- Supported migration data categories and transport.
- Backup container format and optional cloud services.
- Specific recovery media/entry mechanism and service-mode implementation.
- Physical sanitization procedure and quantified hardware erase guarantees.

## Validation

Before production approval, validate:
1. State-transition and authorization tests across all lifecycle states.
2. Interrupted and resumed first-run setup without duplicate ownership.
3. Unique production device provisioning and quarantine on failure.
4. Offline first boot without network, SIM or cloud.
5. Import validation, malicious-input handling, interruption and duplicate behavior.
6. BFU/AFU preservation through reset, recovery, service and reboot.
7. Reset commit-point behavior under power loss and storage/key failures.
8. Signature, compatibility and anti-rollback enforcement in recovery.
9. Ownership transfer, previous-owner-data inaccessibility, eSIM/SIM handling and second-owner setup.
10. Authenticated service access, repair/board-replacement consequences and diagnostics minimization.
11. Hardware-specific evidence for key invalidation and any cryptographic/physical sanitization claim.
12. Power, thermal and update/reset concurrency behavior.

A software simulation is useful for state-machine and transaction testing but cannot establish hardware root-of-trust, secure-element isolation, flash sanitization or physical power-loss guarantees.

## References

- [24 — Device Setup, Provisioning and Lifecycle Architecture](../24-device-setup-provisioning-and-lifecycle.md)
- [ADR-0004 — Defense-in-Depth Security Baseline](ADR-0004-security-baseline.md)
- [ADR-0005 — Local-First Single-Owner Identity and Data Model](ADR-0005-data-identity.md)
- [ADR-0016 — Hardware-Rooted Trust and Brokered Key Management](ADR-0016-trusted-hardware-and-key-management.md)
- [07 — Security Architecture](../07-security-architecture.md)
- [08 — Data and Identity Architecture](../08-data-and-identity-architecture.md)
- [19 — Trusted Hardware and Key Management Architecture](../19-trusted-hardware-and-key-management-architecture.md)
