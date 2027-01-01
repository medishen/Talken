# ADR-0040 — D-Bus Sender Authorization and Service Access Control

- **Status:** ACCEPTED
- **Date:** 2027-01-01
- **Decision owners:** Repository owner through delegated architecture decision; this ADR does not appoint a Product Owner, Architecture Decision Authority or G0 gate approver.

## Context

TALKEN uses the D-Bus system bus as the privileged local control plane and portal frontends for installable applications. A bus connection or well-known service name is not sufficient proof that a caller is entitled to invoke a sensitive method. Authorization must survive process restart, unique-name changes, lock transitions, policy updates and service failures, and must cover signals/properties as well as method calls.

Existing contracts already define detailed owner-session rules for Identity & Profile, Session Manager and Authentication Service. The project needs one common sender-identity and method-authorization baseline that applies across all privileged service APIs without replacing their domain-specific policy.

## Standards and design basis

- **D-Bus Specification and API Design Guidelines:** unique connection names, bus-provided peer credentials, method/member policy and the security implications of signals/properties.
- **Linux peer credentials:** the bus/kernel-provided Unix UID and security label are authoritative input for local process identity. PID is supplementary and is not a persistent identity because processes can exit and identifiers can be reused.
- **SELinux:** mandatory access control independently constrains which process domains may communicate and access service-owned resources.
- **systemd/sd-bus:** service activation, process supervision and credential retrieval are platform mechanisms, not substitutes for receiver authorization.
- **Polkit:** appropriate for interactive local-user authorization actions that fit its subject/action model; it is not a generic service-to-service authorization protocol or bearer-token system.

## Constraints

- Preserve ADR-0007 domain ownership: the receiver service remains authoritative for its own methods and data.
- Preserve ADR-0036 owner-profile state authority and the Session Manager/Authentication Service lock-barrier protocol.
- Preserve ADR-0039 application identity boundaries: package/publisher identity is derived from a trusted sandbox/package-manager mapping, never accepted as a caller claim.
- Preserve the default-deny application sandbox and portal model in SPEC/09.
- Preserve three independent enforcement layers: bus routing policy, SELinux MAC and receiver-side method authorization.
- Preserve fail-closed behavior when identity, credentials, security label, session state or an authority service is missing, stale or contradictory.
- Do not invent production Unix usernames, UID/GID allocations, SELinux type names, D-Bus policy stanzas or systemd unit files before the target image and service-process model are pinned.
- Do not claim runtime authorization or SELinux Enforcing evidence from a static policy document or emulator-only interface test.

## Options considered

### Option A — Treat D-Bus connection or well-known name ownership as authorization

Rejected. Any process allowed to connect may obtain a bus connection. A well-known name is a routing identity that can change owner; it is not a proof of caller credentials, app publisher or live owner session.

### Option B — Trust caller-supplied UID, PID, app ID, service name or authenticated Boolean

Rejected. These arguments are self-asserted data and are trivially spoofable by a caller. A PID can also be reused after process exit and cannot serve as a durable identity.

### Option C — Rely only on D-Bus daemon policy or only on SELinux

Rejected. Bus policy restricts message routing but does not know every operation-specific owner/session rule. SELinux constrains process-domain interactions but does not replace the service's domain policy or live authorization checks. Either layer alone leaves gaps.

### Option D — Combine unique sender and bus/kernel credentials, D-Bus routing rules, SELinux and receiver-side method authorization

Selected. This keeps process identity, transport policy and domain authorization separate and makes every sensitive side effect subject to a current receiver decision.

## Decision

TALKEN adopts **Option D**.

### 1. Receiver-authoritative identity

For each privileged call, the receiving service derives the caller from the actual message context:

1. Obtain the unique D-Bus sender name assigned by the bus for that live connection (for example `:1.42`).
2. Retrieve the connection credentials using the bus credential API (such as `org.freedesktop.DBus.GetConnectionCredentials(unique_name)` or the equivalent supported sd-bus API).
3. Require the bus/kernel-provided Unix UID and Linux security label where supported by the selected Linux/D-Bus platform.
4. Treat process ID and supplementary group IDs only as additional, short-lived diagnostic/context information; PID MUST NOT be a persistent identity key or proof of publisher identity.
5. Deny if required credentials are absent, malformed, stale, contradictory or cannot be validated.

The receiver MUST NOT accept caller-supplied `uid`, `pid`, `selinux_type`, `claimed_service_name`, `owner_id`, `profile_id`, `session_id`, `authenticated=true`, `privilege=true` or Key Broker state as evidence of identity or authority.

