# Private Session / Authentication wire contract

- **Status:** PROPOSED for architecture/security review.
- **Scope:** Private D-Bus system-service methods used to bind an original shell invocation to a live session, evaluate interactive owner authorization, and serialize lock completion against in-flight profile operations.
- **Not an app API:** No method in this contract is available to installable applications, the Settings UI, or portal clients.
- **Not a new ADR:** The names and signatures are a concrete proposal for review; they do not pass G0, approve ADR-0031, or authorize P0 implementation.
- **Machine-readable source:** [internal-session-auth-wire-contract.json](internal-session-auth-wire-contract.json).
- **Current semantic source:** [identity-session-auth-exchange.md](identity-session-auth-exchange.md).

## 1. Proposed private interfaces

| Logical interface | Proposed bus name | Object path | Methods |
|---|---|---|---|
| Session binding | `org.talken.Session1.InternalBinding` | `/org/talken/Session1/InternalBinding` | `ResolveInvocation`, `ValidateBinding` |
| Authentication state | `org.talken.Authentication1.InternalOwnerSession` | `/org/talken/Authentication1/InternalOwnerSession` | `EvaluateInteractiveState`, `BeginInteractiveLock`, `CompleteInteractiveLock` |
| Identity session control | `org.talken.Identity1.InternalSessionControl` | `/org/talken/Identity1/InternalSessionControl` | `DrainInteractiveProfileOperations` |

Canonical proposed XML:
- [Session Manager binding XML](org.talken.Session1.InternalBinding.xml)
- [Authentication Service XML](org.talken.Authentication1.InternalOwnerSession.xml)
- [Identity & Profile Service XML](org.talken.Identity1.InternalSessionControl.xml)

All three interfaces use the system bus, version 1 names from their first release, and private D-Bus policy + SELinux restrictions. Final well-known names, service accounts and SELinux types remain PROPOSED/OPEN until the service inventory and G0 review are complete.

## 2. Trust and caller allowlist

| Method | Only permitted internal caller | Why |
|---|---|---|
| Session `ResolveInvocation` | Identity & Profile Service | Supplies the exact original invocation sender, taken from the D-Bus message header. |
| Session `ValidateBinding` | Authentication Service | Revalidates reference, sender, bus and binding generation before Auth evaluates session state. |
| Auth `EvaluateInteractiveState` | Identity & Profile Service | Returns the current BFU/AFU and interactive authorization snapshot for the validated binding. |
| Auth `BeginInteractiveLock` | Session Manager | Starts the authoritative transition to LOCKING and closes new interactive authorization. |
| Identity `DrainInteractiveProfileOperations` | Session Manager | Closes Identity's local admission gate and waits for existing operations to settle. |
| Auth `CompleteInteractiveLock` | Session Manager | Moves LOCKING to LOCKED only after matching Identity drain success. |

The receiving service must authenticate the **actual D-Bus sender of the internal call**, not merely the well-known destination name or a string argument. D-Bus policy and SELinux must both restrict these calls. Any other sender is rejected before profile/session details are returned.

The original shell sender name in `ResolveInvocation` is copied by Identity & Profile Service from the immutable sender header of the original incoming method. It is not accepted from the UI or from an API argument supplied by the shell. Session Manager independently queries the same originating bus daemon for its credentials and checks that the supplied bus ID is its own current bus instance.

## 3. Wire type conventions

The XML is deliberately conservative:

- D-Bus `s` is used for exact enumerated tokens, UUIDs, opaque references, unique bus names and service-instance IDs.
- D-Bus `t` (UINT64) is used for non-zero generations and absolute monotonic deadlines.
- D-Bus `u` (UINT32) is used for the outstanding-operation count.
- Enum-like strings must match the exact uppercase token set in the machine-readable contract. Empty or unknown tokens are invalid and fail closed.
- The opaque `session_reference` is a correlation handle only. It is bound to the bus ID, Session Manager instance, original sender and binding generation. It is not a bearer grant, owner/profile ID, secret, or application-visible token.
- A service-instance ID is a fresh random UUID per service process incarnation. Every generation is scoped to its corresponding instance ID.
- Generation zero is invalid; wraparound is forbidden. When a generation cannot advance safely, reject with `GenerationExhausted`.

The method signatures in the XML are canonical for this proposed wire shape. Error names are documented here and in the JSON file because standard D-Bus introspection XML does not declare method-error lists.

## 4. Method semantics

### 4.1 `ResolveInvocation` — Identity & Profile → Session Manager

Inputs:
- `sender_unique_name`: exact unique sender copied from the original profile API call's message header.
- `bus_instance_id`: bus ID obtained for that same system bus.
- `deadline_monotonic_usec`: absolute CLOCK_MONOTONIC deadline.

