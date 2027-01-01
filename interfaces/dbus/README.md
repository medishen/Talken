# TALKEN D-Bus interface contracts

This directory contains canonical D-Bus Object Introspection XML for TALKEN system services. XML is the machine-readable API contract. Companion documentation defines authorization, data classification, method errors, persistence semantics and implementation constraints that D-Bus introspection XML does not fully express.

## Common sender authorization baseline

All privileged TALKEN D-Bus interfaces follow [ADR-0040 — D-Bus Sender Authorization and Service Access Control](../../SPEC/decisions/ADR-0040-dbus-sender-authorization-and-service-access-control.md), the [machine-readable baseline](authorization-baseline.json) and [human-readable contract](authorization-baseline.md).

The receiver authenticates the actual unique D-Bus sender and bus/kernel-provided Unix UID and SELinux label; PID is supplementary only. D-Bus routing policy, SELinux MAC and receiver-side method authorization are independent layers. The existing [method authorization matrix](dbus-selinux-authorization-matrix.json) covers the initial Identity & Profile, Session Manager and Authentication contracts only; every new privileged method must be added before exposure. Signals and properties require explicit subscriber rules too.

Installable-app identity is derived by the trusted portal from the live sandbox/runtime connection and Package Manager package/publisher metadata. The privileged backend authenticates the portal's own system-bus sender and applies its own method allowlist. Caller-supplied app IDs or publisher strings are never proof.

## Naming and compatibility

The initial Identity & Profile Service contract uses:

| Item | Value |
|---|---|
| System-bus name | org.talken.Identity1 |
| Object path | /org/talken/Identity1/ProfilePreferences |
| Interface | org.talken.Identity1.ProfilePreferences |
| Canonical XML | [org.talken.Identity1.ProfilePreferences.xml](org.talken.Identity1.ProfilePreferences.xml) |
| Major version | 1 |

