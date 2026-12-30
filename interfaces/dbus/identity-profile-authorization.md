# Identity & Profile Service — caller authorization and lock-transition protocol

- **Status:** Draft implementation contract for review under Issues #35, #41, #49 and #54.
- **Scope:** Interactive access to owner-profile preferences through org.talken.Identity1.ProfilePreferences.
- **Not a new ADR:** This document refines the accepted single-owner, BFU/AFU and brokered-service architecture. It does not change any ADR status or authorize P0 execution.

## 1. Security objective

Only the trusted TALKEN system shell operating in the current interactive owner session may use the profile-preference interface, and only while that session is authenticated and interactively unlocked.

A system-bus connection, process UID, caller-supplied owner/session identifier, remembered client state or successful authentication event by itself is insufficient authorization.

The protocol keeps four authorities distinct:

| Authority | Owns / decides | Must not do |
|---|---|---|
| D-Bus policy and SELinux | Whether the process/security domain may address the privileged service/interface | Treat bus connectivity as full owner authorization |
| Session Manager | Whether this live connection belongs to the active interactive system-shell session | Accept caller-supplied session identity as proof |
| Authentication Service | BFU/AFU and interactive lock/unlock outcome for the current owner session | Export credentials or CE keys to Identity/Profile or the UI |
| Key Broker / protected-storage boundary | Controlled key activation and whether protected owner storage is available | Grant arbitrary data access merely because a key is active |
| Identity & Profile Service | Ownership, schema, validation, authorization enforcement for its own profile records, and the preference transaction | Verify credentials, release keys, or trust client-supplied identity claims |
| Settings UI | Present settings and submit narrowly scoped requests | Own profile records or impersonate a domain-service policy authority |

An application must not call this system-bus API directly. App capability access, when approved, remains through the Permission & Portal Broker and a separate narrow portal contract.

## 2. State dimensions are independent

The service must not collapse first-unlock state, screen-lock state and protected-storage availability into one Boolean.

| Dimension | States relevant to this API | Meaning |
|---|---|---|
| First-unlock state | BFU, AFU | BFU after boot/reboot until local owner authentication succeeds; AFU after it succeeds |
| Interactive session | UNLOCKED, LOCKING, LOCKED, ENDING, UNAVAILABLE | Whether the trusted owner UI may interact now |
| Protected owner storage | READY, UNAVAILABLE, ERROR | Whether the owner-profile store can be accessed through the approved protected-storage boundary |

The interactive preference methods are allowed only when all required conditions hold:
- first-unlock state is AFU;
- interactive session state is UNLOCKED;
- the caller is bound to the active trusted system-shell session;
- D-Bus policy and SELinux authorize that caller;
- the Identity & Profile Service is ready and the protected owner store is available.

Consequences:
- BFU denies every profile-preference method even if a service happens to be running.
- AFU + LOCKED still denies interactive Settings access, even if CE keys remain active for separately approved background functions.
- LOCKING, ENDING or UNAVAILABLE denies new operations.
- Missing, stale, contradictory or unavailable authority state fails closed.
- The API has no pre-unlock read exception in version 1.

## 3. Caller binding and decision sequence

The service must derive the caller from the actual D-Bus invocation and trusted platform state. It must not accept a caller-selected owner_id, profile_id, session_id or authenticated=true argument.

Required sequence:

1. **Invocation identity:** Identity & Profile Service obtains the unique D-Bus sender name and bus-supplied connection credentials for the current message. It uses the message context, not a string supplied in the method arguments.
2. **Static policy:** The bus policy permits only the explicitly declared system-shell service identity/interface/method set. SELinux independently constrains which domain may connect and invoke the service. Exact Unix account and SELinux type names remain implementation outputs of the pinned platform work.
3. **Live session binding:** Identity & Profile Service asks the trusted Session Manager to resolve that live connection to the active interactive system-shell session. The Session Manager verifies connection identity, process/session membership and current session lifecycle. An app, unrelated service, stale connection or second process with no valid shell-session binding is denied.
4. **Authentication state:** The service obtains authoritative first-unlock and interactive-lock state from Authentication Service for that resolved session/owner context. Identity & Profile Service does not infer authentication from UI state, a previous method call, a D-Bus property cache or a caller flag.
5. **Protected storage:** The service confirms that its own authorized profile store is available through the protected-storage/key lifecycle. It does not request, export or cache raw Key Broker material.
6. **Operation gate:** The service admits the requested method only while all required predicates remain true. It validates the allow-listed key/value, performs the revision check and transaction, and returns success only after the documented commit boundary.

