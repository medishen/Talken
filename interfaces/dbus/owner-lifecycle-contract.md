# TALKEN Identity & Profile Owner Lifecycle — D-Bus contract

- **Status:** ACCEPTED architecture contract under ADR-0036.
- **Bus:** the existing privileged TALKEN system bus.
- **Object path:** `/org/talken/Identity1/OwnerLifecycle`.
- **Interface:** `org.talken.Identity1.OwnerLifecycle`.
- **Major version:** 1.
- **Canonical XML:** [org.talken.Identity1.OwnerLifecycle.xml](org.talken.Identity1.OwnerLifecycle.xml).
- **Owner lifecycle decision:** [ADR-0036](../../SPEC/decisions/ADR-0036-owner-profile-lifecycle-and-identity-service-contract.md).

## 1. Scope and callers

The interface controls only the owner-profile lifecycle record. It does not verify credentials, create/release raw encryption keys, set application permissions, own domain data, or provide a generic settings API.

Mutating methods are for the trusted Device Setup & Lifecycle Coordinator only, using the system bus. Read-only GetOwnerState is available to that coordinator and explicitly trusted system UI/diagnostics roles. Installable apps MUST NOT call this interface.

Authorization is enforced at three layers:
1. D-Bus system-bus policy restricts the interface and method callers.
2. SELinux confines the coordinator and Identity & Profile Service.
3. Identity & Profile Service derives the actual unique D-Bus sender and peer credentials and verifies the live coordinator identity and permitted method.

A successful bus connection, caller-supplied service name, owner/profile ID, session ID, UID/PID string or Boolean such as authenticated=true is not authorization. For owner-initiated reset/transfer, the trusted coordinator must obtain current authorization through Authentication Service and Session Manager. For the approved non-decrypting recovery path, the coordinator must validate the relevant authenticated recovery state. Identity & Profile Service never verifies the PIN/passphrase or releases a key itself.

## 2. Lifecycle values

The only lifecycle states are:
- `ABSENT`: no current owner profile.
- `ENROLLMENT_PENDING`: a new opaque profile ID and pending record exist; owner-private operations remain unavailable.
- `ACTIVE`: owner enrollment has committed.
- `REMOVAL_PENDING`: no new owner work is admitted; key/grant/data invalidation and removal reconciliation are in progress.

Legal transitions:
- `ABSENT → ENROLLMENT_PENDING`
- `ENROLLMENT_PENDING → ACTIVE`
- `ENROLLMENT_PENDING → ABSENT` only after the coordinator has reconciled and cleaned every partial participant effect.
- `ACTIVE → REMOVAL_PENDING`
- `REMOVAL_PENDING → ABSENT` only after every required participant confirms the specified invalidation/erasure outcome and the coordinator commits completion.

There is **no** transition from REMOVAL_PENDING back to ACTIVE. If reset/transfer fails after the irreversible phase starts, the profile remains REMOVAL_PENDING and the coordinator resumes from its durable journal. This intentionally favors confidentiality over availability.

Profile lifecycle is not a substitute for BFU/AFU, interactive lock, device lifecycle or power state. An ACTIVE profile may be BFU after reboot, and interactive APIs remain unavailable while locked.

## 3. Opaque profile identity

Identity & Profile Service generates the owner profile identifier from a cryptographically secure random source with at least 128 bits of unpredictable entropy. The ID is internal and MUST NOT be derived from name, email, phone number, SIM/subscriber information, physical serial, IMEI/IMSI/ICCID/EID, MAC/BSSID, device identity certificate or other hardware identity.

The ID is not returned by this interface. Trusted system services resolve owner context through their authorized internal contracts. The profile record stores minimal owner metadata, lifecycle state, schema/revision and profile-scoped preferences. It does not store credentials, CE/DE master keys, raw key handles, SIM secrets or application-private data.

## 4. Methods and idempotency

| Method | Allowed caller | Semantics |
|---|---|---|
| `GetOwnerState` | Lifecycle Coordinator; trusted system observers | Returns authoritative profile lifecycle state, monotonic revision and current operation ID (empty when none). Does not disclose profile ID or private metadata. |
| `BeginOwnerEnrollment` | Lifecycle Coordinator | Starts a new enrollment from ABSENT. Identity & Profile Service generates a profile ID internally and records ENROLLMENT_PENDING. |
| `CommitOwnerEnrollment` | Lifecycle Coordinator | Commits ACTIVE only when Auth, Key Broker, protected storage and initial session prerequisites have been reconciled as successful. Caller cannot assert those facts with parameters; the service checks trusted participant state. |
| `AbortOwnerEnrollment` | Lifecycle Coordinator | Returns to ABSENT only after participant compensation/reconciliation is confirmed. It cannot delete an active or partially committed key hierarchy by itself. |
| `BeginOwnerRemoval` | Lifecycle Coordinator | Starts REMOVAL_PENDING after trusted owner/recovery authorization. New owner operations are denied. Removal mode is one of OWNER_RESET, FACTORY_RESET, TRANSFER or RETIREMENT. |
| `CommitOwnerRemoval` | Lifecycle Coordinator | Commits ABSENT only after Key Broker, Permission & Portal Broker and every required domain data owner report completion. Missing, stale or contradictory participant state prevents commit. |
| `OwnerStateChanged` | Trusted system observers | Announces only lifecycle state, revision and a bounded reason code. No owner ID, profile content or credential/key data. |

