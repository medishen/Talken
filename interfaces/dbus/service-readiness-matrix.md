# TALKEN logical service readiness and failure-containment matrix

- **Status:** ACCEPTED architecture baseline under [ADR-0033](../../SPEC/decisions/ADR-0033-service-readiness-and-failure-containment.md).
- **Canonical machine-readable source:** [service-readiness-matrix.json](service-readiness-matrix.json).
- **Service ownership source:** [SPEC/10 — System Services Architecture](../../SPEC/10-system-services-architecture.md).
- **Health interface:** [org.talken.Health1.Service](org.talken.Health1.Service.xml).
- **Evidence boundary:** architecture contract and static consistency only. No service implementation, systemd unit, SELinux runtime policy, fault-injection result or target measurement is claimed.
- **Gate:** G0 remains BLOCKED; ADR-0031 remains PROPOSED; P0 remains NOT STARTED.

## 1. Governing rule

A logical service has an authoritative owner and a readiness contract, but not every logical service requires a separate process. Process boundaries are decided separately under SPEC/10 and Issue #50. Readiness is capability-aware: a camera provider being absent must not make the Telephony Service or Authentication Service unready.

A service may report READY when its declared base contract is usable while one or more optional capabilities are unavailable. In that case it reports DEGRADED and identifies those capability states. Each operation still performs its own live authorization, dependency, provider and owned-state checks. A health record is never an authorization token or a substitute for the direct service response.

## 2. Lifecycle and capability states

| State | Meaning |
|---|---|
| STOPPED | Supervisor observes no process; the service itself cannot publish this state. |
| STARTING | Process initialization; no client operation is admitted. |
| NOT_READY | A mandatory base prerequisite or owned-state check is incomplete. |
| READY | The declared base contract is usable. |
| DEGRADED | Base safety is intact, but one or more non-mandatory capabilities are unavailable. |
| QUIESCING | New work admission is closed; accepted work is settling or being safely cancelled. |
| STOPPING | Final shutdown after transaction/durability conditions. |
| FAILED | A live service has withdrawn readiness because it cannot safely serve its contract. |
| UNKNOWN | Observer has no fresh, trustworthy status. It is not interpreted as READY. |

Capability states are READY, DEGRADED, UNAVAILABLE, NOT_CONFIGURED or UNKNOWN. Dependency states are READY, DEGRADED, UNAVAILABLE, STALE or UNKNOWN. NOT_CONFIGURED means the product configuration intentionally does not include the capability; UNAVAILABLE means a selected capability cannot currently be used.

The canonical JSON also defines the allowed lifecycle transitions and a closed reason-code registry (`NONE`, `BASE_DEPENDENCY_UNAVAILABLE`, `CAPABILITY_PROVIDER_UNAVAILABLE`, `CAPABILITY_NOT_CONFIGURED`, `AUTHORITY_STATE_STALE`, `OWNED_STATE_UNAVAILABLE`, `OWNED_STATE_INTEGRITY_FAILED`, `RESOURCE_LIMITED`, `QUIESCING`, `RESTART_RECOVERY`, `DIAGNOSTICS_DEGRADED`). New reason codes require review; arbitrary text is not a status reason.

## 3. Logical service matrix

The following table is a summary. The JSON file is canonical and includes capability-specific dependencies, safe failure behavior and non-cascade rules for all 25 logical services.

