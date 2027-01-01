# TALKEN Power Manager — D-Bus and policy contract

- **Status:** Proposed interface contract under accepted ADR-0003.
- **System-bus name:** `org.talken.Power1`
- **Object path:** `/org/talken/Power1/Manager`
- **Interface:** `org.talken.Power1.Manager`
- **Major version:** 1
- **Canonical XML:** [org.talken.Power1.Manager.xml](org.talken.Power1.Manager.xml)
- **Normative architecture:** [SPEC/06](../../SPEC/06-power-architecture.md), [SPEC/10](../../SPEC/10-system-services-architecture.md), [ADR-0003](../../SPEC/decisions/ADR-0003-power-architecture.md)

This is an internal system-service interface, not an application API. It describes policy requests and observations; it does not expose PMIC registers, kernel device nodes, sysfs write paths, or raw hardware controls.

## State and profile values

The `GetState` reply and `StateChanged` signal use these base-state values:

| Value | Meaning |
|---|---|
| `BOOT_RECOVERY` | Boot, update, recovery or repair-controlled environment |
| `ACTIVE` | Main interactive/foreground operation |
| `INTERACTIVE_IDLE` | UI ready with reduced activity |
| `SCREEN_OFF_CONNECTED_IDLE` | Display off while explicitly required services remain available |
| `SYSTEM_SUSPEND` | Platform/kernel has entered the supported system suspend state |
| `CRITICAL_SHUTDOWN` | Controlled shutdown due to critical reserve or a safety event |

The `overlays` array contains zero or more of `CHARGING`, `LOW_BATTERY` and `THERMAL_LIMITED`. An overlay is not a base-state transition. It is invalid to report `SYSTEM_SUSPEND` merely because a suspend request was accepted; the platform must report that suspend actually occurred.

The user preference accepts only `NORMAL` or `LOW_POWER`. `THERMAL_PROTECTION` is automatic, cannot be selected by the user, and overrides either preference. The effective profile returned by `SetUserPowerProfile` may therefore be `THERMAL_PROTECTION` even when the stored user preference is different.

## Methods and signals

| Member | Signature | Allowed caller class | Semantics |
|---|---|---|---|
| `GetState` | `() -> (s state, s profile, as overlays, t generation)` | Trusted shell, Session Manager and allowlisted system services | Returns current authoritative state and monotonically increasing transition generation. |
| `SetUserPowerProfile` | `(s profile) -> (s effective_profile, t generation)` | Trusted system shell with verified interactive owner authorization | Accepts only `NORMAL` or `LOW_POWER`; does not disable thermal or battery safety policy. |
| `AcquireSuspendInhibitor` | `(s reason_code, u requested_duration_ms) -> (s token, u granted_duration_ms)` | Allowlisted trusted system services | Requests a bounded suspend-inhibitor lease; the manager caps duration according to caller/reason policy. |
| `ReleaseSuspendInhibitor` | `(s token) -> ()` | The same D-Bus sender that acquired the token | Releases the caller's lease. Tokens are not transferable. |
| `RequestSuspend` | `(s reason_code) -> (t generation)` | Session Manager or trusted system shell | Requests a policy transition. The Power Manager independently checks every guard and may reject it. |
| `StateChanged` | `(s state, s profile, as overlays, t generation)` | Subscribers authorized by system-bus policy and receiver checks | Announces non-sensitive policy state only; no owner identity, precise battery telemetry or application data. |

`generation` is a monotonically increasing service-local transition sequence. It is useful for rejecting stale observations; it is not a security token and MUST NOT be used as authorization.

## Caller identity and authorization

The service MUST derive the caller from the actual unique D-Bus sender and bus-supplied peer credentials. It then checks the sender against explicit D-Bus system-bus policy, SELinux policy and a receiver-side allowlist. A successful bus connection alone is insufficient.

- The shell may change the owner preference only when its caller is bound to a valid interactive owner session and the Authentication Service reports the required unlocked state.
- Only allowlisted system services may acquire suspend inhibitors. The caller may not submit a claimed service name, UID, PID, owner ID, session ID, or privilege Boolean as identity evidence.
- An inhibitor token is bound to the unique D-Bus sender and the validated caller process context. A different sender cannot release or reuse it.
- Installable applications MUST NOT call this interface. App-originated background needs are mediated by the Application Lifecycle / Portal policy and are aggregated by trusted services.
- No caller may request a raw PMIC register write, kernel device-node access, or arbitrary wake source.

Concrete Unix account names, SELinux type names, systemd unit identities and D-Bus policy files remain platform implementation outputs. They are not guessed here.