A unique D-Bus sender is connection-scoped, not a reusable identity. Reconnect creates a new sender and requires fresh credential lookup and full authorization.

### 2. Three independent enforcement layers

All privileged service interfaces use three independent layers:

| Layer | Authority | Normative rule |
|---|---|---|
| D-Bus routing policy | Bus daemon configuration | Default deny for privileged destinations/interfaces/members; explicit method/signal/property allowlists; restrict well-known name ownership; no broad wildcard application send/receive or unrestricted eavesdrop. |
| SELinux MAC | Kernel LSM and policy | Production Enforcing mode; service-specific domains where process separation is required; explicit D-Bus send/receive, file, device and key-provider rules; no permissive or unconfined fallback as acceptance evidence. |
| Receiver-side method authorization | Destination service | Per-member caller-class allowlist; validate the actual unique sender and credentials; check live owner/session/BFU/AFU/lock/lifecycle state where applicable; validate capability/data scope; re-check before a protected side effect or commit. |

A D-Bus allow rule never replaces SELinux. SELinux never replaces receiver-side operation authorization. A successful connection, a well-known name, a package declaration or a visible UI button grants no protected operation by itself.

### 3. Application identity propagation through portals

Application package identity and publisher trust are separate from the host process's Unix/SELinux identity:

- Package Manager and the selected sandbox/runtime establish the local package ID, verified publisher/signing identity, package version and installation binding.
- Portal frontend/backend obtains application identity from the trusted sandbox/runtime context and verifies its binding to the actual caller process/connection through the selected platform integration.
- The app ID and publisher are not accepted from method arguments, environment variables or UI-supplied strings as identity proof.
- The privileged backend independently checks its own D-Bus sender credentials and SELinux label. It authorizes the specific portal operation using the verified application principal, permission grant, resource scope, device/lock state and capability policy.
- The app receives only the user-selected resource, narrow handle or operation result. It never receives the privileged service identity, service credentials or broad system-bus access.

The exact Flatpak/bubblewrap/portal-to-SELinux binding mechanism remains implementation work for the pinned Yocto/runtime/kernel profile. If the selected sandbox cannot provide reliable caller attribution, the affected capability remains unavailable; the system MUST NOT fall back to trusting a claimed app ID.

### 4. Caller classes and authorization scope

The canonical caller classes are:

| Caller class | Expected bus/path | Required receiver checks |
|---|---|---|
| Trusted system service | system bus | Exact service identity, UID/security label and per-method allowlist; operation-specific state and data ownership. |
| Trusted system shell | system bus for privileged internal APIs | Trusted shell identity plus live Session Manager binding and Authentication Service state for owner-sensitive methods. |
| Device Setup & Lifecycle Coordinator | system bus | Coordinator service identity and explicit lifecycle operation authorization; operation ID is not a bearer capability. |
| Permission & Portal Broker | system bus | Broker identity, verified app principal, owner grant and capability/resource scope; no transfer of blanket authority to the app. |
| Diagnostics observer | system bus | Read-only allowlist; no raw credentials, keys, owner content or stable identifiers. |
| Installable application | session bus and portal API | Trusted package/sandbox identity and the specific owner grant/capability; no direct privileged system-bus method. |
| External relying party | not a local D-Bus caller | Separate authenticated remote protocol and ADR-0039 pairwise identity policy; never treated as a local sender. |

A service method may allow more than one class only when the method's documented purpose requires it. Role names or caller class strings carried in method parameters are not authoritative.

### 5. Session, BFU/AFU and operation authorization

For owner-sensitive APIs, the receiving service combines sender identity with authoritative state from the service that owns each decision:
- Session Manager resolves the live caller connection to the active trusted shell/session binding.
- Authentication Service supplies the current BFU/AFU and interactive authorization/lock state.
- Key Broker/protected storage reports its own readiness/key lifecycle state; a ready key does not grant caller authorization.
- The receiving service enforces its own data and operation policy.

A cached authorization context is valid only for the exact live sender/connection and bounded policy freshness. It MUST be invalidated on sender disappearance/NameOwnerChanged, disconnect, bus restart, service restart, UID/security-label/policy-generation change, session-binding change and lock-barrier completion.

Before a sensitive operation mutates or discloses protected state, the receiver MUST re-check the required authorization at the side-effect/commit boundary. A lock barrier must serialize in-flight interactive operations so no mutation or disclosure can complete after LOCKED is acknowledged. Detailed owner-session semantics remain in [identity-profile-authorization.md](../../interfaces/dbus/identity-profile-authorization.md) and the private Session/Auth exchange contracts; this ADR establishes the common caller baseline and does not replace those state machines.