| Service ID | Logical service | Criticality | Base readiness prerequisites | Capabilities whose readiness is checked per operation |
|---|---|---|---|---|
| `identity-profile` | Identity & Profile Service | security-critical | system D-Bus name and receiver policy established; owned profile store opened and integrity/read-only/full state checked; Session Manager and Authentication private endpoints registered; fresh state is obtained per protected call | `profile-preferences`, `owner-profile-lifecycle` |
| `authentication` | Authentication Service | security-critical | system D-Bus identity established; configured credential-verification backend initialized; initial state is conservatively BFU/LOCKED or unavailable | `credential-verification`, `ce-key-activation`, `interactive-unlock` |
| `key-broker` | Key Broker | security-critical | system D-Bus identity established; key inventory and policy initialized; selected provider identity and integrity state known | `device-key-operations`, `owner-ce-key-activation`, `key-revocation` |
| `permission-portal-broker` | Permission & Portal Broker | security-critical | system D-Bus identity established; application identity/publisher registry available; SELinux and D-Bus policy state loaded | `capability-authorization`, `grant-revocation` |
| `power-manager` | Power Manager | core | system D-Bus identity established; supported kernel power interfaces discovered; power policy state initialized | `profile-policy`, `system-suspend`, `battery-telemetry` |
| `application-lifecycle` | Application Lifecycle Manager | core | system D-Bus identity established; application runtime integration discovered; cgroup/resource-control interface available or explicitly marked unsupported | `app-launch`, `background-policy` |
| `notification` | Notification Service | core | system D-Bus identity established; notification state store available | `notification-submit`, `lockscreen-presentation` |
| `alarm-service` | Alarm Service | core | system D-Bus identity and receiver policy; minimal DE alarm store; authoritative clock/time-zone state | `alarm-management`, `preunlock-alarm-trigger`, `alarm-presentation` |
| `update-recovery` | Update & Recovery Manager | security-critical | system D-Bus identity established; boot/slot metadata can be read and validated; update trust configuration loaded | `update-install`, `recovery` |
| `device-configuration` | Device Configuration Service | core | system D-Bus identity established; device-configuration store validated | `device-settings` |
| `diagnostics` | Diagnostics Service | supporting | system D-Bus identity established; local event/health ingestion initialized | `health-aggregation`, `diagnostic-export` |
| `connectivity` | Connectivity Service | core | system D-Bus identity established; NetworkManager API reachable or explicitly marked absent | `network-policy`, `radio-network` |
| `telephony` | Telephony Service | core | system D-Bus identity established; ModemManager or approved modem adapter state known | `cellular-registration`, `voice-calls`, `emergency-call-path` |
| `messaging` | Messaging Service | core | system D-Bus identity established; message store integrity and access state known | `message-store`, `send-receive` |
| `contacts` | Contacts Service | core | system D-Bus identity established; contacts store integrity/read-write state known | `owner-contacts`, `brokered-contact-selection` |
| `call-history` | Call History Service | core | system D-Bus identity established; call-history store state known | `history-read-write`, `event-ingestion` |
| `audio-policy` | Audio Policy Service | core | system D-Bus identity established; PipeWire/WirePlumber policy endpoint reachable or explicitly absent | `media-audio`, `call-audio` |
| `camera` | Camera Service | optional | system D-Bus identity established; camera provider inventory completed | `camera-capture` |
| `location` | Location Service | optional | system D-Bus identity established; provider inventory and permission boundary initialized | `gnss-location`, `network-location` |
| `sensor` | Sensor Service | optional | system D-Bus identity established; IIO/input provider inventory initialized | `sensor-streams` |
| `document-storage-broker` | Document & Storage Broker | core | system D-Bus identity established; Permission Broker reachable; storage mount and ownership state known | `document-picker`, `owner-document-access` |
| `media-library` | Media Library Service | optional | system D-Bus identity established; index store and data ownership initialized | `media-index`, `media-selection` |
| `session-manager` | Session Manager | security-critical | system D-Bus name and instance identity established; session registry and generation state initialized | `interactive-session`, `lock-barrier` |
| `portal-frontend` | Portal Frontend | core | session D-Bus endpoint available; Permission & Portal Broker reachable; application caller identity can be resolved | `file-portal`, `camera-portal`, `location-sensor-portals` |
| `application-catalog` | Application Catalog/Manager | optional | Flatpak integration initialized; local installed-app state readable; publisher/repository trust configuration loaded | `installed-app-management`, `remote-install-update` |

Settings UI/API is a client facade, not an authoritative service: it routes to Device Configuration Service or the relevant domain owner and publishes no independent readiness authority. The trusted shell is an interactive client covered by the critical-session lifecycle contract.

## 4. Systemd and process lifecycle