This follows the bus/interface/path pattern in [SPEC/10 §4.3](../../SPEC/10-system-services-architecture.md#43-service-naming-and-api-versioning). An incompatible change requires a new major service/interface version and a migration plan. Compatible additions may be made within version 1 only when they preserve existing semantics.

## Interface scope

The first contract exposes only profile-scoped preference operations:

| Method | Input | Output | Purpose |
|---|---|---|---|
| GetPreference | key: s | value: v, revision: t | Read one allow-listed preference |
| SetPreference | key: s, value: v, expected_revision: t | new_revision: t | Compare-and-set a preference |
| ResetPreference | key: s, expected_revision: t | new_revision: t | Restore the schema default |

s is a D-Bus string, v a D-Bus variant, and t an unsigned 64-bit integer. The variant is not an arbitrary untyped storage escape hatch: every preference key has a fixed value signature and validation rule in the service's allow-list. Version 1 initially defines exactly one key:

| Key | D-Bus value signature | Allowed values | Default |
|---|---|---|---|
| shell.appearance.theme | s | system, light, dark | system |

Unsupported keys, signatures and values are rejected. The theme key/value set is only the first P0 contract-test fixture; it is not a final visual-design or product customization commitment. Adding keys or changing value semantics requires review of schema compatibility, localization behavior, privacy classification and migration/default behavior. User-visible localized strings are not stored as preference identifiers or enum values.

The interface does not expose a generic profile database, arbitrary key/value enumeration, credential operations, key release, profile deletion, or caller-selected profile identifiers. Profile lifecycle and Authentication/Key Broker operations remain separate parts of the Identity/Profile architecture and must follow [Issue #35](https://github.com/medishen/Talken/issues/35) and their own authorization review.

## Authority and caller authorization

The **Identity & Profile Service** is the sole logical owner of owner-profile metadata and profile-scoped preference records. The **Device Configuration Service** owns device-wide configuration policy/state. Connectivity, Power, Audio, Camera, Location, Permission/Portal and other domain policies remain with their authoritative domain services. The Settings UI is a client/facade and has no independent authority to approve or persist those changes.

These methods are internal system-service APIs on the D-Bus system bus, not app-facing session-bus portal APIs. Installable applications must not call this interface directly; any permitted app capability is mediated by the Permission & Portal Broker and a narrow portal API.

For each method, the service must:
1. obtain the caller's unique D-Bus name and bus-supplied peer credentials (UID/PID and security label where supported);
2. apply explicit D-Bus policy and SELinux authorization for the trusted TALKEN system-shell/session component;
3. resolve the caller to the active interactive owner session through trusted Session Manager state, rather than accepting a profile ID or owner ID from the caller;
4. verify authoritative Authentication Service state and require an authenticated, unlocked owner session;
5. deny by default when caller identity, session association, owner state or authorization cannot be established.

A successful system-bus connection alone is not authorization. Identity & Profile Service does not verify the owner's credential, mint authentication success, or release encryption keys. Authentication Service owns credential verification and lock/unlock outcomes; Key Broker owns controlled key activation/release. Neither a profile identifier nor a caller-supplied Boolean such as authenticated=true may be treated as proof of owner authorization.

The exact Unix service account names, SELinux type names and D-Bus policy file are implementation outputs of the pinned platform/build work. They must be explicit, least-privilege and tested together; this interface document does not invent those platform-specific identifiers.

## Caller binding and interactive lock barrier

The owner/profile session authorization and lock-race semantics are defined in [identity-profile-authorization.md](identity-profile-authorization.md). That companion contract is normative for implementation review: it distinguishes BFU/AFU from interactive lock state, binds the actual D-Bus sender through Session Manager and Authentication Service, and requires a lock barrier so no interactive profile operation commits or discloses data after lock completion. Its 12 AUTH scenarios are planned runtime tests, not executed results.

The method-by-method authorization gate and error crosswalk is also recorded in the [machine-readable authorization matrix](profile-preference-authorization-matrix.json). It is a **PROPOSED** contract input checked by the static test suite; it does not define concrete Unix identities, SELinux labels or a runtime policy file.

The supporting Session Manager / Authentication Service exchange is specified in [identity-session-auth-exchange.md](identity-session-auth-exchange.md) and [identity-session-auth-exchange.json](identity-session-auth-exchange.json). These define semantic request/response state, binding and authentication generations, restart invalidation, lock/unlock ordering and contradiction handling. They do not yet define private D-Bus wire methods or claim runtime enforcement.

The **proposed** private method signatures are now recorded in [internal-session-auth-wire-contract.md](internal-session-auth-wire-contract.md), [internal-session-auth-wire-contract.json](internal-session-auth-wire-contract.json), and three canonical proposed XML files: [Session Manager](org.talken.Session1.InternalBinding.xml), [Authentication Service](org.talken.Authentication1.InternalOwnerSession.xml), and [Identity & Profile lock drain](org.talken.Identity1.InternalSessionControl.xml). The methods remain private to trusted system services; their caller allowlists and wire signatures are checked by static tests. They are not yet approved or implemented.

## Owner-data and BFU/AFU boundary

Profile preferences are owner-private data and follow the owner-data protection policy. They are unavailable in BFU after boot/reboot until successful local owner authentication, and the interactive Settings methods also require an unlocked owner session. A screen lock prevents interactive Settings access even where AFU background services retain separately approved access to other owner data.

The first P0 contract test may use a synthetic development-owner context only inside an isolated test configuration. The test provider must be injected into a test-only service build/fixture, expose no production D-Bus method for impersonating an owner, and be absent from production artifacts. It does not validate production authentication, CE key release, hardware-backed identity, secure boot, or BFU/AFU enforcement.

## Revision and persistence semantics

Each preference has a per-key unsigned 64-bit revision:
- An unset preference has its schema default and revision 0.
- A successful effective value change increments the revision by exactly one.
- A no-op set/reset leaves the revision unchanged.
- A mutation succeeds only when expected_revision equals the current revision; otherwise it returns RevisionConflict without modifying state.
- Revision wraparound is forbidden; an exhausted revision is a terminal error requiring an explicit service/data migration.
- Compare, validation, mutation and revision update are one serialized logical transaction for that key.
- The method reply is sent only after the service's documented local-commit boundary. The exact database, filesystem and flush mechanism remain unselected pending the storage/platform evidence in SPEC/30.
- A crash before commit leaves the old committed value authoritative. A crash after commit may occur before the reply; after reconnect the client must read authoritative state. If the desired value is already present, the client can reconcile success; it must not blindly retry using a stale revision.
- A full, read-only, corrupt or unavailable store fails closed. The service must not silently reset, format or recreate owner data.

No broadcast signal is defined for preference values or revisions. Clients use the method reply and re-read after service restart/reconnect. This avoids creating a second event channel or leaking profile changes to unrelated listeners.

## Method errors

The following stable errors are part of version 1. They are returned as D-Bus method errors; the XML introspection format does not encode method error declarations, so this table is normative companion documentation.

| Error | Meaning |
|---|---|
| org.talken.Identity1.Error.NotAuthorized | Caller is not an approved system component or cannot be bound to the active owner session |
| org.talken.Identity1.Error.OwnerUnavailable | No valid owner profile/session is available |
| org.talken.Identity1.Error.OwnerLocked | BFU or interactive owner session is locked |
| org.talken.Identity1.Error.ServiceNotReady | Service/dependency state does not permit the operation |
| org.talken.Identity1.Error.UnknownPreference | Key is not in the service allow-list |
| org.talken.Identity1.Error.InvalidValue | Variant signature or value is invalid for the key |
| org.talken.Identity1.Error.RevisionConflict | Expected and authoritative revisions differ |
| org.talken.Identity1.Error.StorageUnavailable | Authoritative store is unavailable, full or read-only |
| org.talken.Identity1.Error.CommitFailed | The documented transaction did not commit |
| org.talken.Identity1.Error.RevisionExhausted | The per-key revision counter cannot advance; the mutation is rejected pending an explicit migration |

Error messages and logs must not include preference values, owner identifiers, credential material or unrelated profile data. Invalid/unknown keys may be named only where that does not disclose protected schema information to an unauthorized caller; authorization must occur before profile-state disclosure.

## Client and service lifecycle

- Clients treat owner/session state and preference values as authoritative only after a successful method reply/read.
- After service loss, timeout or reconnect, clients reacquire the well-known service and re-read required state; they must not present stale cached data as current.
- A mutation interrupted before the commit reply is reconciled by reading the current value/revision; no blind retry with stale revision.
- The service reports readiness and degraded/dependency state through the common service-health contract in Issue #54 / SPEC/27, not by adding an ad-hoc property to this preference interface.
- Service restart must not transfer data ownership to the Settings UI or Device Configuration Service.

## Contract verification boundary

tests/test_dbus_contracts.py performs static contract checks over the XML and this companion document. Passing those tests proves only that the checked interface shape and written invariants remain structurally consistent. It does not prove a running D-Bus service, runtime D-Bus policy, Unix credentials, SELinux enforcement, Session Manager integration, Authentication Service integration, durable storage, or hardware behavior. Those require implementation and separate execution evidence under Issues #35, #41, #49, #54, #143 and #166.


## Least-privilege D-Bus and SELinux policy design

The method-level caller allowlists for the profile-preference interface and the three proposed private Session Manager / Authentication interfaces are recorded in [dbus-selinux-authorization-matrix.json](dbus-selinux-authorization-matrix.json). The companion [policy design](dbus-selinux-policy-design.md) separates D-Bus routing restrictions, SELinux confinement and mandatory receiver-side authorization. It includes a non-installable D-Bus shape template and intentionally leaves service UIDs, process boundaries and SELinux types OPEN until the pinned Yocto/security profile is selected. This is a **PROPOSED** design input; it does not claim runtime enforcement or authorize P0.

## Service process isolation and lifecycle

The proposed process boundary, ownership, readiness and restart model for Identity & Profile, Session Manager, Authentication and the trusted shell is recorded in [service-process-isolation-model.json](service-process-isolation-model.json), with rationale and a systemd hardening review checklist in [service-process-isolation.md](service-process-isolation.md). The three privileged authorities are proposed as separate processes; exact Unix accounts, SELinux domains, unit dependencies and resource budgets remain OPEN. No unit files or runtime evidence are claimed.


## Power Manager — version 1

The canonical system-bus contract is [org.talken.Power1.Manager.xml](org.talken.Power1.Manager.xml). The companion [power-manager-contract.md](power-manager-contract.md) defines the base-state/overlay model, transitions, suspend guards, caller authorization, bounded inhibitor leases, error semantics and restart/failure behavior. The Power Manager is the sole product-policy coordinator; applications do not call this privileged interface.

Static checks in `tests/test_dbus_contracts.py` verify the XML shape and the written policy invariants only. They do not prove runtime D-Bus/SELinux enforcement, suspend/resume behavior, a hardware wake path, or power measurements. Numeric inhibitor caps and hardware-specific wake/suspend decisions remain open until a candidate platform is measured and approved.

## Common service health contract

The read-only [org.talken.Health1.Service.xml](org.talken.Health1.Service.xml) interface provides a bounded lifecycle/capability/dependency observation to trusted Diagnostics and system roles. Its semantics, access restrictions, freshness, privacy and error contract are in [service-health-contract.md](service-health-contract.md). Per-service readiness and failure boundaries for all 24 SPEC/10 logical services are in [service-readiness-matrix.json](service-readiness-matrix.json) and [service-readiness-matrix.md](service-readiness-matrix.md). Health is not an authorization decision and no application receives this interface.

## Owner profile lifecycle contract

The versioned [org.talken.Identity1.OwnerLifecycle.xml](org.talken.Identity1.OwnerLifecycle.xml) interface exposes lifecycle state and operation-bound enrollment/removal transitions to the trusted Device Setup & Lifecycle Coordinator. Its authorization, state machine, idempotency, participant ordering and restart semantics are defined in [owner-lifecycle-contract.md](owner-lifecycle-contract.md), under [ADR-0036](../../SPEC/decisions/ADR-0036-owner-profile-lifecycle-and-identity-service-contract.md). It does not expose owner IDs, credentials, raw keys or generic owner data. Authentication, Key Broker, Session Manager, Permission Broker and domain data ownership remain separate.

## Owner profile lifecycle

The canonical [org.talken.Identity1.OwnerLifecycle.xml](org.talken.Identity1.OwnerLifecycle.xml) API controls only owner-profile lifecycle metadata and state transitions. The authorization, operation-ID idempotency, state machine, enrollment/removal sequence, failure and restart semantics are defined in [owner-lifecycle-contract.md](owner-lifecycle-contract.md), under [ADR-0036](../../SPEC/decisions/ADR-0036-owner-profile-lifecycle-and-identity-service-contract.md). The API is restricted to the trusted Device Setup & Lifecycle Coordinator and trusted observers; it does not accept profile IDs, credentials, keys or authentication Booleans.

## References

- [SPEC/08 — Data and Identity](../../SPEC/08-data-and-identity-architecture.md)
- [SPEC/10 — System Services](../../SPEC/10-system-services-architecture.md)
- [SPEC/30 — Storage and Persistence](../../SPEC/30-storage-persistence-and-data-integrity-architecture.md)
- [SPEC/34 — Prototype Readiness](../../SPEC/34-prototype-readiness-and-architecture-baseline.md)
- Issues: [#35](https://github.com/medishen/Talken/issues/35), [#41](https://github.com/medishen/Talken/issues/41), [#49](https://github.com/medishen/Talken/issues/49), [#54](https://github.com/medishen/Talken/issues/54), [#143](https://github.com/medishen/Talken/issues/143), [#166](https://github.com/medishen/Talken/issues/166)

## Critical service lifecycle and readiness contract

The proposed lifecycle contract in [service-lifecycle-readiness-contract.json](service-lifecycle-readiness-contract.json) and [service-lifecycle-readiness-contract.md](service-lifecycle-readiness-contract.md) defines readiness states, per-service prerequisites, dependency-loss behavior, monotonic deadlines, graceful shutdown, restart/backoff and watchdog principles. Numeric budgets and platform-specific unit settings remain OPEN pending target measurements. It preserves the private Session/Auth lock drain barrier. Static tests validate written consistency only; runtime scenarios TC-LIFE-001..014 are planned and not executed.

## Cross-service operation and crash recovery

The proposed [cross-service recovery contract](cross-service-recovery-contract.md) and [machine-readable model](cross-service-recovery-contract.json) define local atomic transactions versus coordinated workflows, durable operation identity, participant deduplication, crash reconciliation, outbox/inbox, compensation and partial-commit states. It does not introduce a global transaction manager or claim exactly-once delivery. Runtime scenarios TC-XREC-001..018 are planned only.