## Inhibitor lease policy

A lease includes the validated sender, a registered reason code, a monotonic issue time and a monotonic expiry. The service caps the requested duration according to an implementation-owned per-caller/per-reason maximum and returns the granted duration. Numeric caps remain open until workload and platform measurements are reviewed.

Registered reason-code families are:
- `active-call` and `active-audio`: continuity constraints from Telephony and Audio Policy.
- `alarm-transition`: a bounded alarm state transition.
- `storage-commit`: a critical persistence commit that cannot be safely interrupted.
- `update-recovery`: an authenticated update or recovery transaction.
- `owner-interaction`: a bounded interactive transition.
- `foreground-operation`: a declared operation that cannot safely pause.

Reason codes do not confer authority by themselves. The caller must be authorized for that reason class and the service must independently validate current system state. No arbitrary reason strings, indefinite leases, or caller-selected expiry timestamps are accepted. On D-Bus disconnect, expiry or explicit release, the lease is removed. A service restart invalidates all previous tokens; services must re-register still-valid constraints after the manager has reconciled critical participant state.

## Suspend guard and arbitration

Suspend is permitted only when:
1. The Power Manager and kernel/platform power interface are ready and state is known.
2. No authenticated update, recovery, provisioning, owner-data reset or critical commit is in a non-interruptible phase.
3. Critical participants have prepared or declared a supported continuity-preserving suspended mode.
4. No valid inhibitor remains.
5. Required wake sources are supported by the selected board/driver and have a declared purpose.
6. The selected suspend state is actually supported by the current platform configuration.

The manager evaluates live state from Telephony, Audio Policy, Alarm, Session, Storage, Update/Recovery and other relevant authoritative services. It does not infer active calls or operations from UI visibility. An active call/audio path is a suspend blocker only where the selected hardware cannot maintain the required continuity while the host is suspended.

Independent electrical/thermal protection always wins. Critical battery handling preserves explicitly critical functions only while safe and then enters controlled shutdown. Emergency communication and active critical telephony are prioritized while safe; integrity-critical update/recovery/storage operations are protected from interruption; owner interaction and foreground work outrank deferrable background work. Thermal Protection overrides both Normal and Low Power.

## Failure, restart and stable errors

The following error namespace is reserved for the version 1 interface:

| Error | Meaning |
|---|---|
| `org.talken.Power1.Error.NotAuthorized` | Sender is not authorized for this method/reason class |
| `org.talken.Power1.Error.InvalidProfile` | Profile is not an allowed user preference |
| `org.talken.Power1.Error.InhibitorDenied` | Inhibitor request fails policy or caller/reason validation |
| `org.talken.Power1.Error.UnknownToken` | Token is unknown, expired or belongs to another sender |
| `org.talken.Power1.Error.SuspendRejected` | A suspend guard or participant rejected the request |
| `org.talken.Power1.Error.ServiceNotReady` | Power Manager or a required dependency is not ready |
| `org.talken.Power1.Error.TransitionFailed` | A supported transition failed; current state is reported separately |
| `org.talken.Power1.Error.Unsupported` | Requested platform behavior is unsupported by the current configuration |

Failure handling is normative:

- Prepare/suspend rejection returns to or remains in `SCREEN_OFF_CONNECTED_IDLE`, cleans temporary preparation, records a bounded reason and retries only under bounded backoff.
- A failed resume enters the platform-defined authenticated recovery/watchdog path; it is never reported as a successful resume.
- A Power Manager restart begins not-ready. It rediscovers authoritative state and critical participant operations before allowing suspend. Previous inhibitor tokens are invalid and active clients must re-register.
- Unknown, stale or contradictory critical-service state denies new suspend requests.
- Independent battery/thermal protection remains effective even if the service is unavailable.

No numerical timeout, wake-latency, battery threshold, thermal limit or retry count is selected by this contract.

## Verification boundary

The static checks in `tests/test_dbus_contracts.py` validate XML structure, method signatures and these written invariants. They do **not** validate a running Power Manager, runtime D-Bus policy, SELinux enforcement, suspend/resume, inhibitor behavior under process failure, a candidate board's wake sources, battery safety or energy measurements.

Runtime fault-injection belongs to Issues #54 and #146. Candidate-board suspend/resume, wake and power claims belong to platform qualification and require exact board/firmware identity and retained evidence. See [SPEC/26](../../SPEC/26-testing-strategy-quality-assurance-and-verification-engineering.md) and [SPEC/31](../../SPEC/31-hardware-software-platform-integration-readiness.md).
