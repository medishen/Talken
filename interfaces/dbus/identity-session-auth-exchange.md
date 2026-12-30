# Internal Session Manager and Authentication Service exchange

- **Status:** Proposed semantic contract for review under Issues #35, #41, #49 and #54.
- **Scope:** Trusted service-to-service state exchange used by Identity & Profile Service before admitting interactive owner-profile operations.
- **Wire/API status:** PROPOSED_FOR_REVIEW. A concrete private D-Bus method/signature proposal is in [internal-session-auth-wire-contract.md](internal-session-auth-wire-contract.md); final production names, policy/SELinux identities, transport approval and lock-barrier implementation remain OPEN.
- **Not a new ADR:** It refines the existing service and identity boundaries. It does not approve ADR-0031, pass G0, or authorize P0 execution.
- **Machine-readable companion:** [identity-session-auth-exchange.json](identity-session-auth-exchange.json).
- **Proposed private wire API:** [internal-session-auth-wire-contract.md](internal-session-auth-wire-contract.md), with canonical proposed XML and [machine-readable method contract](internal-session-auth-wire-contract.json).

## 1. Purpose and security boundary

The profile-preference API needs to establish three independent facts before allowing interactive access:

1. **Connection-to-session binding:** the live D-Bus connection that made the current request belongs to the active trusted TALKEN system-shell session.
2. **Authentication/interactive authorization state:** the owner is AFU and the interactive session is authoritatively UNLOCKED, not merely that a credential was verified at some earlier time.
3. **Storage readiness:** the Identity & Profile Service can access its own protected owner-profile store through the approved storage/key lifecycle.

No single service can establish all three facts. The final authorization decision belongs to Identity & Profile Service, which also enforces its own profile-data ownership and transaction rules.

## 2. Authority boundaries

| Component | Authoritative responsibility | Explicit non-responsibility |
|---|---|---|
| D-Bus daemon / policy | Live connection identity and bus-supplied peer credentials; system-bus access policy | Owner authentication or profile authorization |
| SELinux | Process/security-domain access restrictions | Session membership or credential verification |
| Session Manager | Interactive-session lifecycle and binding a live D-Bus connection to the trusted system-shell session | Credential verification, BFU/AFU, profile-data ownership, key release |
| Authentication Service | Credential verification, BFU/AFU and interactive authentication/lock authorization state | D-Bus caller identity, shell process membership, profile data, raw key export |
| Key Broker / protected-storage boundary | Controlled key lifecycle and protected owner-data availability | Proof that a caller belongs to the shell session |
| Identity & Profile Service | Final authorization enforcement for profile APIs, profile data, schema and transaction | Credential verification, session lifecycle, key release |

The Session Manager's session state and the Authentication Service's authorization state are deliberately separate. **ACTIVE means that the shell session exists; it does not mean the interactive UI is unlocked.** An ACTIVE session may validly coexist with Authentication Service LOCKED after first unlock. That is a normal active-but-locked state: interactive profile methods are denied, while separately approved AFU background APIs apply their own policies. Neither authority may override the other.

## 3. Request and state-exchange sequence

For each interactive profile method, the receiver performs the following logical sequence:

1. **Capture invocation context.** Identity & Profile Service obtains the unique D-Bus sender name and peer credentials from the actual current method invocation and bus. It does not accept replacement values from method arguments or from the UI.
2. **Apply static restrictions.** D-Bus policy and SELinux must permit the receiving service/interface/method and the caller's security domain. A successful bus connection alone is insufficient.
3. **Resolve the live connection.** Identity & Profile Service asks Session Manager to resolve that exact still-live connection. Session Manager cross-checks bus connection identity and trusted process/session membership; it does not trust a caller-supplied PID, UID, owner ID, profile ID or session ID.
4. **Evaluate authentication state.** Identity & Profile Service asks Authentication Service for current BFU/AFU and interactive authorization state associated with the resolved trusted session binding.
5. **Check storage independently.** Identity & Profile Service verifies that its own protected owner store is READY. AFU does not imply that storage is ready, and storage readiness does not imply that the caller is authorized.
6. **Admit under the lock barrier.** All checks must refer to the same current binding/session generation. The operation is admitted only while the interactive session remains ACTIVE and the Authentication Service remains AFU + UNLOCKED.
7. **Revalidate at the transaction boundary.** The operation's commit/result must be ordered with lock transition. No interactive write may commit and no interactive result may be disclosed after lock completion.

