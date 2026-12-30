# TALKEN least-privilege D-Bus and SELinux policy design

- **Status:** PROPOSED design input; not an accepted ADR or installable policy.
- **Scope:** Four existing D-Bus interfaces: the profile-preference API and three proposed private Session Manager / Authentication / Identity interfaces.
- **Evidence:** Static design only. No D-Bus daemon configuration, SELinux policy module, service identity, runtime enforcement or hardware test is claimed.
- **Gate:** G0 remains BLOCKED; ADR-0031 remains PROPOSED; P0 remains NOT STARTED.

## 1. Security model

The policy has three independent enforcement layers:

1. **D-Bus broker policy** narrows message routing by destination, interface and member where supported by the selected daemon.
2. **SELinux** confines service processes and constrains which domains may communicate with which service domains.
3. **Receiver-side authorization** checks the actual unique D-Bus sender and bus-supplied credentials, then enforces the method-specific caller allowlist and live session/authentication state.

All three are required. A well-known bus name is a routing identifier, not proof of the caller's identity. A successful D-Bus connection is not authorization. A D-Bus rule is not a replacement for SELinux or receiver-side checks.

The exact syntax and supported policy features must be verified against the D-Bus daemon and SELinux reference-policy version selected by the pinned Yocto platform. Do not copy illustrative snippets into an image before that verification.

## 2. Method-level caller matrix

The machine-readable source of truth is [dbus-selinux-authorization-matrix.json](dbus-selinux-authorization-matrix.json). Its caller allowlists are:

| Receiving interface / method | Only permitted caller class |
|---|---|
| Identity1.ProfilePreferences.GetPreference | Trusted system shell |
| Identity1.ProfilePreferences.SetPreference | Trusted system shell |
| Identity1.ProfilePreferences.ResetPreference | Trusted system shell |
| Session1.InternalBinding.ResolveInvocation | Identity & Profile Service |
| Session1.InternalBinding.ValidateBinding | Authentication Service |
| Authentication1.InternalOwnerSession.EvaluateInteractiveState | Identity & Profile Service |
| Authentication1.InternalOwnerSession.BeginInteractiveLock | Session Manager |
| Authentication1.InternalOwnerSession.CompleteInteractiveLock | Session Manager |
| Identity1.InternalSessionControl.DrainInteractiveProfileOperations | Session Manager |

No app or third-party process is a permitted caller. There is no wildcard method grant.

## 3. Principal registry

Logical principals are registered in the JSON matrix. The following platform identities intentionally remain **OPEN**:

- Unix account, UID and GID for each service;
- SELinux process domain and object types;
- trusted shell process identity;
- exact process boundaries and whether any logical services share a process.

Do not fill these fields with guessed values such as generic `talken`, `system_u` or guessed `*_t` types. Shared UIDs/domains weaken isolation and require an explicit threat-model decision.

## 4. D-Bus policy template (illustrative only)

The following is a shape guide, not a complete or installable policy. Replace placeholders only after selecting the daemon, its supported policy syntax and the actual service accounts. A rule that grants a sender by Unix user may be broader than the method-level matrix if multiple processes share that UID.

```xml
<!-- NON-INSTALLABLE TEMPLATE — placeholders are intentionally unresolved. -->
<busconfig>
  <policy user="__IDENTITY_PROFILE_SERVICE_USER__">
    <allow own="org.talken.Identity1"/>
    <allow send_destination="org.talken.Session1"
           send_interface="org.talken.Session1.InternalBinding"
           send_member="ResolveInvocation"/>
    <allow send_destination="org.talken.Authentication1"
           send_interface="org.talken.Authentication1.InternalOwnerSession"
           send_member="EvaluateInteractiveState"/>
  </policy>

  <policy user="__SESSION_MANAGER_SERVICE_USER__">
    <allow own="org.talken.Session1"/>
    <allow send_destination="org.talken.Authentication1"
           send_interface="org.talken.Authentication1.InternalOwnerSession"
           send_member="BeginInteractiveLock"/>
    <allow send_destination="org.talken.Authentication1"
           send_interface="org.talken.Authentication1.InternalOwnerSession"
           send_member="CompleteInteractiveLock"/>
    <allow send_destination="org.talken.Identity1"
           send_interface="org.talken.Identity1.InternalSessionControl"
           send_member="DrainInteractiveProfileOperations"/>
  </policy>

  <policy user="__AUTHENTICATION_SERVICE_USER__">
    <allow own="org.talken.Authentication1"/>
    <allow send_destination="org.talken.Session1"
           send_interface="org.talken.Session1.InternalBinding"
           send_member="ValidateBinding"/>
  </policy>

  <!-- The trusted-shell rule must be narrowly bound to the selected
       shell principal and only the three ProfilePreferences methods.
       Do not replace it with a broad group grant. -->
</busconfig>
```

