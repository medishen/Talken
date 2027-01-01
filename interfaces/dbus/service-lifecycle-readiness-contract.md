# TALKEN critical service lifecycle and readiness contract

- **Status:** Accepted critical-service lifecycle baseline under [ADR-0033](../../SPEC/decisions/ADR-0033-service-readiness-and-failure-containment.md); implementation is not claimed.
- **Scope:** Identity & Profile Service, Session Manager, Authentication Service and trusted system shell.
- **Evidence boundary:** Design and static consistency only. No service binary, systemd unit, watchdog, health endpoint or runtime test is claimed.
- **Gate:** G0 BLOCKED; ADR-0031 PROPOSED; P0 NOT STARTED.

## 1. Purpose and design rule

This contract defines when the four security-critical owner-session principals may claim readiness, how dependency loss affects admission, and how startup, restart and shutdown preserve security and durability. The other logical services in SPEC/10 are defined in the [24-service readiness matrix](service-readiness-matrix.md). This contract complements the process-isolation model and private Session/Auth D-Bus contract.

A process being alive, a systemd unit being active, or a health endpoint responding is **not** sufficient evidence that the service can safely perform its operations. Readiness is capability-specific and depends on live authorities and owned state. Health is observational; it is never an authorization token.

The machine-readable source of truth is [service-lifecycle-readiness-contract.json](service-lifecycle-readiness-contract.json).

## 2. Lifecycle states

| State | Meaning |
|---|---|
| STOPPED | No live process; no readiness claim. |
| STARTING | Process initialization; no client operation admitted. |
| NOT_READY | Process exists but mandatory dependencies or owned-state checks are incomplete. |
| READY | All mandatory prerequisites for declared capabilities are satisfied. |
| DEGRADED | Mandatory safety remains intact, but one or more explicitly non-critical capabilities are unavailable. |
| QUIESCING | New work admission is closed; accepted work is draining or being safely cancelled. |
| STOPPING | Final shutdown after drain and durability conditions. |
| FAILED | The service cannot safely serve operations; readiness is withdrawn. |

Only transitions listed in the JSON contract are permitted. A restart creates a new process incarnation and begins from STARTING; it does not inherit READY or an old authorization snapshot.

## 3. Readiness by service

**Identity & Profile Service** requires the system bus, fresh Session Manager binding authority, fresh Authentication state, and a usable owner-profile store/commit path. Its profile methods independently recheck authorization and storage readiness. A READY health observation does not authorize Get/Set/Reset.

**Session Manager** requires the bus, an initialized session/binding registry and reachable Authentication lock authority. If it cannot prove the current bus incarnation or authoritative lock state, it must not issue bindings or complete a lock using stale state.

**Authentication Service** initializes conservatively to locked/unavailable. It requires the enabled credential-verification path and Key Broker/protected-key prerequisites before it can complete an AFU transition. An ambiguous backend state cannot be represented as UNLOCKED.

**Trusted shell** requires an interactive compositor/input session and Session Manager lifecycle integration. It may render a limited/recovery UI while profile APIs remain unavailable. It is never the authorization authority.

## 4. Dependency and degraded-state policy

The dependency graph is a readiness contract, not a mandate for cyclic systemd Requires/After edges. Security authorities start independently after foundational transport availability; each checks peers at operation time. Optional dependency loss may yield DEGRADED only when no security, privacy or data-integrity invariant is weakened.

On mandatory dependency loss, withdraw the affected capability and close sensitive admission before accepting further operations. Cached health is advisory. A stale observation means UNKNOWN and requires a fresh authority decision. Recovery re-establishes bus ownership and service incarnation, validates owned state and obtains fresh peer state before reopening only the capabilities whose prerequisites pass.

## 5. Deadlines, cancellation and retries

Private synchronous exchanges use absolute CLOCK_MONOTONIC deadlines. Numeric budgets remain OPEN until the target profile and worst-case behavior are measured under SPEC/29. Deadline expiry is a typed timeout/unavailable outcome; it never means that a drain, commit or lock completed.