The internal request/response methods between Session Manager, Authentication Service and Identity & Profile Service, and whether a shared in-process coordinator or narrowly scoped internal D-Bus calls implement them, remain OPEN for design review under #35/#41/#49. Their semantics above are not optional. Do not invent a public app-facing authorization API or a raw bearer token to fill this gap.

The method-level mapping is maintained in [profile-preference-authorization-matrix.json](profile-preference-authorization-matrix.json). It maps all three XML methods to the same interactive-owner authorization gate, records each operation's post-authorization validation and revision/commit behavior, and gives a stable error crosswalk. The JSON file is **PROPOSED** and is checked against the canonical XML and this companion contract by static tests. It deliberately contains no concrete UID, D-Bus policy stanza, SELinux type or production identity name.

The cross-service state-exchange semantics are defined separately in [identity-session-auth-exchange.md](identity-session-auth-exchange.md), with a machine-readable companion at [identity-session-auth-exchange.json](identity-session-auth-exchange.json). Session Manager binds the live D-Bus connection to the shell session; Authentication Service reports authoritative BFU/AFU and interactive authorization state; Identity & Profile Service combines those results with D-Bus/SELinux checks, its own readiness and protected-store readiness. The internal session reference is correlation-only, not a bearer grant. Wire names/signatures and the lock-barrier coordinator remain OPEN.

## 4. Lock transition and the in-flight operation race

A pre-call authorization check alone is not sufficient. Without a serialization rule, a SetPreference operation could pass its check, then race with a screen-lock event and commit after the UI reports that the device is locked.

The required behavior is a **lock barrier**:

1. A lock request begins a transition to LOCKING.
2. The authorization gate stops admitting new interactive profile-preference operations.
3. Operations already admitted are resolved to a known outcome: either their transaction and method reply complete before lock completion, or they are cancelled/rejected without commit.
4. The lock transition waits until no admitted operation can still commit or disclose an interactive Settings result.
5. Only then may the interactive session be reported as LOCKED and the lock UI be considered complete.

The transaction commit point and lock completion must be serialized by one well-defined coordination mechanism. The implementation may use a shared service coordinator, a lock/access gate, or another reviewed mechanism; its correctness is determined by the observable ordering, not by the chosen process topology.

Two outcomes are valid:

- The operation wins the ordering: it completes and its result is settled before LOCKED is acknowledged.
- The lock barrier wins: the operation returns OwnerLocked (or a documented cancellation result), and no preference mutation commits.

**Forbidden outcome:** the lock transition is acknowledged as complete, then an earlier interactive request commits or returns owner-private preference data.

The Authentication Service remains authoritative for authentication state; the Session Manager remains authoritative for interactive session lifecycle. The lock barrier must coordinate with both without transferring profile-data ownership.

## 5. Failure and error behavior

| Condition | Required behavior |
|---|---|
| D-Bus/SELinux denial | Reject before exposing profile state |
| Unknown sender / app / unrelated service | NotAuthorized |
| Session Manager unavailable or binding stale | Fail closed; ServiceNotReady or NotAuthorized without profile disclosure |
| Authentication Service unavailable or state contradictory | Fail closed; ServiceNotReady |
| BFU or interactive lock in progress/complete | OwnerLocked for a caller otherwise authorized to learn this state; otherwise generic NotAuthorized |
| No valid active owner profile | OwnerUnavailable only after caller authorization |
| Protected store unavailable/full/read-only/corrupt | StorageUnavailable or CommitFailed; never format/recreate implicitly |
| Service restart or D-Bus disconnect | Discard connection/session bindings and cached authorization; re-resolve before the next request |
| Authorization changes during an operation | Apply the lock-barrier ordering; no post-lock commit |
| Revision mismatch | RevisionConflict; no mutation |

Authorization must precede preference-key/value validation and any profile-dependent disclosure. This avoids turning UnknownPreference or value-validation errors into a profile/schema oracle for unauthorized callers.

Error replies, service logs and diagnostics must not disclose preference values, owner identifiers, credentials, Key Broker material, CE paths, or unrelated profile data. Use bounded event codes and non-sensitive failure categories.

## 6. State changes, invalidation and restart

- Authentication Service publishes or makes queryable authoritative changes to BFU/AFU and interactive lock state.
- Session Manager publishes or makes queryable connection/session binding and lifecycle changes.
- Identity & Profile Service invalidates any cached authorization context on lock start, session end, D-Bus disconnect, sender disappearance, relevant authority-service restart or loss of protected-store readiness.
- Identity & Profile Service must not rely on an indefinitely cached AFU/UNLOCKED result. Every operation must be covered by a current authorization decision and the lock barrier.
- After Identity & Profile Service restarts, it reacquires authority state and storage readiness before serving methods. A client must re-read authoritative preference state; cached UI values are not proof of current permission or state.
- After Authentication Service or Session Manager restart, in-flight operations fail or settle under the defined barrier; no stale authorization survives reconnect.