**Important limitations:** D-Bus policy syntax and rule matching must be confirmed for the actual daemon. The snippet does not establish SELinux confinement, does not prove that a user identity maps to one process, and intentionally omits the shell stanza until its process identity is selected. If the daemon cannot express the exact caller/method relationship, enforce the missing restriction in SELinux and in the receiver; never widen access to compensate.

## 5. SELinux policy design template

No concrete `.te`, `.fc` or `.if` module is supplied yet. The exact reference-policy macros and D-Bus object labeling differ by platform release and must be selected with the Yocto security profile.

The eventual policy must provide, at minimum:

- distinct service domains for Identity & Profile, Session Manager and Authentication Service when they run as separate processes;
- a narrowly scoped trusted-shell domain or equivalent enforceable process identity;
- explicit service-name ownership and D-Bus communication permissions;
- only the method-level interactions listed in the matrix;
- no direct app-domain access to the privileged system-bus interfaces;
- no general access to owner-profile storage for the shell, Session Manager or Authentication Service;
- audit rules for denied access without logging profile values, credentials, keys or owner-private data.

If two logical services share one process, the implementation must document the resulting shared security domain and re-evaluate every cross-service caller restriction. Do not pretend that SELinux can distinguish logical services that the process model does not separate.

## 6. Receiver-side mandatory checks

Each receiving method must validate the actual D-Bus sender and enforce its exact caller allowlist. The receiving service must not trust a caller-supplied sender name, UID, PID, security label or role. For the Identity profile API, preserve the fresh Session Manager binding and Authentication Service state checks, AFU + UNLOCKED gate, storage readiness gate and lock barrier. For the private APIs, preserve the method-specific allowlists in the wire contract.

Authorization must precede profile-key/value validation and profile-dependent disclosure. Missing or contradictory credentials, labels, service state, sender binding or policy evidence means deny.

## 7. Required negative and positive tests

Before any policy is considered production-ready, execute the tests in the JSON matrix on the pinned target image. Include positive cases for each explicitly allowed method and negative cases for:

- a different service with an otherwise valid system-bus connection;
- an app process and an unknown/unconfined domain;
- a permitted service calling a method not assigned to it;
- wrong UID, wrong SELinux label, missing credentials and stale sender;
- service restart or well-known-name owner change;
- profile access during BFU, LOCKING, LOCKED, storage failure and authority-service unavailability.

Static XML/JSON tests only verify written consistency. They do not prove broker policy or SELinux enforcement.

## 8. Exit criteria before policy implementation

1. G0 approval and named architecture/security ownership are complete.
2. Yocto release, D-Bus daemon and SELinux policy baseline are pinned.
3. Service process boundaries and Unix identities are decided.
4. The trusted-shell identity is enforceable and not a broad shared account.
5. D-Bus and SELinux policy syntax is validated against the exact platform.
6. Positive and negative runtime tests are implemented and have target-image evidence.

## References

- [D-Bus interface contracts](README.md)
- [Private Session/Auth wire contract](internal-session-auth-wire-contract.md)
- [Profile preference authorization](identity-profile-authorization.md)
- [System Services Architecture](../../SPEC/10-system-services-architecture.md)
- [Prototype Readiness](../../SPEC/34-prototype-readiness-and-architecture-baseline.md)
