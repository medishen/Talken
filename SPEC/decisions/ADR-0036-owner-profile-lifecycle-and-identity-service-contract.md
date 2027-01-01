# ADR-0036 — Owner Profile Lifecycle and Identity Service Contract

- **Status:** ACCEPTED
- **Date:** 2027-01-01
- **Decision owners:** Repository owner through delegated architecture decision; this ADR does not appoint a Product Owner, Architecture Decision Authority or G0 gate approver.

## Context

ADR-0005 selects one local owner profile for the first generation. ADR-0032 and ADR-0035 define the encrypted owner-data and local credential/key-release boundaries. TALKEN needs one coherent owner-profile lifecycle while keeping identity metadata, credentials, keys, session state, domain data and device lifecycle under distinct authorities.

The existing profile-preference API establishes Identity & Profile Service as owner of profile-scoped preferences, but owner creation/removal and cross-service lifecycle coordination also require explicit state, authorization, idempotency and failure semantics.

## Constraints

- Preserve one local primary owner and offline setup; no mandatory cloud registration.
- Preserve BFU/AFU and interactive lock as separate state dimensions.
- Preserve the accepted separation between Identity & Profile, Authentication, Key Broker, Session Manager, Permission & Portal Broker, domain data owners and Device Setup & Lifecycle Coordinator.
- The Settings UI is a client/facade and is not a universal policy or data owner.
- No service runs as the owner merely for convenience; no raw credentials or keys are exposed.
- Cross-service operations are not globally atomic. Timeout does not imply rollback or successful completion.
- Do not require one process per logical service; process grouping remains under the system-service architecture.

## Options considered

### Option A — Identity & Profile Service owns authentication, keys and all owner data

Rejected. This collapses security authorities, creates a high-value monolithic service and violates the established Auth/Key Broker/domain data ownership boundaries.

### Option B — The shell/Settings UI creates and removes owner records directly

Rejected. UI state is untrusted; it cannot establish authenticated ownership, key readiness or transaction completion. Direct store access creates duplicate authority and bypass risk.

### Option C — Identity & Profile owns profile metadata; Device Setup & Lifecycle coordinates transactions; Auth and Key Broker own credential and key operations

Selected. This preserves single-writer data ownership and makes setup/removal a resumable, explicitly authorized cross-service workflow.

## Decision

### 1. Authority and data ownership

- **Identity & Profile Service** is the sole logical owner of the owner-profile record, opaque profile ID, profile metadata, profile lifecycle state and profile-scoped preferences.
- **Device Setup & Lifecycle Coordinator** orchestrates first-run enrollment, reset, transfer and retirement transactions. It owns only the cross-service operation journal and lifecycle progress, not profile metadata, credentials or keys.
- **Authentication Service** owns credential enrollment/verification results, BFU/AFU and interactive lock state. It never releases raw data keys.
- **Key Broker** owns owner-data key creation, wrapping/provider access, activation, revocation and destruction under ADR-0032/ADR-0035.
- **Session Manager** owns live interactive-session and caller-to-shell binding; the lock barrier remains mandatory.
- **Permission & Portal Broker** owns application grants and revocation. Contacts, Messages, Call History and other domain services remain authoritative for their own datasets.
- **Settings UI/API and trusted shell** are clients only. They do not write owner stores, verify credentials, create keys or declare a lifecycle operation complete.

These responsibilities remain separate even if an early prototype hosts more than one logical component in a process. A process split is a separate security/lifecycle decision.

### 2. Owner profile identity and record

Identity & Profile Service generates the owner profile ID using a cryptographically secure random source with at least 128 bits of unpredictable entropy. The identifier is opaque and internal; it MUST NOT derive from owner name, email, phone number, serial number, IMEI/IMSI/ICCID/EID, MAC address, device identity certificate or other hardware/subscriber identifier. Callers cannot choose or import a profile ID.