Outputs:
- `binding_result`: BOUND, NOT_BOUND, UNAVAILABLE or CONTRADICTORY.
- `principal_class`: TRUSTED_SYSTEM_SHELL, OTHER or UNKNOWN.
- `session_lifecycle`: ACTIVE, LOCKING, ENDING, ENDED or UNAVAILABLE.
- `session_reference`, `binding_generation`, `session_manager_instance_id`, `observed_bus_instance_id`.

Session Manager queries `org.freedesktop.DBus.GetId` and `GetConnectionCredentials` on the originating bus. The enforcing Linux profile requires `UnixUserID` and `LinuxSecurityLabel`, and requires race-resistant process-lifetime evidence. Prefer `ProcessFD`; do not accept ProcessID alone as sufficient proof. The shell connection must not be inherited, transferred, proxied or shared with untrusted processes.

A non-shell sender returns NOT_BOUND/OTHER and never receives a session reference. Exact bus/kernel support and required security-label policy remain platform-profile decisions.

### 4.2 `ValidateBinding` — Authentication Service → Session Manager

Inputs bind the opaque reference to the original sender, bus instance, Session Manager instance and expected binding generation.

Outputs:
- `validation_result`: VALID, INVALID, STALE, UNAVAILABLE or CONTRADICTORY.
- Current principal class, session lifecycle, bus instance ID, Session Manager instance ID and binding generation.

VALID requires exact equality of every supplied generation/instance/reference component and proof that the original sender connection remains live and still maps to the same trusted shell session. A mismatch never falls back to a cached value.

### 4.3 `EvaluateInteractiveState` — Identity & Profile → Authentication Service

Inputs include the original shell sender, bus ID, session reference, Session Manager instance and binding generation.

Before returning a candidate result, Authentication Service calls Session Manager's `ValidateBinding` using its own authenticated service identity.

Outputs:
- `evaluation_result`: ALLOW_CANDIDATE, DENY, UNAVAILABLE or CONTRADICTORY.
- `binding_validation_result`.
- `first_unlock_state`: BFU, AFU or UNKNOWN.
- `interactive_authorization_state`: UNLOCKED, LOCKING, LOCKED or UNKNOWN.
- Observed binding generation, authentication-state generation and Authentication Service instance ID.

ALLOW_CANDIDATE requires VALID binding, exact binding-generation match, AFU and UNLOCKED. A successful response is a snapshot, not a bearer capability. Identity & Profile Service still checks its own readiness and protected-store readiness, plus its local operation gate.

### 4.4 Lock transition: Begin → Drain → Complete

The proposed coordinator is Session Manager because it owns interactive-session lifecycle. This is a design proposal; the final coordinator remains OPEN pending concurrency review.

1. Session Manager begins the lifecycle transition to LOCKING.
2. Session Manager calls `BeginInteractiveLock`. Authentication Service atomically changes the interactive authorization state to LOCKING before replying; new authorization evaluations fail closed.
3. Session Manager calls `DrainInteractiveProfileOperations`. Identity & Profile Service atomically closes its local admission gate. Every profile method must register as in-flight under the same gate before asynchronous authorization/storage/transaction work begins.
4. Identity returns DRAINED only when no admitted operation can still commit or disclose an interactive result. If the deadline expires while work remains, it returns PENDING and leaves the gate closed.
5. Session Manager may retry Drain with the same transition ID and a later deadline. It must not call Complete while the result is PENDING or UNAVAILABLE.
6. Before completing, Session Manager records the actual unique D-Bus sender from the DRAINED reply and calls `org.freedesktop.DBus.GetNameOwner("org.talken.Identity1")`. The current owner must still equal the replying sender. If Identity & Profile Service has restarted, discard the acknowledgement and drain the current service instance again; the new instance starts with its gate closed.
7. Session Manager calls `CompleteInteractiveLock` only with the `authentication_service_instance_id` returned by `BeginInteractiveLock`. Authentication Service compares it with its own current process-incarnation ID and rejects stale completion after restart.
8. Authentication Service changes LOCKING to LOCKED. Only then may Session Manager acknowledge lock completion as complete.

A DRAINED reply is scoped to the Identity & Profile Service instance that produced it. That service must not detach transaction/disclosure workers outside its managed lifetime; a restart is a safe drain boundary only after the previous instance and every worker capable of commit/disclosure have terminated. If an authority instance changes during LOCKING, remain LOCKING, invalidate old acknowledgements, establish current service instances and repeat Begin/Drain. Never infer DRAINED or LOCKED from timeout or service disappearance alone.

The lock overlay may be presented during LOCKING, but LOCKING is not reported as LOCKED. If drain cannot be proven, fail closed and keep the transition pending; never silently treat timeout as DRAINED.

