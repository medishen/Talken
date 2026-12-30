# ADR-0027 — Storage and Persistence Integrity Model

- Status: PROPOSED
- Date: 2026-12-30
- Decision owners: TALKEN maintainers

## Context

A phone stores irreplaceable owner data and must remain recoverable after process failure, power interruption, storage exhaustion, update rollback and media degradation. Filesystem choice alone cannot define service-level commit semantics, data authority, encryption, integrity or backup correctness.

## Constraints

- Preserve per-domain authoritative ownership from ADR-0007 and SPEC/08.
- Preserve BFU/AFU, encryption and key-management requirements.
- Preserve RAUC A/B update and rollback safety.
- Avoid claiming persistence that the storage controller/filesystem has not demonstrated.
- Avoid selecting a filesystem or database before target hardware and workload evaluation.

## Options considered

### Option A — One filesystem/database decision for all state

Select a single filesystem and database engine as the universal persistence layer.

Advantages: fewer technologies. Disadvantages: conflates immutable system, transactional service state, media files, logs, app-private data and firmware state; may create shared failure and migration boundaries.

### Option B — Domain-owned storage with explicit durability contracts

Keep data ownership at the domain service, define storage classes and transaction semantics, then evaluate filesystem/database candidates against target hardware and workloads.

Advantages: clear ownership, independently testable durability and no premature media commitment. Disadvantages: multiple data stores and migrations require explicit coordination.

### Option C — Put all mutable state in an external cloud

Advantages: remote copy and centralized synchronization. Disadvantages: contradicts local-first/offline operation, introduces network/account dependency and does not remove local transaction or key-protection requirements.

## Decision

**PROPOSED: Option B.** TALKEN shall define persistence by data domain and durability contract, not by a universal database or filesystem. Services remain the authoritative owners of their data. Each persistent API specifies the state transition, commit point, idempotency, interruption recovery, encryption, integrity, quota, backup, migration and erase semantics.

Filesystem/database candidates are selected only after target-platform evaluation, crash-consistency testing, flash-endurance analysis and compatibility review with SELinux, fscrypt, the boot/update model and repair workflows.

## Consequences

- API responses and UI states must distinguish queued, locally committed, remotely acknowledged and backed-up data.
- Power-loss-safe commit patterns and schema migration are first-class design requirements.
- Storage selection remains OPEN; destructive guarantees cannot be claimed from host testing.
- Additional HIL work is required to prove controller-cache and flash behavior.

## Validation

- Crash/power-cut tests around file replacement, database commit, checkpoint, migration and update rollback.
- Full/read-only volume and media-error tests.
- Validate fsync/flush semantics on actual candidate media/controller.
- Validate encryption, key unavailability, owner lock state and crypto-erasure behavior.
- Backup/restore/import tests with interruption and untrusted input.

## References

- [SPEC/30 — Storage, Persistence and Data-Integrity Architecture](../30-storage-persistence-and-data-integrity-architecture.md)
- ADR-0005, ADR-0007, ADR-0016, ADR-0021, ADR-0022, ADR-0023, ADR-0024, ADR-0025
- Issues #39, #51, #137, #138, #155 and #156