The authoritative record contains only metadata required by the service contract, such as opaque profile ID, schema/revision, lifecycle state, creation/activation metadata and owner-controlled profile preferences. It MUST NOT store raw credentials, CE/DE master keys, hardware key handles, SIM secrets or application private data. Exact user-visible profile fields remain minimal and separately classified.

### 3. Lifecycle state machine

Profile lifecycle is distinct from device lifecycle, BFU/AFU, screen lock, service readiness and power state.

The lifecycle is ABSENT → ENROLLMENT_PENDING → ACTIVE → REMOVAL_PENDING → ABSENT.

- **ABSENT:** no owner profile exists. New enrollment may begin only while the device lifecycle is PROVISIONED_UNOWNED and required trust/storage services are available.
- **ENROLLMENT_PENDING:** an operation-bound profile record and new opaque ID exist, but the owner is not active and owner-private APIs remain unavailable.
- **ACTIVE:** enrollment has committed after successful completion from Authentication Service, Key Broker and required storage/session participants.
- **REMOVAL_PENDING:** new owner operations are denied; the lifecycle coordinator is revoking grants, keys, owner data and profile state for reset/transfer/retirement.
- Return to **ABSENT** only after every mandatory participant has confirmed the specified invalidation/erasure outcome and the coordinator commits completion.

A failure during ENROLLMENT_PENDING may be aborted back to ABSENT only after the coordinator has reconciled and cleaned up every partial participant effect. Once removal enters REMOVAL_PENDING or any irreversible key/grant revocation begins, it MUST NOT be rolled back to ACTIVE. Failure leaves the record pending and the coordinator resumes recovery from its durable operation journal.

BFU/AFU and interactive session states are orthogonal. ACTIVE profile lifecycle does not mean AFU or interactive UNLOCKED. Only Authentication Service determines authentication outcomes, and Session Manager controls interactive lock/session state.

### 4. Enrollment workflow

1. Device Setup & Lifecycle verifies that the device is PROVISIONED_UNOWNED, production boot/integrity state is acceptable and required platform services are ready.
2. The trusted setup workflow collects only the owner profile metadata it actually needs. The owner credential is submitted only through the Authentication Service protected enrollment path; it is never passed to Identity & Profile Service.
3. The coordinator creates a unique operation ID and invokes the versioned Identity & Profile enrollment API. Identity & Profile generates the profile ID and records ENROLLMENT_PENDING.
4. Authentication Service enrolls the credential under ADR-0035 and returns an operation-bound result, not a raw credential or verifier.
5. Key Broker creates the independent owner DE/CE key hierarchy under ADR-0032 and makes CE availability dependent on successful first unlock. It returns only an operation-bound completion/protection result, not raw keys.
6. Required owner-data storage and profile preferences are initialized; Session Manager establishes the initial owner session only after authentication state is ready.
7. The coordinator reconciles every participant result and commits the owner profile ACTIVE. Only then does the device transition to OWNED_ACTIVE.
8. On any partial failure, the coordinator performs idempotent compensation/recovery. Identity & Profile does not independently manufacture credentials or delete Key Broker keys.

No network connection, cloud account, device identity certificate, SIM identity or vendor service is required for local owner enrollment.

### 5. Reset, transfer and removal workflow

The coordinator first verifies the owner-authorized reset/transfer action or an explicitly defined trusted non-decrypting recovery path. Identity & Profile then enters REMOVAL_PENDING and rejects new profile mutations/access that are not part of the authorized reset workflow.

The coordinator orders the authoritative participants to:
- stop new owner-data access and settle/deny outstanding operations using the existing session lock/drain barrier;
- revoke owner application grants, sessions, paired-device trust and owner-scoped permissions;
- revoke/destroy owner DE/CE and application keys through Key Broker;
- delete or cryptographically invalidate domain-owned owner data through each owning service;
- settle export/backup or retention decisions according to Issue #39;
- remove profile metadata and commit ABSENT only after required confirmations are durable.