An ALLOW_CANDIDATE from Authentication Service means only that the authentication predicates are satisfied for the supplied trusted session binding. It is not a bearer grant and does not bypass D-Bus policy, SELinux, Session Manager binding, protected-storage readiness or Identity & Profile Service's own authorization.

## 4. Session Manager binding result

The semantic response from Session Manager distinguishes:

- **Binding result:** BOUND, NOT_BOUND, UNAVAILABLE or CONTRADICTORY.
- **Principal class:** TRUSTED_SYSTEM_SHELL, OTHER or UNKNOWN.
- **Session lifecycle:** ACTIVE, LOCKING, ENDING, ENDED or UNAVAILABLE.
- **Binding generation:** a monotonically increasing generation scoped to the current Session Manager service incarnation.
- **Internal session reference:** an optional opaque correlation reference for trusted service-to-service use. It is generation-bound, non-transferable and non-secret. It is not an authorization capability, not a profile identifier, and must never be exposed to applications or accepted from a caller.
- **Service-instance generation:** changes on Session Manager restart and invalidates references/snapshots from the previous instance.

Only BOUND + TRUSTED_SYSTEM_SHELL + ACTIVE for the exact live invocation connection is a candidate for further evaluation. All other results fail closed.

A D-Bus unique name is meaningful only in the lifetime of its originating bus connection. A PID or UID by itself is not a durable identity and must not be used to bind a request to a session.

### Verifying the original bus connection

Session Manager must not trust a UID, PID or security label simply because Identity & Profile Service forwarded it in an internal request. It must independently query the **originating system-bus daemon** for the exact unique sender name observed on the original method invocation, using the standard `org.freedesktop.DBus.GetConnectionCredentials` method. The method returns the credentials the bus can determine; the D-Bus specification explicitly allows credentials to be omitted when they cannot be determined. Consequently, the platform's required credential set must be documented, and absence of a required value means deny rather than silently downgrade.

For the enforcing Linux production profile, the required evidence must include the connection's UnixUserID and LinuxSecurityLabel from the bus daemon's credential dictionary. For process identity, prefer ProcessFD, which pins the original process and is safer than a numeric ProcessID against PID reuse. The D-Bus specification explicitly warns that ProcessID is subject to reuse; a PID alone is therefore not sufficient. If the pinned bus/kernel does not provide ProcessFD, a reviewed race-resistant process-lifetime verification alternative is required, otherwise binding fails closed. The exact bus/kernel support and alternative remain platform-profile outputs; a partial credential dictionary is never silently accepted.

Session Manager must also obtain the originating bus daemon's unique instance ID using `org.freedesktop.DBus.GetId`. The unique connection name is not reused during a single bus instance's lifetime, but a restarted daemon is a new naming domain. Every binding generation and internal session reference must therefore be scoped to the bus instance ID as well as the Session Manager instance generation.

The trusted shell must exclusively control the D-Bus connection. Its connection file descriptor must not be inherited, transferred, proxied or shared with installable applications or another untrusted process. The exact process/FD enforcement mechanism remains OPEN. If the platform cannot establish that exclusivity boundary, the connection is not eligible for interactive profile authorization.

## 5. Authentication Service state result

The Authentication Service response is associated with the generation-bound internal session reference and includes:

- **Service result:** AVAILABLE, UNAVAILABLE or CONTRADICTORY.
- **First-unlock state:** BFU, AFU or UNKNOWN.
- **Interactive authorization state:** UNLOCKED, LOCKING, LOCKED or UNKNOWN.
- **Observed binding generation:** must equal the generation supplied by Identity & Profile Service from the Session Manager result.
- **Authentication-state generation:** monotonically increasing within the current Authentication Service instance.
- **Service-instance generation:** changes on restart and invalidates prior snapshots/references.

