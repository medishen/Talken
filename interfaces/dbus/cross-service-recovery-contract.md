# Cross-service operation, crash recovery and consistency contract

- **Status:** PROPOSED; architecture contract only.
- **Evidence:** no distributed transaction manager, journal implementation, outbox, inbox or runtime test is claimed.
- **Gate:** G0 BLOCKED; ADR-0031 PROPOSED; P0 NOT STARTED.

## 1. Objective and boundary

TALKEN services own separate authoritative domains. A workflow spanning services must not pretend that several local databases form one atomic transaction. This contract defines durable progress, idempotent participant commands, crash reconciliation, notification delivery and explicit partial/compensation outcomes.

The canonical machine-readable model is [cross-service-recovery-contract.json](cross-service-recovery-contract.json). It does not introduce a global database, generic transaction daemon or new authority over domain records.

## 2. Transaction classes

1. **Local atomic transaction:** one service owns all affected records and commits them in its local storage transaction.
2. **Coordinated workflow:** multiple owners each commit locally. The coordinator records durable progress and reconciles participants. The result is not globally atomic; partial states are explicit.
3. **Best-effort notification:** the owner has already committed. A notification is a hint/projection update, never the authoritative record.

Prefer local atomicity whenever possible. Do not split a domain mutation across services merely to centralize control.

## 3. Durable operation identity

A coordinated operation has a stable, opaque operation_id, participant-specific operation IDs, a versioned request fingerprint and an explicit schema/API version. The same operation ID plus same fingerprint is a replay; the same ID with a different fingerprint is IdempotencyConflict.

The ID is not an authorization token. Every replay, status query, cancellation or compensation is independently authorized against current policy and current session state. A journal must never revive a stale owner session.

## 4. Coordinator and participant protocol

The workflow owner persists intent before dispatching a participant command. Each participant stores its deduplication record in the same local transaction as its business mutation. In-memory deduplication is insufficient.

A participant must accept a stable participant operation ID and request fingerprint, atomically record deduplication outcome with its local mutation, return the prior outcome for a matching replay, reject a fingerprint mismatch without mutation, provide an authorized status/reconciliation query, and reply COMMITTED only after its documented local durability boundary.

The coordinator persists each confirmed transition before dispatching the next dependent action. If a reply is lost, the outcome is UNKNOWN and the coordinator reconciles; it does not assume failure or success.

## 5. Recovery state machine

Coordinator states include RECORDED, DISPATCHING, WAITING, RECONCILING, COMPENSATING, SUCCEEDED, FAILED, PARTIAL_NEEDS_RECOVERY, CANCEL_REQUESTED and CANCELLED.

A lost reply leads to RECONCILING. SUCCEEDED requires every required participant to be authoritatively COMMITTED and the coordinator terminal result to be durably stored. FAILED requires known terminal rejection and no unresolved participant outcome. A partial commit remains visible as PARTIAL_NEEDS_RECOVERY; it is never rewritten as though nothing happened.

On restart, the coordinator loads and validates durable journal records, queries participants by the same stable IDs, records fresh outcomes, and resumes only with fresh authorization and deadlines. Unsupported schema or ambiguous state stops automatic progression for explicit recovery.

## 6. Outbox, inbox and events

Where a committed state change must reliably reach another service, the owner may use a transactional outbox committed atomically with the domain mutation. Delivery is at-least-once, not exactly-once. Consumers durably deduplicate event IDs; duplicate or reordered events cannot override authoritative owner state.

Events are minimized hints. Consumers re-read the authoritative owner before consequential decisions. No global total ordering is promised.

## 7. Compensation and cancellation

Compensation is a new, idempotent, separately authorized domain operation. It does not erase the fact that the original participant committed. It must have explicit domain semantics and safe preconditions. A timeout alone never triggers compensation.

If compensation is unsafe, unavailable or fails, preserve committed data and report PARTIAL_NEEDS_RECOVERY. Cancellation is complete only after all effects are known not to have committed or required compensations are durably complete.

## 8. Concurrency, errors and security

Use per-domain optimistic revisions and the smallest necessary serialization scope. Do not hold a cross-service lock while waiting for a remote participant. Stale workers must be fenced by authoritative generations/versions where required.

Typed outcomes include IdempotencyConflict, OperationUnknown, OperationExpired, ParticipantUnavailable, ParticipantVersionUnsupported, PreconditionConflict, PartialCommit and RecoveryRequired.

Journals, deduplication records and outboxes are protected service-owned state. Recovery preserves BFU/AFU, interactive lock, D-Bus sender binding, SELinux and current owner authorization. Generic metadata must not contain credentials, keys, tokens, profile values or user payloads.

## 9. Planned verification

TC-XREC-001..018 cover crashes before/after intent and participant commit, lost replies, duplicates, fingerprint conflicts, coordinator restart, lock/authorization revocation, schema mismatch, outbox duplicates/reordering, compensation, stale workers, storage failure, diagnostics outage and cancellation races.

These scenarios are planned, not implemented or executed. Host tests cannot establish physical storage power-loss guarantees; target evidence must follow SPEC/30.

## 10. Open decisions

- Workflow-by-workflow coordinator ownership and operation inventory.
- Per-service journal/deduplication storage and durability.
- Retry windows, reconciliation limits and deduplication retention.
- Outbox/inbox scope and event schemas.
- Explicit compensation semantics for each workflow.
- Journal migration compatibility across A/B update and rollback.
- Durable time representation and clock trust.
- Runtime fault-injection harness and target storage evidence.

## References

- [SPEC/30 — Storage and Data Integrity](../../SPEC/30-storage-persistence-and-data-integrity-architecture.md)
- [SPEC/28 — Reliability and Recovery](../../SPEC/28-system-reliability-fault-tolerance-and-recovery-engineering.md)
- [SPEC/24 — Device Setup and Lifecycle](../../SPEC/24-device-setup-provisioning-and-lifecycle.md)
- [Service lifecycle/readiness contract](service-lifecycle-readiness-contract.md)
- [System services](../../SPEC/10-system-services-architecture.md)