A failure after the irreversible phase begins leaves the lifecycle REMOVAL_PENDING and blocks new owner enrollment. It MUST NOT restore the previous profile, keys or grants. The coordinator reconciles completion after restart using its operation journal.

The exact data categories, backup destination, recovery material, cryptographic-erasure proof and UI confirmation flow remain under Issue #39. This ADR establishes ownership and ordering, not a claim that physical flash cells were overwritten or sanitized.

### 6. Versioned Identity & Profile D-Bus contract

The internal system-bus API is interfaces/dbus/org.talken.Identity1.OwnerLifecycle.xml, with authorization and transaction semantics in interfaces/dbus/owner-lifecycle-contract.md. It is used by the trusted Device Setup & Lifecycle Coordinator and read-only trusted system observers. Installable apps do not call it.

Mutating methods require the unique D-Bus sender to be bound to the authorized coordinator identity, D-Bus system-bus policy, SELinux and receiver-side authorization. A caller-supplied operation ID is an idempotency key, not an authorization token. The Identity & Profile Service generates the profile ID itself.

No caller supplies a profile ID, owner ID, credential, key, session ID or authenticated Boolean. The service consults authoritative Authentication Service and Session Manager state where the requested transition requires owner authorization. The API exposes only owner lifecycle state and opaque state metadata; it does not expose credentials, keys, profile-store paths, generic owner data or a general-purpose reset primitive.

The existing org.talken.Identity1.ProfilePreferences contract remains separate and is available only after its AFU/interactive-unlocked authorization gates pass.

### 7. Failure and restart behavior

- Identity & Profile starts NOT_READY until its authoritative store is validated and transaction state is reconciled.
- Every mutating request carries an operation ID and expected lifecycle revision. Duplicate identical requests return the authoritative prior result; conflicting reuse returns OperationConflict.
- A lost reply after a possible commit is reconciled through operation ID and authoritative state; the client must not blindly repeat a destructive operation.
- Identity/Profile or coordinator restart never changes owner/key authority. Participants are queried and recovered before the coordinator reports completion.
- If Authentication, Key Broker, protected storage or another mandatory participant is unavailable, creation cannot become ACTIVE and removal remains pending. Missing participant state never implies success.
- No app, Settings UI, factory shell or ordinary root process is granted authority to create/activate/remove the owner profile outside the coordinator contract.

## Consequences

### Positive
- One authoritative writer for owner profile metadata and preferences.
- Clear separation of identity metadata, credential verification, keys, session/lock state, app grants and domain data.
- Setup and reset can recover after process or system restart without pretending cross-service operations are globally atomic.
- Profile IDs cannot become derived hardware/subscriber tracking IDs.
- The UI remains a client, not a security authority.

### Negative and residual risks
- The lifecycle coordinator requires a durable, idempotent operation journal and integration with multiple services.
- Partial reset recovery can leave a device in REMOVAL_PENDING until all participants recover; this intentionally favors data confidentiality over availability.
- Production readiness depends on actual Key Broker/Auth/SELinux/system-bus enforcement and service failure testing.

## Validation

- Static contract tests check the versioned XML signatures and written authorization/state invariants.
- Runtime tests prove spoofed callers and apps cannot create, activate or remove owner profiles.
- Fault injection interrupts enrollment/removal at every participant boundary and verifies idempotent recovery.
- BFU/AFU, screen-lock barrier, service restart, storage failure, duplicate operation ID and reset/transfer tests use the exact target profile and retain evidence.
- No runtime authorization, hardware key, durable-storage or physical erase claim is made by this ADR alone.

## References

- SPEC/08 — Data and Identity Architecture
- SPEC/10 — System Services Architecture
- SPEC/24 — Device Setup, Provisioning and Lifecycle
- ADR-0005 — Local-First Single-Owner Identity
- ADR-0032 — Owner-Data Encryption and BFU/AFU Key Release
- ADR-0035 — Local Owner Credential and Authentication Throttling
- D-Bus API Design Guidelines