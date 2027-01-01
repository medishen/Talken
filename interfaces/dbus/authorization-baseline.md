# TALKEN D-Bus Sender Authorization Baseline

- **Status:** ACCEPTED architecture baseline under [ADR-0040](../../SPEC/decisions/ADR-0040-dbus-sender-authorization-and-service-access-control.md).
- **Canonical machine-readable policy:** [authorization-baseline.json](authorization-baseline.json).
- **Related:** D-Bus API contracts, [Identity Profile authorization](identity-profile-authorization.md), [SELinux/D-Bus policy design](dbus-selinux-policy-design.md).
- **Evidence boundary:** architecture only; runtime D-Bus policy and SELinux enforcing results are not claimed. G0 remains BLOCKED, ADR-0031 PROPOSED and P0 NOT_STARTED.

## 1. Core invariant

A successful D-Bus connection, a well-known bus name, a caller-supplied service name or a UI-visible enabled button does not authorize a protected method. The **receiver service** is the authoritative authorization enforcement point.

For a privileged call, the receiver reads the actual message sender's unique D-Bus connection name (such as `:1.42`) and queries the bus daemon's connection credentials. On Linux, the required trusted context includes the bus-returned Unix UID and SELinux security label; PID and group IDs are supplementary evidence. If required credentials cannot be verified, the method is denied.

A caller MUST NOT provide its own UID/PID/security label, service name, owner/profile/session ID or `authenticated=true` Boolean as proof.

## 2. Three independent enforcement layers

| Layer | Purpose | Mandatory requirements |
|---|---|---|
| `DBUS_ROUTING_POLICY` | Restrict which unique service identities may send to a destination/interface/member or receive signals | default deny for privileged interfaces; explicit method/member allowlists; restrict well-known name ownership; no broad send_destination=* or receive_sender=* for apps; no unrestricted eavesdrop |
| `SELINUX_MAC` | Constrain process/domain interactions independently of bus routing | dedicated Unix identities and SELinux domains where the boundary requires process separation; explicit send/receive and file/device/key-provider rules; production Enforcing mode; no permissive/unconfined fallback as evidence |
| `RECEIVER_AUTHORIZATION` | Enforce caller and operation policy at the destination service | per-method caller-class allowlist; validate unique sender and actual credentials; check active owner/session and BFU/AFU/lock states where applicable; check operation state, data class and required capability; re-check before protected side effect/commit |

D-Bus routing policy is not receiver authorization. SELinux policy is not a replacement for checking the caller's live session, owner state or operation. The receiver-side check remains required even when bus and SELinux rules appear correct.

## 3. Caller classes

| Caller class | Bus | Authorization |
|---|---|---|
| `trusted-system-service` | system | explicit interface+method allowlist; Unix UID + SELinux label; receiver-side checks |
| `trusted-system-shell` | system | trusted shell process plus current Session Manager binding and Authentication Service state for owner-sensitive methods |
| `device-lifecycle-coordinator` | system | coordinator service identity plus explicit lifecycle operation authorization; operation ID is not a bearer capability |
| `permission-portal-broker` | system | trusted broker identity plus explicit owner consent/capability scope |
| `diagnostic-observer` | system | read-only allowlist; no secrets, raw identifiers or owner content |
| `installable-application` | session/portal | app package identity and per-capability consent; no direct privileged system-bus method |
| `external-relying-party` | not-a-local-caller-class | remote protocol and pairwise credential policy; never trusted as local D-Bus sender |

Installable apps use session-bus portals or narrow brokers. A portal result authorizes only the specific capability and operation; it does not grant direct access to the underlying privileged system service.

## 4. Unique sender, credentials and cache lifetime

- Bind every caller context to the unique D-Bus sender and bus-returned credentials, not only a well-known name.
- Use `GetConnectionCredentials(unique_name)` or the equivalent supported bus credential API. Required Linux credentials are Unix UID and SELinux label; PID is supplementary and cannot be used as persistent identity.
- Credential and authorization caches are valid only for the exact connection lifetime and bounded policy freshness.
- Invalidate cached contexts on NameOwnerChanged, disconnect, bus/service restart, credential/label change, policy-generation change, session-binding change and lock-barrier completion.
- A reconnect creates a new unique sender and MUST repeat credential lookup, service allowlist and session binding.
- Never treat a D-Bus sender name, PID, operation ID or correlation ID as a reusable bearer token.

## 5. Application caller identity through portals

A portal binds an installable app's identity to the **actual live caller**, not to a package ID string supplied by the app.

The trusted Package Manager and sandbox/runtime integration provide the local installation record (package ID and verified publisher/signing identity) and a process/connection binding for the live app instance. The portal also resolves the session-bus unique sender and bus/kernel-provided Unix UID and SELinux security label. These facts are checked together.

An app's manifest, method argument, environment variable, command line, UI state or claimed publisher fingerprint is not runtime proof of caller identity. PID is supplementary and cannot be a persistent identity. If the portal cannot map the live sender to a trusted installed package and publisher, the request is denied.