Every mutation carries a high-entropy operation ID generated by the coordinator and an expected revision where applicable. The operation ID is an idempotency key, not an authorization token. Repeating the same operation ID with identical intent returns the authoritative prior result. Reusing the ID with conflicting parameters returns OperationConflict. A stale expected revision returns RevisionConflict without modifying state.

A lost reply after a possible commit MUST be reconciled with GetOwnerState and the durable coordinator operation journal. Clients MUST NOT blindly replay destructive operations or infer rollback from timeout.

## 5. Cross-service transaction sequence

### Enrollment

1. Coordinator verifies device lifecycle PROVISIONED_UNOWNED and production boot/integrity state.
2. Coordinator creates an operation ID and calls BeginOwnerEnrollment.
3. Identity & Profile Service generates the opaque owner ID internally and writes ENROLLMENT_PENDING.
4. Authentication Service enrolls the credential under ADR-0035; raw credential/verifier never passes through Identity & Profile.
5. Key Broker creates DE/CE key state under ADR-0032 and reports operation-bound completion; raw keys do not leave the Broker/provider.
6. Owner storage and required initial domain state are initialized. Session Manager establishes the initial owner session only after Auth/Key state is ready.
7. Coordinator reconciles the participant outcomes and calls CommitOwnerEnrollment.
8. Identity & Profile Service commits ACTIVE. Only after this does the device lifecycle coordinator commit the device to OWNED_ACTIVE.

A failure before commit is compensated. Abort is allowed only after all partial Auth/Key/storage effects have been safely cleaned or reconciled. Failure does not create an ACTIVE owner.

### Reset, transfer or retirement

1. Coordinator verifies current owner authorization or the accepted non-decrypting trusted recovery route.
2. Coordinator calls BeginOwnerRemoval. Identity & Profile Service moves ACTIVE to REMOVAL_PENDING and denies new owner operations.
3. Session Manager closes interactive admission and settles/cancels work through the existing Begin/Drain/Complete lock barrier.
4. Permission & Portal Broker revokes application grants and scoped handles.
5. Key Broker invalidates/destroys owner DE/CE and owner-scoped application keys.
6. Each authoritative domain service removes or cryptographically invalidates its owner data according to the operation mode and Issue #39 contract.
7. Coordinator reconciles all mandatory participant results and durable storage evidence.
8. Coordinator calls CommitOwnerRemoval. Identity & Profile Service commits ABSENT; the Device Setup & Lifecycle Coordinator can then commit PROVISIONED_UNOWNED or the appropriate terminal device state.

Any failure after step 2 leaves REMOVAL_PENDING and is resumed after restart. There is no rollback to ACTIVE. This interface alone does not prove physical flash sanitization or successful crypto erasure.

## 6. Error namespace

- `org.talken.Identity1.Error.NotAuthorized`: sender or owner/recovery authorization is not valid.
- `org.talken.Identity1.Error.DeviceNotProvisioned`: device lifecycle is not PROVISIONED_UNOWNED for enrollment.
- `org.talken.Identity1.Error.OwnerExists`: an owner profile already exists or enrollment is pending.
- `org.talken.Identity1.Error.NoOwner`: no active owner exists for the requested operation.
- `org.talken.Identity1.Error.InvalidState`: transition is not legal from the current state.
- `org.talken.Identity1.Error.OperationConflict`: an operation ID was reused with conflicting intent.
- `org.talken.Identity1.Error.OperationNotFound`: operation ID is unknown.
- `org.talken.Identity1.Error.RevisionConflict`: expected revision is stale.
- `org.talken.Identity1.Error.OwnerLocked`: current operation requires an authenticated unlocked owner session.
- `org.talken.Identity1.Error.ServiceNotReady`: a mandatory participant or authoritative store is unavailable/unknown.
- `org.talken.Identity1.Error.StorageUnavailable`: owner lifecycle state cannot be durably committed.
- `org.talken.Identity1.Error.CommitUncertain`: the reply cannot establish whether the durable operation crossed its commit point; reconcile by operation ID/state read.

Error details and logs MUST NOT expose owner identifiers, credentials, key state, personal metadata or private store paths.

## 7. Related interfaces and verification boundary

- Profile-scoped preference methods remain in [org.talken.Identity1.ProfilePreferences](org.talken.Identity1.ProfilePreferences.xml).
- Auth credential lifecycle and BFU/AFU remain under Authentication Service and ADR-0035.
- Key creation/release/revocation remain under Key Broker and ADR-0032.
- The common service health interface is observational and never authorizes an operation.
- The coordinator's durable cross-service journal uses the cross-service recovery contract and does not claim global atomicity or exactly-once delivery.

Static XML tests prove only interface shape and written state rules. Runtime D-Bus/SELinux authorization, key provider, durable journal, reset fault injection and physical erasure are not implemented or demonstrated here. Related work: #39, #41, #49, #116, #143, #146 and the gated P0 execution issue #166.
