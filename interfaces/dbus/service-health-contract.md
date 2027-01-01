# TALKEN common service health interface

- **Status:** ACCEPTED architecture contract under ADR-0033.
- **Object path:** `/org/talken/Health1/Service`.
- **Interface:** `org.talken.Health1.Service`.
- **Canonical XML:** [org.talken.Health1.Service.xml](org.talken.Health1.Service.xml).
- **Normative service matrix:** [service-readiness-matrix.json](service-readiness-matrix.json) and [service-readiness-matrix.md](service-readiness-matrix.md).

## Scope and authorization

The interface is read-only and observational. Each service remains the authority for its own lifecycle and capability state. Diagnostics queries and aggregates status; a trusted system UI may display a minimized summary. The interface is system-bus-only and D-Bus policy, SELinux and receiver-side checks restrict access to Diagnostics and explicitly approved system roles. Installable applications MUST NOT query this interface or use it to infer permission. A health record is observational and is never an authorization token or permission grant. Every protected operation MUST independently authorize its live caller and operation with the owning service.

The health interface MUST NOT become a dependency for completing authentication, telephony, safety, storage, update, recovery or ordinary service operations. A failure of Diagnostics or a health observer cannot block the service being observed.

## Method and signal

`GetStatus` and `StatusChanged` use the same record:

| Field | Type | Semantics |
|---|---|---|
| lifecycle_state | `s` | Service lifecycle status from the stable taxonomy below. |
| service_instance_id | `s` | Opaque, random ID unique to this process incarnation; not a device or owner identifier. |
| generation | `t` | Monotonic 64-bit sequence within this process incarnation; reset only with a new instance ID. Not an authorization token. |
| observed_monotonic_usec | `t` | Observation time from `CLOCK_MONOTONIC` in microseconds. |
| capability_states | `a(ss)` | Bounded pairs of stable capability ID and capability state. |
| dependency_states | `a(ss)` | Bounded pairs of stable dependency ID and observed dependency state. |
| reason_code | `s` | Stable, low-cardinality reason code; no free-form message or payload. |

`StatusChanged` is emitted only when lifecycle, capability, dependency or reason-code state changes. It is event-driven; it MUST NOT be used as a high-frequency heartbeat or permanent polling channel. The initial state is available from `GetStatus`.

The object path and interface include the major version from the first release. Backwards-incompatible changes require a new interface and object-path major version. Compatible additions may be introduced without changing existing semantics.

## State values

Lifecycle states:
- `STARTING`: process initialization; no client operation is admitted.
- `NOT_READY`: mandatory base prerequisite or owned-state check is incomplete.
- `READY`: the declared base service contract is usable.
- `DEGRADED`: base safety is intact; one or more non-mandatory capabilities are unavailable.
- `QUIESCING`: admission is closed; accepted work is draining or safely cancelling.
- `STOPPING`: final shutdown after transaction/durability conditions.
- `FAILED`: a live service has withdrawn readiness and cannot safely serve its declared contract.

`STOPPED` and `UNKNOWN` are observer/supervisor outcomes rather than claims from a live service: STOPPED means the process is known absent; UNKNOWN means no fresh, trustworthy observation exists. A dead process cannot publish FAILED.

Capability states: `READY`, `DEGRADED`, `UNAVAILABLE`, `NOT_CONFIGURED`, `UNKNOWN`.

Dependency states: `READY`, `DEGRADED`, `UNAVAILABLE`, `STALE`, `UNKNOWN`.

NOT_CONFIGURED means a product capability is intentionally excluded by the active configuration. UNAVAILABLE means a selected capability cannot currently be used. Neither state is evidence that a different service should crash or restart.

## Freshness, incarnation and reconciliation

The observer treats status as stale after the applicable policy-defined freshness interval. No universal interval is selected here. Stale data becomes UNKNOWN and MUST NOT be treated as healthy or used to authorize work.

After process restart:
1. the service generates a new service_instance_id;
2. generation starts a new process-local sequence;
3. prior references, D-Bus sender identities, in-flight authorizations and cached capability assumptions are invalid;
4. clients reconnect and obtain authoritative state again.

A generation is comparable only when the service_instance_id is unchanged. Monotonic timestamps are comparable only within the same running system boot; they are not wall-clock timestamps.

## Privacy and bounded records

Allowed fields are limited to service/capability/dependency IDs, enumerated states, instance ID, generation, monotonic observation time and stable reason code. The interface MUST NOT include owner IDs, profile values, credentials, key material, phone numbers, contact/message contents, precise location, IMEI/IMSI/ICCID, arbitrary paths, raw kernel messages or exception text.

The list of capabilities/dependencies and reason-code vocabulary is bounded by the canonical service matrix and implementation registry. Initial reason codes are NONE, BASE_DEPENDENCY_UNAVAILABLE, CAPABILITY_PROVIDER_UNAVAILABLE, CAPABILITY_NOT_CONFIGURED, AUTHORITY_STATE_STALE, OWNED_STATE_UNAVAILABLE, OWNED_STATE_INTEGRITY_FAILED, RESOURCE_LIMITED, QUIESCING, RESTART_RECOVERY and DIAGNOSTICS_DEGRADED. New IDs require review and must not include request IDs, user IDs or other high-cardinality labels.

## Error semantics

- `org.talken.Health1.Error.NotAuthorized`: caller is not an approved observer.
- `org.talken.Health1.Error.StatusUnavailable`: the service cannot construct a trustworthy status record.
- `org.talken.Health1.Error.UnsupportedVersion`: caller requested an unsupported major interface.

D-Bus introspection XML does not encode method error declarations; this companion contract is normative for the error names and access semantics. An observer timeout, unavailable bus name or absent process is represented as UNKNOWN/STOPPED by the observer, not as a successful health response.