Same transition ID calls are idempotent. A different concurrent transition ID returns TransitionConflict. A retry of a completed transition returns ALREADY_LOCKED.

### 4.5 Unlock transition

Credential verification is outside this wire API and remains exclusively owned by Authentication Service:

1. Credential material travels only through the separately approved protected Authentication Service path.
2. Authentication Service verifies the credential.
3. Key Broker/protected storage completes its own key lifecycle operations.
4. Authentication Service changes BFU to AFU and interactive state to UNLOCKED only after successful verification and required key lifecycle completion.
5. Session Manager exposes the unlocked interactive shell only after observing the authoritative current UNLOCKED state.
6. Identity & Profile Service reopens admission only for a new operation that obtains fresh current binding and AFU + UNLOCKED state.

No caller-supplied `authenticated=true`, UI event or remembered snapshot can reopen the gate.

## 5. Deadlines, retries and restart behavior

All methods include `deadline_monotonic_usec`, an absolute CLOCK_MONOTONIC time in microseconds since the current boot.

- Zero or expired deadline: `DeadlineExceeded`.
- Receivers enforce a local maximum RPC budget. The maximum numeric duration remains OPEN until SPEC/29 measurements exist.
- The client's D-Bus call timeout must be no later than its supplied deadline.
- Read-only resolution/evaluation calls may be retried only as a **new decision** with fresh snapshots; a prior ALLOW_CANDIDATE must not be reused.
- Begin/Complete/Drain use the same transition ID for idempotent retries.
- If Drain returns PENDING, the Identity gate remains closed; retry with the same transition ID and a later deadline.
- If any service or the bus restarts, prior instance IDs/references/generations become stale. Re-resolve and re-evaluate; fail closed while authorities are unavailable.
- The exact recovery of a lock transition during Authentication Service, Session Manager or bus restart remains an explicit open implementation item. No restart is allowed to create an implicit unlocked state.

## 6. Error namespace and handling

Errors are interface-specific:
- `org.talken.Session1.Error.*`
- `org.talken.Authentication1.Error.*`
- `org.talken.Identity1.Error.*`

Stable proposed error names:
- `NotAuthorized`: wrong internal D-Bus sender or D-Bus/SELinux denial.
- `InvalidRequest`: malformed/empty identifier, zero generation, invalid state token or invalid deadline.
- `DeadlineExceeded`: deadline expired before safe completion.
- `ServiceNotReady`: receiving service or required authority is unavailable.
- `BusInstanceMismatch`: bus ID differs from the current originating bus.
- `ReferenceStale`: reference, instance ID or binding generation no longer matches.
- `TransitionConflict`: another lock transition is active or the requested transition is invalid.
- `GenerationExhausted`: generation cannot advance without wraparound.
- `ResourceExhausted`: safe reference/binding allocation is unavailable.
- `InternalFailure`: unexpected internal failure; never grants authorization.

Normal deny states are typed output results rather than transport errors. Errors and logs contain bounded categories only; no preference values, owner identifiers, credentials, raw keys, security labels, raw process metadata or session references.

## 7. v1 signals

No custom signals are included in v1. Each profile request resolves and evaluates a current snapshot. D-Bus `NameOwnerChanged` or service-watch events may invalidate cached state but never grant access. If later measurements justify notifications, they must be restricted to trusted system-service recipients and remain invalidation hints only.

## 8. Required runtime verification (not implemented)

The machine-readable contract registers TC-WIRE-001..012 for caller allowlists, direct bus validation, stale-generation rejection, AFU/UNLOCKED gating, Begin/Drain/Complete ordering, PENDING behavior, idempotency, deadlines/restarts, active-but-locked semantics and privacy leakage. These tests are plans only; the XML and JSON are design/static artifacts.

## 9. Explicitly open decisions

- Final service names/object paths after service inventory and G0 review.
- Exact D-Bus policy rules, Unix service accounts and SELinux types.
- ProcessFD support in the pinned D-Bus daemon/kernel and a reviewed alternative if unavailable.
- Numeric RPC/deadline budgets from SPEC/29 measurements.
- Fail-closed recovery if Authentication Service, Session Manager or system bus restarts during a lock transition.
- Whether Session Manager remains the barrier coordinator after detailed concurrency review.

## References

- [Semantic Session/Auth exchange](identity-session-auth-exchange.md)
- [Machine-readable wire contract](internal-session-auth-wire-contract.json)
- [D-Bus Specification](https://dbus.freedesktop.org/doc/dbus-specification.html)
- [Caller authorization and lock-transition protocol](identity-profile-authorization.md)
- [SPEC/08 — Data and Identity](../../SPEC/08-data-and-identity-architecture.md)
- [SPEC/10 — System Services](../../SPEC/10-system-services-architecture.md)
- Issues: #35, #41, #49, #54, #143, #166, #168