A candidate result requires AVAILABLE + AFU + UNLOCKED and an exact binding-generation match. BFU, LOCKING, LOCKED, UNKNOWN, unavailable authorities, contradictory values or generation mismatch deny access.

Authentication Service reports authentication and lock authorization state; it does not assert that a D-Bus caller is the shell. It does not export credentials, key material or profile data.

### Internal service-to-service caller validation

The exchange itself is privileged IPC. Session Manager and Authentication Service must independently authenticate the actual D-Bus sender of each private request as the authorized Identity & Profile Service, using the explicit D-Bus policy and SELinux boundary. An application or UI cannot call these internal exchange operations, and a forwarded owner/session claim is never accepted as a substitute for the actual service sender.

Authentication Service must also validate that the opaque session reference originated from the current Session Manager instance and belongs to the exact binding generation being evaluated. The reference is a correlation handle only: possession of it does not grant authorization. Replies are unicast to the authorized requesting service, never broadcast to applications or unrelated subscribers. Exact private service identities, policy rules and the implementation transport remain OPEN.

## 6. Combined decision and contradiction handling

The Identity & Profile Service may admit an interactive profile operation only when every condition below is true:

- the current D-Bus invocation passes D-Bus policy and SELinux;
- Session Manager resolves the exact live connection as BOUND, TRUSTED_SYSTEM_SHELL and ACTIVE;
- Authentication Service returns AVAILABLE, AFU and UNLOCKED for that same binding generation;
- the Identity & Profile Service is READY;
- its protected owner-profile store is READY;
- the lock barrier admits the operation and can serialize its completion against a lock transition.

Examples of contradictions and required results:

| Observed state | Required result |
|---|---|
| Session Manager ACTIVE; Authentication Service LOCKED | Deny interactive profile methods; this is a valid active-but-locked state, not a contradiction |
| Session Manager LOCKING; Authentication Service UNLOCKED | Deny; treat lock as pending and stop admission |
| Session Manager ENDING; Authentication Service UNLOCKED | Deny; session lifecycle takes the interactive client out of service |
| Authentication Service reports another binding generation | Discard snapshot and resolve again; fail closed if mismatch persists |
| Either authority service unavailable or contradictory | Deny with ServiceNotReady at the profile API boundary |
| Protected store not READY | Deny with StorageUnavailable at the profile API boundary |

Authorization must precede profile-key/value validation and any profile-dependent disclosure, preserving the schema-oracle protection in [the caller authorization contract](identity-profile-authorization.md).

## 7. Freshness, events and service restart

Authoritative state is queried or validated for every interactive profile operation. A previous successful call, a UI cache, or a remembered AFU + UNLOCKED Boolean is never sufficient.

Session Manager and Authentication Service may expose state-change notifications to trusted subscribers, but notifications are **invalidation hints only**:

- receiving a notification never grants authorization;
- a missed notification cannot leave an old authorization valid;
- after reconnect, subscription loss or uncertainty about event delivery, the next operation first obtains authoritative current snapshots;
- after a service restart, the new service-instance generation invalidates all references and state snapshots from the prior instance;
- a method must fail closed when it cannot establish that its snapshots belong to current service instances and the same binding generation.

Do not introduce an arbitrary time-to-live as a substitute for revalidation. Exact event names, subscription mechanics and generation representation remain open.

## 8. Lock transition ordering

The existing lock-barrier requirement is preserved and made cross-service:

1. Session Manager begins the interactive lifecycle transition to LOCKING.
2. Authentication Service changes the authoritative interactive authorization state to LOCKING for that same transition; it must not continue to report UNLOCKED after the lock is pending.
3. Identity & Profile Service stops admitting new interactive profile operations and invalidates cached authorization.
4. Every already-admitted operation settles before lock completion: either its reply/commit completes before the barrier, or it is cancelled/rejected without commit. No admitted operation may retain the ability to commit or disclose an interactive result after completion.
5. The system must not acknowledge lock completion or present the lock transition as complete until the drain conditions hold and the authoritative authorization state is LOCKED.

