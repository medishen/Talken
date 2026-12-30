# TALKEN critical service process isolation and lifecycle model

- **Status:** PROPOSED architecture design; not an accepted ADR or implementation instruction.
- **Scope:** Identity & Profile Service, Session Manager, Authentication Service and the trusted system shell.
- **Evidence:** No service binaries, systemd unit files, SELinux modules or runtime tests are present or claimed by this document.
- **Gate:** G0 remains BLOCKED; ADR-0031 remains PROPOSED; P0 remains NOT STARTED.

## 1. Decision direction

TALKEN will not create one daemon for every logical feature. A logical service is an ownership/API boundary, not automatically a process boundary. Process separation is justified when it creates a real security, privilege, failure or lifecycle boundary.

For the current owner-session security design, the proposed baseline requires four separate process identities:

1. **Identity & Profile Service** — owns profile metadata and preference persistence.
2. **Session Manager** — owns interactive session lifecycle and binding of live D-Bus senders to shell sessions.
3. **Authentication Service** — owns credential-verification outcomes and BFU/AFU plus interactive lock state.
4. **Trusted system shell** — interactive UI client only; it is not an authentication or policy authority.

The first three are mutually distrustful security authorities with different data and method ownership. Co-locating them in one process would collapse the caller identity and SELinux domain boundaries required by the proposed private D-Bus allowlists. The shell must remain outside their privileged processes.

This is a focused process boundary decision, not a decision to split every service in SPEC/10 into a daemon.

## 2. Process ownership and separation

The machine-readable source of truth is [service-process-isolation-model.json](service-process-isolation-model.json).

| Process principal | Owns | Explicitly does not own |
|---|---|---|
| Identity & Profile | Profile records and preference API | Credentials, keys, session lifecycle |
| Session Manager | Interactive sessions and live sender bindings | Profile database, credentials, keys |
| Authentication | Credential outcomes and lock/AFU state | Profile database, session lifecycle |
| Trusted shell | UI presentation and client state | Authorization decisions, profile storage |

Each privileged service must have its own non-login Unix identity and SELinux domain in the final platform profile. The exact account, UID/GID, domain and labels remain **OPEN**; no names are guessed here. Each service accesses only its own authoritative persistent data through its own API.

## 3. Startup and readiness

All four processes require the selected system D-Bus broker. Exact systemd unit dependencies, activation and ordering remain platform decisions.

Do not create hard systemd dependency cycles among Identity, Session Manager and Authentication. They may start independently after the bus is available. Each service must expose or enforce a real readiness condition, and each operation must fail closed if a required peer is unavailable.

Process existence or systemd active state is not proof of readiness. In particular, the shell may be visible before the owner session is ready, but profile operations remain denied until the live Session Manager binding, Authentication state and protected store are all valid.

Whether the services are eagerly started or D-Bus/systemd activated remains OPEN. Lazy activation must not create a lock path that cannot reliably reach the authorities needed to complete the lock barrier.

## 4. Restart and failure semantics

| Failure/restart | Required behavior |
|---|---|
| Identity & Profile restart | Close admission; ensure old commit/disclosure workers terminate; invalidate old drain acknowledgements; drain the new process incarnation before lock completion. |
| Session Manager restart | Invalidate old session references and binding generations. |
| Authentication restart | Invalidate old Auth instance IDs and state generations; deny profile access until a fresh state is obtained. |
| Shell restart | Old D-Bus sender disappears; new process establishes a new binding. |
| System bus restart | Invalidate all unique names, sender identities and in-flight authorization state; rebuild state before access. |
| Peer timeout/unavailable | Return bounded typed unavailable errors; no optimistic fallback or stale authorization. |

These rules preserve the existing D-Bus wire contract's process-incarnation and drain-acknowledgement protections. A timeout is not a successful drain, and service disappearance is not proof that all workers stopped.

## 5. systemd hardening profile — review checklist

This is a checklist, not ready-to-install unit content. The final unit must be tested on the pinned Yocto/systemd release.

- Dedicated non-login service account per privileged process.
- NoNewPrivileges=yes unless a documented capability transition is necessary.
- Empty CapabilityBoundingSet by default; add only reviewed capabilities.
- ProtectSystem=strict with explicit, minimal writable paths.
- ProtectHome=yes, PrivateTmp=yes, RestrictSUIDSGID=yes and LockPersonality=yes where compatible.
- Explicit ReadWritePaths for only the service's own state.
- Explicit device access only for services that own hardware integration.

The following require compatibility evidence before enabling: MemoryDenyWriteExecute, SystemCallFilter, RestrictAddressFamilies, PrivateDevices and DynamicUser. In particular, DynamicUser must not be used until persistent ownership, recovery, update and SELinux labeling semantics are proven.

Do not use a shared privileged Unix account, shared SELinux domain or broad supplementary group as a shortcut around service-to-service authorization.

## 6. Resource and power discipline

Process isolation has a cost, so it must be measured rather than multiplied indiscriminately. Per-service CPU, memory, startup and idle-wakeup budgets remain OPEN until a target image and representative workloads exist.

The target measurements must include idle RSS/PSS, startup latency, wakeups, IPC rate, peak memory and restart recovery. Desktop-host measurements are useful for early profiling but cannot be represented as handset power or memory evidence.

## 7. Required runtime scenarios

The JSON model lists TC-PROC-001..010. They are planned, not implemented or executed. They cover distinct process identities/domains, cross-store denial, caller restrictions, restart invalidation, bus restart, startup-order permutations, lock-drain crash handling, hardening compatibility, resource measurement and restart storms.

## 8. Exit criteria before implementation

1. G0 approval and named architecture/security ownership are complete.
2. The pinned Yocto/systemd/D-Bus/SELinux baseline is known.
3. The four process boundaries and service ownership are reviewed against the threat model.
4. Unix identities, persistent directory ownership and SELinux labels are allocated.
5. The activation and readiness model is tested for lock and recovery paths.
6. Runtime positive/negative authorization and restart scenarios have retained target-image evidence.

## References

- [System Services Architecture](../../SPEC/10-system-services-architecture.md)
- [D-Bus interface contracts](README.md)
- [Least-privilege D-Bus and SELinux policy design](dbus-selinux-policy-design.md)
- [Private Session/Auth wire contract](internal-session-auth-wire-contract.md)
- [Prototype Readiness](../../SPEC/34-prototype-readiness-and-architecture-baseline.md)