### 6. Signals, properties and unicast disclosure

Signals and readable properties are protected data paths, not exempt from authorization:
- System-service signals and property subscriptions use explicit receiver/sender and subscriber policy.
- Sensitive owner data, credentials, tokens, raw device/subscriber identifiers and private content MUST NOT be placed in broad broadcast signals.
- Prefer unicast replies or narrowly scoped signals to subscribers that are authorized for the specific data class.
- A service MUST check signal/property visibility consistently with the corresponding method authorization; protecting a method while exposing the same value through a property or signal is forbidden.
- Bus eavesdropping is restricted to explicit trusted diagnostics/development policy and is not a production app capability.

### 7. Polkit boundary

Polkit MAY mediate interactive local-user actions that fit the Polkit subject/action model. It MUST NOT be the sole authorization control for:
- non-interactive service-to-service calls;
- live owner/session and lock-barrier state;
- Key Broker key release or protected authenticator operations;
- service health/readiness;
- application access to protected owner data.

A Polkit result does not replace receiver-side caller identity and operation authorization, and is not a reusable bearer capability.

### 8. Errors, audit and information minimization

- Unknown sender, missing credential/security label, stale session binding or unavailable authority fails closed.
- Stable typed errors are used without disclosing whether another owner/profile, private preference key, resource, secret or protected schema exists to an unauthorized caller.
- Audit events are bounded to event code, caller service class, interface/member, allow/deny, reason code and short-lived correlation ID.
- Audit/log records MUST NOT contain credentials, keys, owner/profile IDs, private data values, raw credential maps, stable device/subscriber IDs, app-install IDs or pairwise remote subjects.
- A local owner-facing privacy surface MAY retain a separately protected local app/package reference where needed for attribution, subject to its own retention policy; this is not a default telemetry/log field.

## Consequences

### Positive
- Bus connectivity and well-known name ownership cannot be mistaken for full authorization.
- Process identity, transport policy, SELinux access and domain authorization remain independent and auditable.
- Applications receive capability-specific portal access instead of broad privileged system APIs.
- Owner/session authorization survives reconnect, service restart and lock transitions through explicit invalidation/revalidation.
- Signals and properties receive the same confidentiality review as method replies.

### Negative and residual risks
- Every privileged service method requires a reviewed caller-class and operation policy.
- Package/publisher attribution depends on a correct sandbox/runtime-to-SELinux identity mapping.
- Receiver-side checks and lock-barrier integration add implementation and concurrency complexity.
- Final UID/GID allocation, SELinux types, bus daemon configuration and per-platform policy syntax remain target-specific.

## Validation and evidence boundary

- Static policy tests validate the schema, required credential fields, caller classes, invalidation rules, error/audit boundaries and consistency with existing service contracts.
- Runtime tests TC-DBUSAUTH-001..012 must exercise actual unique sender/peer credentials, well-known-name spoofing, wrong UID/SELinux domain, application portal isolation, signal/property subscription denial, reconnect invalidation, Polkit misuse and secret-free audit output.
- Runtime enforcement requires the pinned D-Bus daemon/system bus, final Unix identities, enforcing SELinux policy, unit/process model, package/sandbox mapping and actual receiver methods.
- These runtime tests are **planned, not executed**. No production D-Bus policy file, final SELinux domain set, runtime sender spoofing denial or Enforcing-mode result is claimed by this ADR.

## References

- [SPEC/07 — Security Architecture](../07-security-architecture.md)
- [SPEC/09 — Application Architecture](../09-application-architecture.md)
- [SPEC/10 — System Services Architecture](../10-system-services-architecture.md)
- [SPEC/21 — Privacy Controls and Permissions](../21-privacy-controls-permissions-and-security-transparency.md)
- [SPEC/27 — Observability and Diagnostics](../27-observability-diagnostics-logging-and-crash-reporting.md)
- [Common machine-readable authorization baseline](../../interfaces/dbus/authorization-baseline.json)
- [Common human-readable authorization baseline](../../interfaces/dbus/authorization-baseline.md)
- [Identity & Profile caller authorization](../../interfaces/dbus/identity-profile-authorization.md)
- [D-Bus SELinux authorization matrix](../../interfaces/dbus/dbus-selinux-authorization-matrix.json)
- [D-Bus and SELinux policy design](../../interfaces/dbus/dbus-selinux-policy-design.md)
- [Internal Session/Auth state exchange](../../interfaces/dbus/identity-session-auth-exchange.md)