- A running process, acquired D-Bus name or systemd active state is not sufficient proof that all operations are ready.
- Long-running services SHOULD use `Type=notify` when the implementation supports `sd_notify`. `READY=1` means the service's declared base startup has completed; it does not mean every optional device capability works.
- `Type=dbus` proves bus-name acquisition only; it is not proof of owned-storage, peer-authority or capability readiness. `Type=exec` proves exec only.
- `Restart=on-failure` is the default candidate for recoverable long-running daemons. Start-rate limits MUST bound restart loops. Exact limits and per-service exceptions are left to the pinned Yocto/systemd profile and measured recovery behavior.
- A watchdog is enabled only when a service can signal meaningful progress. A separate heartbeat thread MUST NOT keep a wedged event loop or critical worker alive.
- Runtime dependency checks do not automatically become systemd `Requires=` edges. Avoid hard dependency cycles among security authorities. Use unit ordering for foundational transport/startup only; validate peers at operation time.

## 5. Health interface and privacy

Each system service exposes the read-only versioned [Health1 interface](org.talken.Health1.Service.xml) to Diagnostics and explicitly trusted system UI/supervisor roles on the system bus. Installable applications do not receive this interface. The record identifies lifecycle state, an ephemeral process-incarnation ID, monotonic generation/time, bounded capability/dependency states and a stable reason code.

No health field may contain owner identifiers, profile values, credentials, keys, contact/message content, precise location, phone numbers, IMEI/IMSI/ICCID or arbitrary free-form diagnostic strings. Health is observational and low-cardinality. Diagnostics aggregation is a presentation layer and does not own service health, security policy, data or hardware telemetry.

A process that has disappeared cannot authoritatively publish FAILED. Diagnostics uses the supervisor observation and labels missing/stale status as STOPPED or UNKNOWN. It must not infer health from the absence of errors.

## 6. Failure-containment rules

- **Camera, sensor or location provider loss:** mark only the affected provider/capability unavailable; do not stop Telephony, Authentication or Recovery.
- **Audio backend loss:** mark affected media/call audio routes degraded; keep Telephony call control distinct from audio-path status.
- **Modem/network loss:** mark cellular/network capabilities unavailable; keep local setup, owner authentication, local data and authenticated recovery available.
- **Portal backend loss:** fail closed for that portal capability; other portal backends remain independent. Never fall back to direct filesystem, device-node or system-bus access.
- **Key Broker/provider loss:** do not activate CE keys, do not report AFU owner-data availability and do not downgrade to software-only production protection.
- **Owner-store full/read-only/corrupt:** return typed failures, preserve last committed data, never format/recreate automatically and do not transfer data ownership.
- **Diagnostics/journal/exporter loss:** bounded drop/volatile behavior; core operations continue and exporters do not retry in an unbounded high-power loop.
- **System-bus restart:** invalidate all unique sender names, service-incarnation references and in-flight authorization; reconnect and rebuild state before reopening protected capabilities.

## 7. Retry, idempotency and shutdown

Only classified transient failures may retry, using bounded exponential backoff with jitter and supervisor start-rate limits. Authorization failures, invalid requests, corrupt/ambiguous authoritative state, integrity failures and unsupported hardware are not hot-loop retry candidates.

A timeout after a mutation may have crossed its commit point does not imply rollback. The client reconciles through operation identity, expected revision or an authoritative read; it does not blindly repeat the mutation.

Shutdown enters QUIESCING and atomically closes admission. Accepted work must complete or be explicitly cancelled with a typed result. Persistent state is flushed/closed only after transactions settle. The Identity & Profile interactive lock path retains the existing Begin → Drain → current-owner validation → Complete barrier. A deadline expiry, process disappearance or watchdog event is never synthesized into a successful drain.

## 8. Verification and deferred evidence

The JSON contains TC-SVC-001..015 as **planned** runtime scenarios. They are not implemented or executed by this document. Runtime fault injection and restart evidence remain in Issue #146; process identity, systemd and SELinux validation remain in #50 and the gated P0 work; workload/resource/idle-power measurements remain in #153 and hardware power qualification. No numeric startup, recovery, watchdog, latency or resource budgets are invented before target measurement.