Forbidden states:
- a profile mutation commits after lock completion;
- an interactive profile result is disclosed after lock completion;
- Session Manager reports an ACTIVE unlocked shell while Authentication Service reports LOCKED or LOCKING;
- Authentication Service reports UNLOCKED after Session Manager has begun the lock transition.

**Still OPEN:** the coordinator's process/service location, how it obtains and validates drain acknowledgements, whether it uses private D-Bus calls or an in-process gate, and exact cancellation/timeout behavior. This document fixes observable semantics, not topology.

## 9. Unlock transition ordering

- Credential material is submitted only to Authentication Service through its approved protected path.
- Authentication Service alone verifies the credential and records the authoritative result.
- Required protected-storage/key lifecycle actions occur through their separate approved boundary; key material is not sent to Identity & Profile Service.
- Session Manager must not expose the interactive owner shell as ACTIVE until Authentication Service authoritatively reports UNLOCKED.
- Identity & Profile Service obtains fresh binding and authentication generations before admitting the next profile operation.

A UI event or a successful authentication event from the past is not a persistent authorization token.

## 10. Privacy and diagnostics

Internal exchange messages must not carry raw credentials, raw owner encryption keys, preference values, owner profile contents or caller-supplied owner/profile identifiers.

The internal session reference must not be logged, exposed to applications, persisted as an owner identifier, or accepted from a caller. Diagnostics may use bounded event codes, non-sensitive state categories, current service-instance generations and transition outcomes. Routine logs must not contain stable owner identifiers or unnecessary raw process/connection metadata.

## 11. Runtime verification plan

The machine-readable contract registers these runtime scenarios as **not implemented**:

- TC-XAUTH-001 — live shell connection resolves to exactly one current trusted shell session.
- TC-XAUTH-002 — PID/UID/name/session spoofing or stale connection reference cannot bind to another session.
- TC-XAUTH-003 — binding-generation mismatch or Session Manager restart invalidates prior reference.
- TC-XAUTH-004 — Authentication Service refuses unknown/stale session reference and returns current binding generation.
- TC-XAUTH-005 — BFU and every non-UNLOCKED state deny interactive profile access.
- TC-XAUTH-006 — AFU background-key availability does not imply interactive Settings authorization.
- TC-XAUTH-007 — lock transition moves both authorities out of the unlocked/active state without a completion race.
- TC-XAUTH-008 — Identity & Profile Service drains/cancels admitted operations before lock completion.
- TC-XAUTH-009 — missed state event, reconnect or service restart forces authoritative resynchronization.
- TC-XAUTH-010 — contradictory states and unavailable authorities fail closed.
- TC-XAUTH-011 — no credentials, keys, owner IDs or profile data cross the internal exchange or enter diagnostics.
- TC-XAUTH-012 — unlock activation occurs only after Authentication Service verification and fresh state generations.

These are planned scenarios only. No runtime service, private D-Bus interface, SELinux policy, lock coordinator or production authentication behavior is implemented or validated by this contract.

## 12. Explicitly open implementation choices

- Private D-Bus method names, object paths, signatures and introspection XML.
- Whether internal calls use D-Bus or an approved in-process coordinator.
- Exact bus-daemon credential lookup mechanism for the original live sender.
- Generation width, persistence scope and wraparound handling.
- Event/signal names, delivery and subscription mechanics.
- Lock-barrier coordinator, drain acknowledgement, timeout and cancellation details.
- Protected-storage readiness provider and exact Key Broker integration.

Resolve these through Issues #35, #41, #49 and #54 after the platform/build baseline is approved. Do not treat this semantic contract as approval to implement before G0.

## References

- [Caller authorization and lock-transition protocol](identity-profile-authorization.md)
- [Machine-readable state-exchange contract](identity-session-auth-exchange.json)
- [D-Bus contracts overview](README.md)
- [SPEC/08 — Data and Identity](../../SPEC/08-data-and-identity-architecture.md)
- [SPEC/10 — System Services](../../SPEC/10-system-services-architecture.md)
- [D-Bus Specification — GetConnectionCredentials, GetId and unique connection names](https://dbus.freedesktop.org/doc/dbus-specification.html)
- Issues: #35, #41, #49, #54, #143, #166, #168