This mapping is distinct from the privileged backend's identity: when the portal calls a system service on the system bus, that service authenticates the portal process by its actual unique sender, UID and SELinux label and independently applies its receiver-side method policy. The app receives only a scoped resource result or handle; it does not gain backend credentials or general system-bus authority.

## 6. Method-level policy coverage

The current [D-Bus/SELinux authorization matrix](dbus-selinux-authorization-matrix.json) describes the initial Identity & Profile, Session Manager and Authentication Service contracts only. It is not a complete inventory of every TALKEN service method.

Every privileged method must be added to the canonical method-level access matrix before implementation or exposure. Each row states the bus, destination/interface/member, permitted caller class, receiver, D-Bus routing rule, SELinux interaction and receiver-side operation check. An interface/method without an explicit row is denied by default. Static validation cross-checks the XML signature, companion authorization contract and matrix row.

## 7. Signals and properties

Signals, `PropertiesChanged`, readable properties and ObjectManager enumeration are protected data paths:
- Every signal/property declares its publisher and authorized subscriber classes.
- Sensitive owner data, credentials, tokens and stable identifiers are not sent through broad broadcast signals.
- Prefer an authorized unicast method reply or a narrowly targeted signal for sensitive results.
- A protected method does not justify exposing the same value through an unprotected property or signal.
- Subscription/read access is checked for the specific data class and capability; a live bus connection is not sufficient.

## 8. Receiver-side authorization order

1. Resolve actual unique sender and required bus/kernel credentials.
2. Apply D-Bus routing and SELinux constraints.
3. Authorize the sender class for the exact interface/member.
4. Check live session/owner/BFU/AFU/lock and lifecycle state where required.
5. Validate operation-specific arguments after authorization where validation could disclose protected schema/state.
6. Re-check authorization at the protected side-effect or commit boundary.
7. Return typed result/error and bounded security audit event.

For owner-sensitive methods, checks include the live Session Manager and Authentication Service state, BFU/AFU and interactive lock state, the lock Begin/Drain/Complete barrier, current operation state and data classification. A protected mutation is re-authorized immediately before its side effect/commit boundary.

## 9. Polkit boundary

Polkit may mediate interactive local user actions that fit its subject/action model. It is not the sole authority for service-to-service calls, active session/lock checks, Key Broker key release, service health or app access to protected data. A Polkit result does not replace receiver-side caller identity or become a reusable bearer capability.

## 10. Diagnostics and audit

D-Bus signals and readable properties are data paths and are subject to subscriber authorization. A method may be protected while an overly broad signal leaks the same data; both sides are checked. Audit records are bounded to service class, interface/member, allow/deny, reason code and short-lived correlation ID. They do not include credentials, keys, owner/profile IDs, private values or stable device/subscriber IDs.

## 11. Required contract fields

Every privileged interface documents its bus name/path/version, member signatures, method caller classes, credential source, D-Bus and SELinux enforcement points, receiver-side checks, owner/session/BFU/AFU conditions, typed failures, signal/property visibility, audit constraints and runtime test scenarios. Method-level caller allowlists are registered in the canonical access matrix before implementation.

Static XML tests prove interface shape and written assertions only. Runtime D-Bus/SELinux enforcement is not considered passed until tests run on the pinned image with the final system-bus policy and SELinux Enforcing profile.

## 12. Planned runtime verification

- `TC-DBUSAUTH-001`: unauthenticated or unknown unique sender is denied. (planned, not run)
- `TC-DBUSAUTH-002`: spoofed well-known service name cannot impersonate the legitimate service owner. (planned, not run)
- `TC-DBUSAUTH-003`: caller-supplied UID/PID/SELinux/owner/session/authentication fields are ignored or rejected. (planned, not run)
- `TC-DBUSAUTH-004`: wrong Unix UID or SELinux domain is denied by routing and receiver checks. (planned, not run)
- `TC-DBUSAUTH-005`: ordinary application cannot call privileged system-bus methods or subscribe to protected signals. (planned, not run)
- `TC-DBUSAUTH-006`: NameOwnerChanged/disconnect/bus restart invalidates cached sender credentials and authorizations. (planned, not run)
- `TC-DBUSAUTH-007`: reconnect obtains a new unique sender and requires full reauthorization. (planned, not run)
- `TC-DBUSAUTH-008`: owner-sensitive method rechecks AFU, interactive lock state and session binding at commit. (planned, not run)
- `TC-DBUSAUTH-009`: missing Authentication/Session authority fails closed. (planned, not run)
- `TC-DBUSAUTH-010`: Polkit approval alone does not authorize a service-to-service or key-release call. (planned, not run)
- `TC-DBUSAUTH-011`: unauthorized property/signal subscriptions disclose no private data. (planned, not run)
- `TC-DBUSAUTH-012`: audit records contain bounded event codes and no credential, key, owner or device identifiers. (planned, not run)