Retry requires a fresh deadline and fresh authority evaluation. Mutations retain their idempotency and expected-revision rules. Cancellation is explicit and cooperative. If a caller times out after a durable commit may have started, it reconciles by reading authoritative state; it must not assume rollback or blindly replay a mutation.

## 6. Graceful shutdown and lock barrier

Shutdown enters QUIESCING and atomically closes admission. Identity & Profile shutdown during interactive lock MUST preserve the canonical Begin → Drain → current-owner validation → Complete sequence in [internal-session-auth-wire-contract.md](internal-session-auth-wire-contract.md). DRAINED is valid only for the exact Identity process incarnation and only after all commit/disclosure workers have settled or terminated.

For ordinary shutdown, accepted work is completed or explicitly cancelled with a typed result. Owned persistent state is flushed/closed only after transactions settle. If the drain deadline expires, the service remains fail-closed/QUIESCING or enters FAILED; timeout or process disappearance is never converted into a successful drain.

## 7. Restart, backoff and watchdog

systemd may supervise process restart, but service readiness and safe recovery remain service-contract responsibilities. Restart/backoff must be bounded; exact values are OPEN pending target measurements. Restart storms must not create a hot loop or duplicate sessions.

Every restart receives a new service_instance_id. Old session references, binding generations, drain acknowledgements, health observations and authorization snapshots are invalid. Recovery starts conservatively and revalidates dependencies and owned state before READY.

A watchdog must observe meaningful progress, not merely a heartbeat thread. It must not ping while the event loop or critical worker is permanently wedged, and it cannot bypass quiescing, transaction durability or the lock barrier. Watchdog interval and restart limits remain OPEN until the pinned platform and worst-case operations are known.

## 8. Health and diagnostics

Use the common health/diagnostics architecture in SPEC/27; do not add an ad-hoc health method to the profile-preference API. Health is versioned, access-controlled and observational. It exposes stable reason codes and minimized dependency state, never credentials, keys, owner identifiers, profile values or user payloads. Metrics/logging/diagnostics failure must not block critical operations.

## 9. Planned runtime verification

The JSON contract lists TC-LIFE-001..014. They cover dependency loss, readiness truthfulness, degraded capabilities, stale health, startup permutations, deadline semantics, lock-safe shutdown, transaction settlement, restart invalidation, restart storms, watchdog progress, diagnostics failure and conservative Authentication behavior.

These scenarios are **planned, not implemented or executed**. Static tests can verify consistency of this written contract only.

## 10. Relationship to the full logical-service matrix

The four profiles in this document define the security-critical Identity & Profile, Session Manager, Authentication and trusted-shell lifecycle. The full set of 24 SPEC/10 logical services is governed by [service-readiness-matrix.json](service-readiness-matrix.json) and [service-readiness-matrix.md](service-readiness-matrix.md). Optional hardware and portal providers may degrade their own capabilities without making unrelated services unready.

## 11. Open decisions

- Numeric readiness, dependency, shutdown and watchdog deadlines.
- Exact systemd unit types, dependency edges, watchdog configuration and restart limits on the pinned Yocto release.
- Exact health transport/API and access policy from SPEC/27.
- Per-service optional capability taxonomy and user-visible degraded behavior.
- Per-store crash recovery and durability details.
- Runtime harness and target-device evidence.

## 12. References

- [Service process isolation](service-process-isolation.md)
- [Private Session/Auth wire contract](internal-session-auth-wire-contract.md)
- [System Services Architecture](../../SPEC/10-system-services-architecture.md)
- [Reliability](../../SPEC/28-system-reliability-fault-tolerance-and-recovery-engineering.md)
- [Performance and Resource Budgets](../../SPEC/29-performance-responsiveness-and-resource-budget-architecture.md)
- [Storage and Data Integrity](../../SPEC/30-storage-persistence-and-data-integrity-architecture.md)