The exact event/property names and subscription/reconciliation protocol remain part of the versioned service-contract work in #49 and the readiness/restart work in #54.

## 7. Required verification scenarios

The following cases are required before runtime security claims are made. They are test plans, not reported executions.

| Test ID | Scenario | Required result | Evidence level |
|---|---|---|---|
| TC-AUTH-001 | Approved system shell, live owner session, AFU + UNLOCKED, protected store ready | Allow the narrowly scoped preference method | D-Bus integration |
| TC-AUTH-002 | Ordinary installable application calls the system-bus interface | Deny; no profile data or schema oracle | D-Bus + portal integration |
| TC-AUTH-003 | Unrelated system service or a process outside the active shell session calls the interface | Deny even if it has a valid bus connection | D-Bus/SELinux/session integration |
| TC-AUTH-004 | Caller supplies or replays owner/profile/session identity or an authentication Boolean | No caller-supplied identity is accepted; derive binding from trusted connection/session state | Contract + adversarial integration |
| TC-AUTH-005 | Device is in BFU after boot/reboot | Deny; no CE profile preference is read or written | Auth/storage integration |
| TC-AUTH-006 | Device is AFU but screen/session is locked | Deny interactive Settings access; do not infer unlock from AFU alone | Session/auth integration |
| TC-AUTH-007 | SetPreference races with screen lock | Prove the two permitted lock-barrier orderings; no commit after lock completion | Concurrency/fault integration |
| TC-AUTH-008 | Session Manager or Authentication Service is unavailable, restarting or returns contradictory state | Fail closed; no stale cached authorization | Service-failure integration |
| TC-AUTH-009 | Sender disconnects, unique bus name disappears or Identity service restarts | Invalidate binding; reconnect requires fresh authorization and read | D-Bus lifecycle integration |
| TC-AUTH-010 | Storage is full, read-only or corrupt while a preference update is requested | Fail without silent reset/format and preserve last committed state | Storage/service integration |
| TC-AUTH-011 | Unauthorized caller probes unknown keys and malformed value variants | Authorization denial occurs before schema/value disclosure | Adversarial API integration |
| TC-AUTH-012 | Errors, logs and diagnostics are inspected after allow/deny/lock/restart cases | No owner identifier, preference value, credential, key or protected content leaks | Privacy/security inspection |

## 8. P0 fixture boundary

A test-only P0 session provider may exercise the API shape in an isolated development configuration. It must:
- be injected outside the production interface, for example through a test fixture or test build;
- never expose a production method that lets a caller impersonate an owner or set an authenticated flag;
- be absent from production artifacts and production service policy;
- use synthetic identities and non-sensitive test data;
- label all results as fixture/emulator evidence.

A passing fixture test does not validate real system-bus credentials, Session Manager identity binding, Authentication Service state, Key Broker/CE integration, production SELinux policy, secure boot or hardware-backed authentication. Those require separate target implementation and tests.

## 9. Decisions deliberately left open

The following are implementation design choices, not permission to weaken the semantics:
- exact private D-Bus methods or in-process calls between Session Manager, Authentication Service and Identity & Profile Service;
- exact Unix account names, SELinux types and D-Bus configuration rules;
- lock-barrier coordinator placement and cancellation/drain mechanics;
- protected-storage readiness interface and how its result is tied to current Key Broker/CE state;
- client-library generation and the selected Qt/C++ binding workflow.

Resolve them through #35, #41, #49, #54 and the approved build/platform work. The P0 synthetic provider must not become the production implementation by accident.

## References

- [ADR-0005 — Local-first identity](../../SPEC/decisions/ADR-0005-data-identity.md)
- [ADR-0007 — Domain-oriented services](../../SPEC/decisions/ADR-0007-system-services.md)
- [SPEC/08 — Data and Identity](../../SPEC/08-data-and-identity-architecture.md)
- [SPEC/10 — System Services](../../SPEC/10-system-services-architecture.md)
- [SPEC/30 — Storage and Persistence](../../SPEC/30-storage-persistence-and-data-integrity-architecture.md)
- [Profile-preference D-Bus contract](README.md)
- [Machine-readable profile-preference authorization matrix](profile-preference-authorization-matrix.json)
- Issues: #35, #41, #49, #54, #143, #166, #168
