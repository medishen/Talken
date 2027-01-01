# 27 — Observability, Diagnostics, Logging and Crash Reporting

> **Status:** Draft
> **Architecture decision:** ADR-0024 — PROPOSED
> **Scope:** Operational logs, health/readiness, metrics, distributed tracing, profiling, crash handling, kernel diagnostics, diagnostic bundles, privacy and support workflows
> **Implementation maturity:** Architecture and requirements documented. No TALKEN product image, observability pipeline, diagnostic exporter, crash-reporting service or target-device behavior has been implemented or validated.

## 1. Purpose

This document defines how TALKEN understands, records and explains its runtime behavior.

The product must be diagnosable when services fail, the device becomes slow, memory or storage pressure rises, radios repeatedly reconnect, suspend/resume behaves incorrectly, a system update fails, or a hardware provider disappears. The system must provide enough reliable evidence to find causes without turning the phone into a permanent high-volume monitoring appliance or collecting the owner's private content.

TALKEN observability is therefore **local-first, bounded, privacy-preserving, power-aware and failure-tolerant**. The device must remain useful offline. Remote telemetry is not required for normal operation and is disabled by default.

## 2. Scope and inherited decisions

This architecture composes:

- ADR-0002 / SPEC/05: Linux, Yocto/OpenEmbedded, systemd and the embedded software baseline.
- ADR-0003 / SPEC/06: hierarchical power management and event-driven, low-wakeup operation.
- ADR-0004 / SPEC/07: least privilege, encrypted data, production debug lockdown, security logging and minimized diagnostics.
- ADR-0005 / SPEC/08: local-first owner identity, BFU/AFU, DE/CE separation and privacy of personal data.
- ADR-0007 / SPEC/10: domain-oriented services, authoritative service state, readiness, restart and degraded-mode contracts.
- Stage 21 / SPEC/21: privacy history and security-event boundaries.
- Stage 24 / SPEC/24: diagnostics during setup, recovery, repair, ownership transfer and retirement.
- Stage 25 / SPEC/25: build identity, release provenance and exact artifact/source attribution.
- Stage 26 / SPEC/26: test evidence, fault injection, hardware identity and release verification.

This document does not select a remote analytics provider, cloud logging service, permanent collector, log database, crash-upload service, tracing backend, eBPF framework or exact storage allocation.

## 3. Observability principles

1. **Local-first:** essential diagnosis and device health must work without network connectivity or a cloud account.
2. **Privacy by construction:** sensitive payloads are excluded at the source. Redaction after collection is an additional defense, not the primary control.
3. **Separate purposes:** operational logs, security events, owner-facing privacy history, metrics, traces, profiles and crash records have distinct schemas, access rules and retention.
4. **Bounded resource use:** every stream has limits for rate, size, CPU, memory, storage, retention and wakeups.
5. **Authoritative health:** a service must report health/readiness from its actual state and dependencies, not merely from a running process or a UI flag.
6. **Actionable signal:** collect information that can answer a defined diagnostic question. Avoid high-volume debug noise and indefinite raw event capture.
7. **Fail safely:** telemetry failure, log-storage exhaustion or exporter failure must not block telephony, authentication, emergency behavior, update/recovery or ordinary system operation.
8. **Versioned contracts:** event names, metric meanings, health states and diagnostic package formats need explicit versioning and stable semantics.
9. **Traceable releases:** diagnostic artifacts must identify the exact image, build, kernel, firmware and service versions needed for interpretation.
10. **Power-aware:** normal monitoring is event-driven and low-rate; expensive tracing, profiling and verbose logging are temporary diagnostic modes.
11. **No false certainty:** missing, dropped, rate-limited, redacted, unsynchronized or unavailable telemetry is represented as such. Absence of an event is not proof that an event did not occur.
12. **No hidden support channel:** observability does not create remote shell access, vendor backdoors, universal service credentials or undisclosed owner-data collection.

## 4. Signal taxonomy and data separation

TALKEN MUST distinguish the following signal classes. They may share low-level transport or storage mechanisms only when access, purpose, retention and schema remain separated.

| Signal class | Purpose | Default access |
|---|---|---|
| Operational logs | Explain system/service events, errors and lifecycle transitions | Privileged system services; limited owner-facing summaries |
| Security events | Record security-relevant state and enforcement outcomes | Restricted security authority; selected summaries for owner |
| Privacy access history | Show owner-visible app access to sensitive resources | Owner-facing privacy surfaces with separate policy |
| Metrics | Quantify resource use, operation rates, latency and system health | Local health/diagnostics services |
| Traces | Correlate a particular operation across service boundaries | Temporary, sampled and restricted |
| Profiles | Attribute CPU, allocation, I/O or scheduling cost | Development or explicit diagnostic mode |
| Crash records | Record process/kernel crash metadata and safe stack information | Restricted diagnostics service |
| Core dumps / memory snapshots | Capture raw process or system memory for deep debugging | Disabled by default in production; exceptional controlled workflow |
| Diagnostic bundles | Owner-authorized, minimized package of selected evidence | Owner or explicitly authorized service workflow |
| Product analytics | Optional aggregate product-improvement data | Off by default; explicit owner choice and separate purpose |

### 4.1 Operational logs are not security audit records

Operational logs answer questions such as "why did the Connectivity Service restart?" or "why was the sensor provider unavailable?"

Security events answer questions such as "was an unauthorized key request denied?" or "did verified boot enter a degraded state?"

Security events have stronger integrity, access and retention requirements and must not be lost merely because verbose operational logging is rate-limited. Conversely, operational logs must not be used as a substitute for an authoritative security audit record.

### 4.2 Privacy access history is separate

Stage 21 owns owner-facing history of camera, microphone, location, clipboard and application permission activity. Its event authority remains with the Permission/Portal Broker and the relevant domain service.

The diagnostics pipeline MUST NOT duplicate resource payloads or turn privacy history into general-purpose logs. A diagnostic bundle may reference a privacy/security event identifier or a minimized status summary only where the owner explicitly includes it and the data policy permits it.

### 4.3 Product analytics is not required

No automatic upload of usage analytics, crash dumps, contact/message metadata, location samples, radio identifiers, app activity or owner content is enabled by this architecture. Any future analytics capability requires a distinct product decision, explicit consent model, purpose limitation, minimization, retention, withdrawal and regional/legal review.

## 5. Logical architecture and data flow

### 5.1 Components

The architecture defines these logical responsibilities:

1. **Signal producers:** kernel, systemd, system services, first-party apps and authorized platform providers.
2. **Local log transport:** systemd-journald is the initial system-log integration point, subject to target Yocto validation.
3. **Metrics and health providers:** services publish bounded counters, gauges, histograms and health/readiness state through local interfaces.
4. **Trace correlation:** instrumented service clients propagate operation/trace context only when tracing is enabled or sampled.
5. **Diagnostics Coordinator:** a logical authority for collecting selected evidence, applying export policy, producing bundles and tracking diagnostic operations.
6. **Crash Handler:** captures permitted crash metadata and invokes controlled stack/symbol processing.
7. **Owner diagnostics surface:** presents a comprehensible health summary, explains optional diagnostic export and obtains owner authorization.
8. **Restricted support interface:** exposes only approved diagnostics to authenticated repair/service roles; it does not grant owner-data access.
9. **Optional exporter:** a separately authorized path for owner-initiated transfer or a future opt-in remote diagnostics feature.

The Diagnostics Coordinator SHOULD be hosted in an existing trusted service process when lifecycle, security and resource boundaries align. This ADR does not mandate a new daemon for every signal class or a permanent OpenTelemetry Collector process on the phone.

### 5.2 Local-first data path

Normal device operation uses local bounded storage and in-memory aggregation. Signal producers do not block critical operations waiting for an exporter, collector or remote endpoint.

When storage is unavailable or full:
- Critical service operation continues.
- The system records bounded loss/drop counters where possible.
- Lower-priority logs and traces may be dropped according to policy.
- Security events follow their separate durable-event policy and report when durability could not be guaranteed.
- The owner-facing health state may report degraded diagnostics.
- The system MUST NOT fill the data partition or repeatedly wake the device attempting export.

### 5.3 OpenTelemetry compatibility

TALKEN SHOULD evaluate OpenTelemetry semantic conventions for consistent names and attributes across logs, metrics and traces. This is a semantic/interoperability direction, not a requirement to deploy the full OpenTelemetry SDK or Collector on every phone.

- Components may emit normalized internal events and expose adapters to an OpenTelemetry-compatible representation.
- Exporter and collector implementations remain optional and replaceable.
- The on-device baseline MUST remain small, bounded and locally useful without an exporter.
- OTel-compatible metadata must follow the same privacy, cardinality and retention rules as native TALKEN signals.
- High-cardinality values and sensitive attributes remain opt-in for specific diagnostic cases, not default metric dimensions.

## 6. Event and log contract

### 6.1 Structured log record

System operational logs SHOULD be structured and carry, where available:

- Event timestamp and monotonic timestamp.
- Boot identifier to separate events across reboots.
- Stable event code and schema version.
- Severity/priority.
- Subsystem, component and service identity.
- Service/image/build identifier where needed for interpretation.
- Process identity only where necessary and access-controlled.
- Operation/correlation ID when a multi-step action is involved.
- Trace/span identifier only when a trace context exists.
- State transition, result, error domain and stable error code.
- Data classification and redaction outcome where useful.

Text messages may accompany structured fields for human readability. Diagnostic logic MUST NOT parse free-form log text as the canonical machine interface.

### 6.2 Severity and event categories

Use a documented mapping compatible with the selected system logging backend, with categories such as:
- Emergency/critical: immediate system-level failure or safety-critical loss.
- Error: operation failed and requires diagnosis or recovery.
- Warning: abnormal condition or degraded capability.
- Notice: significant lifecycle or configuration transition.
- Informational: expected operational state change.
- Debug: detailed development-only or temporarily enabled diagnostic data.

Debug verbosity MUST be disabled or tightly bounded in production. Services MUST avoid logging repetitive success messages for high-frequency operations.

### 6.3 Stable event codes

Important events MUST have stable event identifiers independent of English prose, localized UI text, PID or memory address. Event schemas must specify field types, required/optional state, data classification and version compatibility.

Examples of event families:
- boot, update and recovery.
- service, dependency and health.
- power, thermal and storage.
- connectivity, telephony and audio.
- permission, security and identity.
- camera, sensor and location.
- setup, reset and lifecycle.

Names are illustrative; the final registry and namespace governance are OPEN.

### 6.4 Time and ordering

- Use monotonic time for durations and ordering within a boot where wall-clock correctness is uncertain.
- Include a boot ID in local events and operation correlation.
- Include wall-clock timestamps when available, with clock synchronization/uncertainty indicated.
- Do not infer cross-device or cross-boot ordering from unsynchronized wall time alone.
- Preserve relevant ordering when events are exported, and mark missing/late/dropped records.

## 7. Privacy and data classification

### 7.1 Prohibited default content

The following MUST NOT appear in operational logs, default metrics, default traces, crash summaries or ordinary diagnostic bundles:

- Passwords, PINs, passphrases, authentication tokens, session cookies, API credentials or secret keys.
- Raw cryptographic key material, protected-key handles where they disclose sensitive identity, or TEE/SE secrets.
- Message bodies, contact names, call contents, voicemail, photos, video, audio or user document contents.
- Clipboard contents or IME composition/candidate text.
- Precise location coordinates, raw GNSS measurements, location history or sensor streams containing personal activity.
- Biometric templates, biometric samples or authentication capture data.
- SIM/eSIM secrets, activation codes, PIN/PUK, IMSI, ICCID, EID or raw IMEI.
- Stable device/subscriber/network identifiers such as serial numbers, MAC/BSSID, cell identifiers or full subscriber identifiers.
- Full URLs with query strings, authorization headers, message payloads, user-entered search terms or arbitrary file contents.
- Raw application memory snapshots or kernel memory dumps.

A test-only or exceptional service workflow that needs a restricted identifier must define a separate schema, authorization, purpose, minimization and retention policy.

### 7.2 Source-side minimization

Sensitive data MUST be excluded before it reaches the general logging pipeline. Redaction at the collector/export stage is defense in depth; it cannot undo disclosure to local readers, journal storage, crash dumps or debug interfaces.

Services must log stable classifications and coarse outcomes instead of raw payloads. For example, report subscriber profile state as missing rather than logging the ICCID or activation code.

### 7.3 Identifiers and correlation

- Prefer boot-scoped or short-lived random correlation IDs.
- Do not place owner IDs, subscriber IDs, hardware serials, stable app-install IDs, package/publisher IDs, certificate IDs or pairwise remote subjects in default metrics.
- Do not use phone numbers, exact URLs, arbitrary paths or per-user/request identifiers as default metric labels.
- When a high-cardinality correlation ID is necessary for one trace, keep it in the restricted trace/event record and exclude it from aggregate metric dimensions.
- Do not reuse the same correlation identifier across unrelated user sessions, relying parties or export destinations without a documented need.
- An app/package reference retained in the protected local Privacy Dashboard for owner attribution is a separate data class; it MUST NOT be promoted to default operational logs, aggregate metrics, traces, crash records or diagnostic bundles.
- Stable app-install IDs, raw device/subscriber identifiers, certificate IDs and pairwise remote subjects MUST NOT be used as cross-service correlation dimensions.

### 7.4 BFU/AFU and lock behavior

Diagnostics MUST preserve the BFU/AFU model:
- Before first owner unlock after boot, no owner content or credential-encrypted diagnostic data is exposed.
- Boot-critical diagnostics before unlock are limited to a documented non-personal allowlist.
- Owner-specific diagnostic bundles and detailed logs requiring owner context are unavailable until authorized unlock.
- Locking the UI does not implicitly destroy all runtime state, but it does not grant additional diagnostic access.
- Notification previews and diagnostic UI must not reveal private content on the lock screen.

## 8. Journal storage, persistence and resource bounds

### 8.1 Journald integration

systemd-journald is the initial candidate for centralized system logs because systemd is part of the accepted platform. Its storage mode, namespace, rate limit, persistent/volatile behavior and size limits MUST be explicitly configured for TALKEN.

The implementation must define:
- Whether normal production logs are volatile, persistent or split by class.
- A dedicated writable storage location that does not modify the authenticated/read-only system image.
- Encryption and authorization for persistent diagnostic storage.
- System and runtime storage caps and minimum free-space reserve.
- Per-service rate limiting and dropped-message reporting.
- Rotation, retention and secure deletion expectations.
- Behavior during early boot, recovery, read-only filesystem, low battery and storage exhaustion.

The values for SystemMaxUse, SystemKeepFree, RuntimeMaxUse, rate limits and retention are OPEN until the target storage size and workload are known. systemd-journald supports storage modes, rate limits and size/free-space caps; the TALKEN profile must select and validate values rather than inheriting desktop defaults blindly.

### 8.2 Storage partition and filesystem constraints

The final storage layout is not selected. The implementation MUST ensure:
- Logs do not consume unbounded owner-data space.
- Logs do not grow the immutable/read-only root filesystem.
- Persistent diagnostics are encrypted and access-controlled.
- Volatile logs are bounded and their loss on power failure is understood.
- Critical data and recovery/update operations retain required free space.
- Log rotation and deletion do not create excessive flash wear.
- Diagnostic writes are batched/controlled to avoid waking storage unnecessarily.

### 8.3 Rate limits and flood behavior

Every producer must have bounded output. Per-service rate limits, duplicate suppression, backoff and counters for dropped messages SHOULD be used.

A noisy service must not suppress all diagnostics from unrelated services. High-volume debugging MUST use a temporary diagnostic profile with explicit duration, storage quota and owner/operator authorization. Returning to normal policy must be automatic on expiry, reboot or failure.

### 8.4 Persistent versus volatile policy

A minimal boot/system log may be kept persistently when the platform supports encrypted protected storage and the retention policy allows it. A volatile log may be preferable when persistent storage is not safely available or the event carries sensitive context.

There is no general requirement to retain every log across reboot. Retention follows signal purpose and severity, not the convenience of a single storage backend.

## 9. Metrics and health signals

### 9.1 Metric types

Use counters for cumulative events, gauges for current state, and histograms for distributions such as latency, queue depth or resource duration. Metric names, units and reset behavior must be documented.

Metric series SHOULD have low-cardinality dimensions: subsystem, service, operation class, result category, hardware capability class and bounded state enumerations. Do not label every series with request IDs, user identity, precise time or arbitrary strings.

### 9.2 Platform metrics

Where supported and justified, expose:
- CPU utilization and scheduler pressure.
- Memory usage, reclaim, OOM events and memory pressure.
- I/O pressure, queue latency and storage capacity/errors.
- Process/service restarts, readiness duration, failures and dependency state.
- File descriptor/thread/process resource use.
- Network connection state, reconnect counts and error categories.
- Update/recovery phase and outcome.
- Battery voltage/current/temperature/state-of-charge/state-of-health as valid hardware telemetry, with freshness and validity metadata.
- CPU/device frequency and thermal throttling state.
- Suspend entry/resume duration, wake source/count and residency where the platform supports it.
- Camera/audio/sensor/radio session counts and coarse operation latency where applicable.

Linux Pressure Stall Information (PSI) is a candidate source for CPU, memory and I/O pressure when enabled and supported by the selected kernel. PSI reports resource contention through /proc/pressure/; it is not itself a full performance monitor and does not replace workload measurements.

### 9.3 Service health contract

Every logical service MUST define a base-readiness contract and operation/capability-specific prerequisites. The canonical 24-service matrix is maintained in [service-readiness-matrix.json](../interfaces/dbus/service-readiness-matrix.json), with a human-readable summary in [service-readiness-matrix.md](../interfaces/dbus/service-readiness-matrix.md). It defines the service owner, criticality, base prerequisites, capability dependencies, fail-closed behavior and non-cascade boundary.

Service lifecycle state MUST distinguish STARTING, NOT_READY, READY, DEGRADED, QUIESCING, STOPPING and FAILED. STOPPED and UNKNOWN are supervisor/observer outcomes, not claims from a process that is absent. Capability state MUST distinguish READY, DEGRADED, UNAVAILABLE, NOT_CONFIGURED and UNKNOWN. A service may remain READY/DEGRADED while one optional provider is absent; that provider's capability is not READY.

The common read-only [org.talken.Health1.Service interface](../interfaces/dbus/org.talken.Health1.Service.xml) reports service instance identity, per-instance generation, monotonic observation time, bounded capability/dependency state and a stable reason code. Its access policy is restricted to Diagnostics and explicitly trusted system roles. It is observational, not an authorization token; each service revalidates live authority and prerequisites for every operation. Its fields MUST exclude credentials, keys, owner identifiers, profile values and user payloads.

Systemd process state and service readiness are separate. Long-running services SHOULD use `Type=notify` with `READY=1` when supported, and send it only after declared base prerequisites and owned-state checks have completed. `Type=dbus` confirms bus-name acquisition only; `Type=exec` confirms the binary was executed. None of these signals implies that all optional capabilities are available. Exact unit types and restart settings are implementation outputs for the pinned Yocto/systemd release.

Health changes are event-driven; status signals MUST NOT become a high-rate heartbeat. Stale observations are UNKNOWN and never imply success. A process restart creates a fresh service-instance ID and invalidates prior health, session bindings, drain acknowledgements and authorization caches. Diagnostics aggregates only; it does not own service state or gate service operation.

### 9.4 Health aggregation

A logical Device Health view MAY aggregate:
- Boot/system integrity state.
- Critical service readiness and capability degradation.
- Storage and memory pressure.
- Battery/thermal state.
- Update/recovery state.
- Diagnostics subsystem health and dropped-record counters.

The aggregator is a presentation/summary layer. It does not become the authoritative owner of service state, security enforcement, battery safety or hardware telemetry. Missing/stale status is shown as UNKNOWN rather than inferred as healthy. Failure of Diagnostics or the health interface MUST NOT block service operation.


### 9.5 Event-driven resource awareness

Use kernel/service events and low-frequency bounded sampling where possible. Avoid constant high-resolution polling, especially for radios, battery, sensors and storage.

Resource pressure may inform existing Power Manager and App Lifecycle policies, but observability itself MUST NOT silently change application scheduling, kill processes or modify thermal safety limits. Any policy action remains with the authoritative subsystem.

## 10. Tracing and cross-service correlation

### 10.1 Purpose

Tracing is useful for understanding one operation across service boundaries, such as a call setup, permission-mediated capture, update, first-run setup or network handover. It is not required to retain a trace for every event.

### 10.2 Trace context

Where tracing is enabled, services SHOULD propagate a bounded trace/operation context across the existing D-Bus/asynchronous operation model. The context must not contain identity or secret data.

Long-running operation handles may expose a non-secret diagnostic correlation token to authorized callers. That token must not grant access to operation data and must expire according to the operation policy.

### 10.3 Sampling and duration

- Tracing is disabled or lightly sampled in normal production operation, as justified by measured overhead.
- Error-triggered or owner-authorized diagnostic sampling MAY be used with an explicit bounded window.
- Trace size, span count, memory use and export queue are bounded.
- High-cardinality values and payloads are prohibited by default.
- End of trace and data deletion/expiry are explicit.
- A trace exporter failure must never block the traced operation.

### 10.4 Clock and async boundaries

Spans need enough metadata to correlate async D-Bus operations across services and restarts. Use monotonic duration within a boot and explicit wall-clock uncertainty. If a service restarts and loses in-memory trace context, record the discontinuity rather than inventing continuity.

## 11. Profiling and low-level diagnostics

### 11.1 Development and service profiles

Detailed profiling may use supported Linux mechanisms such as:
- ftrace and tracepoints.
- perf events.
- scheduler, block-I/O and memory tracing.
- PSI and cgroup v2 resource counters.
- eBPF where available, justified, maintained and appropriately restricted.
- systemd-analyze/boot timing and service diagnostics.
- subsystem-specific driver debug facilities.

The exact tools and kernel configuration depend on the target SoC/kernel and remain OPEN.

### 11.2 Production restrictions

Full kernel tracing, privileged perf/eBPF access, tracefs/debugfs exposure and verbose driver debug MUST NOT be available to ordinary applications. Production diagnostic access must be narrow, authenticated, auditable, time-limited and disabled by default.

Enabling detailed tracing has CPU, memory, storage and power cost and may expose sensitive kernel/service state. A diagnostic profile must:
- Declare the requested data and purpose.
- Require authorized local/service activation.
- Have a duration and output-size limit.
- Apply field redaction and restricted storage.
- Restore normal policy automatically.
- Record that diagnostic mode was active.

No eBPF platform or privileged tracing implementation is selected by this ADR.

## 12. Crash reporting and dump policy

### 12.1 Crash metadata

For an approved crash event, capture a bounded summary:
- Service/process identity and version.
- Build ID and image identity.
- Boot ID and timestamp/monotonic time.
- Signal, exit status or kernel fault category.
- Restart count and recent lifecycle state.
- Sanitized stack frames/offsets where supported.
- Relevant stable error codes and dependency state.
- Whether dump/stack data was suppressed, rate-limited or unavailable.

Crash reports must not include source-level local variable values, heap contents or request payloads by default.

### 12.2 Production core-dump policy

Raw core dumps can contain secrets and user content present in process memory. Therefore:
- Full raw userspace core dumps MUST NOT be persisted by default in production.
- Production services that handle credentials, keys, messages, media, subscriber data or other sensitive material SHOULD disable raw core generation unless a narrowly approved exception demonstrates a safe alternative.
- systemd-coredump MAY be evaluated for crash metadata/stack processing, but the default production configuration must prevent unrestricted raw dump retention.
- Any exceptional dump capture requires explicit service allowlisting, authorization, encryption, strict size/retention/access controls and an auditable reason.
- A user-facing diagnostic export MUST explain whether any memory snapshot is included and must not silently include one.
- A raw dump must never be treated as safe merely because it is stored locally.

The selected systemd version and configuration must be tested: systemd-coredump can record crash summaries/stack information and may also save core data, so TALKEN must configure and verify the actual behavior.

### 12.3 Kernel crash and boot-failure diagnostics

Kernel oops/panic information and early boot failures may require pstore/ramoops or a platform-specific persistent crash facility. Availability depends on kernel configuration, memory reservation and hardware; no specific mechanism is selected.

Persistent kernel crash data MUST be bounded, protected, cleared according to retention policy and reviewed for sensitive memory disclosure. A console or pstore record is not a trusted security audit log.

### 12.4 Symbolication

Target devices SHOULD not store complete unstripped production symbols. The release system must archive exact symbols/debug files under restricted access and map build IDs to the release manifest. Stack offsets may be symbolicated offline against the exact release image.

Symbol archives are sensitive engineering artifacts and require access control, retention, integrity verification and the source/build provenance defined in Stage 25.

## 13. Boot, update and recovery diagnostics

The device must preserve enough safe diagnostics to explain:
- Boot stage and verified-boot status.
- Kernel/init failure and service readiness failure.
- Selected A/B slot and update phase.
- Signature, compatibility, anti-rollback and image verification failure categories.
- First-boot health result and rollback reason.
- Recovery entry, result and exit state.

Pre-unlock boot logs MUST be limited to a non-personal allowlist. Update and recovery records must not expose signing keys, owner-data keys, subscriber credentials or full user data.

A boot failure must not cause uncontrolled repeated reboot loops solely to obtain more logs. Boot-attempt limits and recovery policy remain authoritative in the boot/update architecture.

## 14. Diagnostic Coordinator and bundle format

### 14.1 Logical authority

The **Diagnostics Coordinator** is the logical authority for:
- Authorized diagnostic collection requests.
- Evidence selection and source queries.
- Redaction/allowlist validation.
- Bundle creation and manifest generation.
- Progress, cancellation, expiry and cleanup.
- Owner/service authorization and audit.

It does not own security policy, permission decisions, private keys, privacy history or domain data. It requests data through authorized interfaces and source-specific policies.

### 14.2 Bundle contents

A diagnostic bundle MAY contain only selected, purpose-limited evidence:
- Device model/revision class and software release identifiers, minimized where possible.
- Build/image/firmware/kernel identifiers.
- Service readiness and health summaries.
- Sanitized operational logs within a bounded time window.
- Selected low-cardinality metrics and resource pressure summaries.
- Sanitized crash metadata and symbolication reference/build ID.
- Update/recovery outcome summaries.
- Test/diagnostic mode metadata.
- A manifest listing included sections, time range, schema versions, redaction status and digests.

The bundle MUST NOT include owner files, message/contact content, media, clipboard, precise location, biometric data, secrets, raw subscriber identifiers or raw memory dumps by default.

### 14.3 Owner control

- Diagnostic export is owner-initiated and requires local authorization.
- Before export, the UI MUST show categories, time range, destination and important omissions/risks.
- The owner can cancel before finalization.
- The bundle is encrypted or transferred through an explicitly protected destination path; plaintext export requires a separate warning and confirmation if ever supported.
- No automatic cloud upload or vendor transmission is enabled by this architecture.
- The owner can review and delete locally staged bundles.
- Temporary data is deleted after successful transfer or expiry, including interrupted transfer cleanup.

### 14.4 Repair/service workflow

An authorized service technician may receive a restricted diagnostic bundle only under the service authorization and chain-of-custody model from Stage 24. Service access does not confer access to owner content or raw cryptographic keys.

Any request that requires personal content or raw memory must be separately justified, authorized and constrained; ordinary service mode cannot bypass BFU/AFU.

## 15. Access control and integrity

- System logs and diagnostics are readable only by explicitly authorized system identities.
- Ordinary apps MUST NOT read other apps' logs, system journal, crash reports, kernel logs, security events or diagnostic bundles.
- App diagnostic interfaces may expose only the calling app's bounded own logs/health where product policy permits.
- Security event storage has stricter access/integrity policy than ordinary operational logs.
- Diagnostics API calls must be authorized at service boundaries and rate-limited.
- Logs and diagnostic files must be protected against unprivileged modification/deletion and accidental export.
- Where tamper-evidence is required, the mechanism and limitations must be documented; a local hash chain does not protect against a fully compromised privileged kernel/storage controller.
- Diagnostic bundle manifest and content digests SHOULD be authenticated by the export mechanism.
- No universal support credential, remote shell or hidden diagnostics bypass is created.

A privileged D-Bus authorization audit event records only the bounded caller service class, interface/member, allow/deny outcome, stable reason code and short-lived correlation ID. It MUST NOT log the raw D-Bus credential map, Unix UID/PID, SELinux context string, owner/profile ID, app-install ID, credentials, keys or private method arguments. The common sender/receiver policy is defined by [ADR-0040](decisions/ADR-0040-dbus-sender-authorization-and-service-access-control.md).

## 16. Power and performance overhead

Normal observability is expected to be low overhead.

- Use event-driven logs and health transitions.
- Aggregate metrics in memory and persist periodically where appropriate.
- Use coarse sampling for low-priority resources and adaptive bounded sampling during a fault.
- Do not continuously profile CPU, memory allocations, kernel functions or radio stacks in production.
- Batch journal/diagnostic writes and avoid excessive flash writes.
- Ensure tracing queues and exporters are bounded and drop safely under backpressure.
- Diagnostics work is lower priority than telephony, authentication, update/recovery and emergency functions.
- Thermal safety and battery protection override diagnostic collection.
- Diagnostic mode automatically ends on timeout, reboot or invalid authorization.
- Measure idle CPU, memory, wakeups, storage writes and energy impact on target hardware before production acceptance.

## 17. Diagnostics under degraded conditions

The diagnostics system must itself be diagnosable and fail predictably.

| Condition | Required behavior |
|---|---|
| Journal/storage full | Stop or drop lower-priority logs, preserve critical service operation, expose drop/health state |
| Persistent storage read-only | Use bounded volatile fallback if available; do not loop on failed writes |
| Clock unsynchronized | Retain monotonic time and boot ID; mark wall-clock uncertainty |
| Diagnostics service unavailable | Services continue; local producers use bounded fallback or drop policy |
| Exporter/network unavailable | Queue only within bounds or abandon; no repeated high-power retries |
| Crash storm | Rate-limit duplicate reports and preserve a bounded summary |
| Owner BFU | Expose only approved boot/integrity summary, not CE diagnostics |
| Device in recovery | Use a minimal trusted diagnostics subset without exposing owner data |
| Low battery/thermal stress | Pause noncritical tracing/export and protect device safety |
| Key/storage provider failure | Report degraded diagnostic capability without bypassing key/data protection |

## 18. Support, incident and maintenance workflow

A support case should be reproducible from:
- User-observed symptom and time window, as voluntarily described.
- Device release/build identifier.
- Relevant board/firmware compatibility.
- Relevant health/crash/operational event summary.
- Owner-authorized diagnostic bundle, when available.
- Known issue, test case and related defect.
- Fix/mitigation and verification against the affected release.

Security incident evidence is handled under the security response process, not through general product analytics. A diagnostic export must not delay emergency use or critical device functions.

Symbols, build manifests, SBOM, provenance and release artifact digests from Stage 25 must be available to authorized maintainers to interpret crash/build identifiers accurately.

## 19. Requirements

### Signal taxonomy and event contracts
- **OBS-001:** TALKEN MUST distinguish operational logs, security events, privacy history, metrics, traces, profiles, crash records and product analytics.
- **OBS-002:** Each signal class MUST have a documented owner, purpose, schema, access policy, storage/retention policy and export rule.
- **OBS-003:** System operational logs SHOULD be structured and use stable versioned event codes.
- **OBS-004:** Important events MUST identify their subsystem/service and relevant software/build identity.
- **OBS-005:** Correlation IDs MUST be short-lived or boot-scoped by default and MUST NOT grant data access.
- **OBS-006:** Event records MUST distinguish wall-clock and monotonic timestamps and identify boot boundaries.

### Privacy and security
- **OBS-007:** Secrets, authentication material, personal content, precise location, biometric data and raw subscriber/device identifiers MUST NOT enter default logs, metrics, traces, crash summaries or diagnostic bundles.
- **OBS-008:** Sensitive fields MUST be minimized at the source; downstream redaction is defense in depth.
- **OBS-009:** Diagnostics MUST preserve BFU/AFU and DE/CE boundaries.
- **OBS-010:** Ordinary apps MUST NOT read system logs, other applications' logs, kernel logs, security events, crash reports or diagnostic bundles.
- **OBS-011:** Security-event storage and privacy access history MUST remain separate from general operational logs.
- **OBS-012:** Remote product telemetry MUST be disabled by default and MUST NOT be required for device health or support.
- **OBS-013:** Diagnostic access and export MUST be authenticated, authorized, attributable and bounded.
- **OBS-014:** Diagnostic records and bundles MUST be protected against unprivileged modification and unauthorized disclosure.

### Storage, rate and lifecycle
- **OBS-015:** Logs, metrics, traces, crash records and diagnostic bundles MUST have explicit storage/rate/size/retention bounds.
- **OBS-016:** Journal storage MUST NOT fill the immutable root filesystem or prevent critical system functions.
- **OBS-017:** Per-service rate limiting and dropped-record reporting MUST prevent one noisy component from suppressing all system evidence.
- **OBS-018:** Persistent diagnostic records MUST use the selected protected/encrypted storage boundary.
- **OBS-019:** Diagnostics MUST degrade safely when storage is full, read-only, unavailable or near critical free-space limits.
- **OBS-020:** Expired, canceled and successfully transferred temporary diagnostic data MUST be cleaned up according to policy.

### Metrics, health and tracing
- **OBS-021:** Critical services MUST expose a versioned readiness/health contract distinct from process-running state.
- **OBS-022:** Health state MUST identify critical dependencies, freshness and degraded/unavailable conditions.
- **OBS-023:** Metrics MUST use documented units, types, reset semantics and low-cardinality default dimensions.
- **OBS-024:** System resource pressure and service resource use SHOULD be observable through maintained kernel/platform interfaces where supported.
- **OBS-025:** Metrics and health collection MUST be low-wakeup and power-aware in normal production operation.
- **OBS-026:** Cross-service traces SHOULD propagate bounded correlation context when enabled, without carrying secrets or personal identity.
- **OBS-027:** Tracing/profiling MUST be bounded, sampled or explicitly enabled and MUST NOT block the traced operation.
- **OBS-041:** Default logs, metrics, traces, crash summaries and diagnostic bundles MUST exclude stable app-install/package/publisher, device, subscriber, owner, certificate and pairwise relying-party identifiers.
- **OBS-042:** A local package reference MAY be retained only in the protected owner-facing Privacy Dashboard where required for attribution; it MUST NOT be exported to remote telemetry or default diagnostic bundles.

### Crash and low-level diagnostics
- **OBS-028:** Production crash records MUST capture a useful bounded summary without exposing process memory by default.
- **OBS-029:** Raw userspace core dumps MUST NOT be persisted by default in production.
- **OBS-030:** Services handling keys, credentials, messages, media or subscriber data SHOULD disable raw core generation unless an approved safe exception exists.
- **OBS-031:** Kernel crash persistence, if available, MUST be bounded, protected and reviewed for sensitive-data exposure.
- **OBS-032:** Production stack symbolication MUST use exact release build IDs and restricted symbol archives.
- **OBS-033:** Production tracing/debug interfaces MUST be restricted to authenticated, time-limited diagnostic modes.

### Diagnostic bundles and verification
- **OBS-034:** Diagnostic bundles MUST be minimized, versioned, manifested and tied to exact build/device software identities.
- **OBS-035:** Diagnostic export MUST be owner-initiated, previewed, authorized and encrypted/protected; automatic upload is not enabled by default.
- **OBS-036:** Diagnostics failures, telemetry overhead, privacy redaction, retention, crash handling and recovery behavior MUST be tested before production claims.
- **OBS-037:** A diagnostic bundle MUST identify omitted, redacted, dropped or unavailable evidence rather than implying completeness.
- **OBS-038:** Diagnostics MUST NOT interfere with emergency calling, authentication, security enforcement, update/recovery or safety protections.
- **OBS-039:** Every service's diagnostic data fields MUST have a documented classification and owner.
- **OBS-040:** TALKEN MUST NOT claim observability, crash capture, tamper evidence or support access is implemented/secure without retained test evidence.
- **OBS-043:** D-Bus authorization audit records MUST use bounded caller classes and event fields; raw credential maps, Unix UID/PID, SELinux labels, owner IDs, secrets and private arguments MUST NOT be logged.

## 20. Validation plan

1. Validate structured event schema, stable codes, version changes and compatibility behavior.
2. Inject secrets and synthetic personal data into test fixtures and verify source-side logging rejection/redaction.
3. Verify app identities cannot read system journal, kernel logs, other app logs, crash reports or bundles.
4. Generate a high-rate log storm from one service and confirm per-service rate limiting, drop counters and isolation of unrelated logs.
5. Fill diagnostic storage and force a read-only filesystem; verify essential services remain functional and no write/retry storm occurs.
6. Test persistent/volatile journal behavior across early boot, reboot, recovery and system image read-only mode.
7. Confirm retention/rotation/cleanup limits on the selected storage size and filesystem.
8. Verify BFU exposes only the approved boot/integrity summary and does not reveal CE content.
9. Exercise service readiness states and simulate dependency loss, stale state, restart and recovery.
10. Measure metrics sampling overhead, idle wakeups, CPU/memory use, storage writes and energy on candidate hardware.
11. Verify trace propagation across an asynchronous multi-service operation and ensure trace loss/export failure does not block the operation.
12. Confirm raw production core dumps are not persisted by default; test any allowlisted exception and its access/retention controls.
13. Test crash storms, duplicate suppression, stack metadata, build-ID symbolication and corrupted/missing symbol archive behavior.
14. Test kernel panic/oops persistence only on platforms where pstore/ramoops or an equivalent mechanism exists; identify its privacy and hardware limitations.
15. Generate an owner-requested diagnostic bundle, preview categories, redact sensitive fields, encrypt/protect it and verify its manifest/digests.
16. Cancel or interrupt bundle export and verify temporary files are cleaned up.
17. Test service/RMA diagnostics access without revealing CE data or raw device/subscriber keys.
18. Disable network access and verify all local health/diagnostic behavior remains useful.
19. Enable a bounded diagnostic profile, then verify expiry/reboot automatically returns to normal low-overhead policy.
20. Verify metrics/traces follow low-cardinality conventions and do not contain precise identifiers by default.
21. Test update/recovery/boot failure records against exact Stage 25 release manifests.
22. Run privacy, security, accessibility, localization and fault-injection tests from Stage 26 against the diagnostic UI/workflows.

Tests must be repeated on the selected Yocto release, systemd version, kernel, filesystem and hardware. No behavior is assumed validated by this specification alone.

## 21. Open decisions

- Exact systemd/journald version, configuration, persistent journal policy and storage layout.
- Whether system logs are persistent, volatile or partitioned by signal class.
- Exact storage quotas, retention periods, rate limits and log verbosity by build profile.
- Structured log schema/event registry tooling and stable event code governance.
- Whether an OpenTelemetry SDK/adapter is useful; the versioned Health1 D-Bus status contract is defined in ADR-0033.
- Whether an on-device collector is needed at all; permanent Collector process is not assumed.
- Trace context transport for D-Bus and long-running operations.
- Metric aggregation/sampling intervals and low-power policy.
- Kernel PSI/configuration and resource-accounting feature availability on candidate BSP.
- Production coredump policy by service class and systemd-coredump configuration.
- pstore/ramoops or equivalent kernel crash persistence and reserved-memory availability.
- Profiling/tracing facilities, including ftrace/perf/eBPF permissions and kernel config.
- Symbol archive storage, access and retention.
- Diagnostic bundle schema, encryption recipient/destination and owner UX.
- Service/RMA support authorization and audit integration.
- Any future opt-in remote telemetry, governance, endpoint, consent, region and retention.
- Storage quotas and power overhead targets based on real hardware measurement.

## 22. Related specifications and decisions

- [05 — Software Architecture](05-software-architecture.md)
- [06 — Power Architecture](06-power-architecture.md)
- [07 — Security Architecture](07-security-architecture.md)
- [08 — Data and Identity Architecture](08-data-and-identity-architecture.md)
- [10 — System Services Architecture](10-system-services-architecture.md)
- [19 — Trusted Hardware and Key Management Architecture](19-trusted-hardware-and-key-management-architecture.md)
- [20 — Connectivity and Network Security Architecture](20-connectivity-and-network-security-architecture.md)
- [21 — Privacy Controls, Permissions and Security Transparency](21-privacy-controls-permissions-and-security-transparency.md)
- [24 — Device Setup, Provisioning and Lifecycle](24-device-setup-provisioning-and-lifecycle.md)
- [25 — Build System, CI/CD, Reproducible Builds and Release Engineering](25-build-system-ci-cd-reproducible-builds-and-release-engineering.md)
- [26 — Testing Strategy, Quality Assurance and Verification Engineering](26-testing-strategy-quality-assurance-and-verification-engineering.md)
- [ADR-0024 — Observability, Diagnostics, Logging and Crash Reporting](decisions/ADR-0024-observability-diagnostics-logging-and-crash-reporting.md)
- [ADR-0039 — Purpose-Scoped Device and Application Identifiers](decisions/ADR-0039-purpose-scoped-device-and-application-identifiers.md)
- [ADR-0040 — D-Bus Sender Authorization and Service Access Control](decisions/ADR-0040-dbus-sender-authorization-and-service-access-control.md)
- [Issue #31 — Production debug, service and authenticated recovery](https://github.com/medishen/Talken/issues/31)
- [Issue #40 — Privacy-preserving device and application identifier APIs](https://github.com/medishen/Talken/issues/40)
- [Issue #54 — Service health, readiness, restart and degraded-mode contracts](https://github.com/medishen/Talken/issues/54)
- [Issue #128 — Privacy history and security-event schema](https://github.com/medishen/Talken/issues/128)
- [Issue #147 — Service health and observability event contracts](https://github.com/medishen/Talken/issues/147)
- [Issue #148 — Journald, crash capture and production dump policy](https://github.com/medishen/Talken/issues/148)
- [Issue #149 — Resource metrics, tracing and low-overhead profiling](https://github.com/medishen/Talken/issues/149)
- [Issue #150 — Owner-controlled diagnostic bundles and symbolication](https://github.com/medishen/Talken/issues/150)

## 23. External technical references

- [systemd-journald and journald.conf](https://www.freedesktop.org/software/systemd/man/latest/journald.conf.html)
- [systemd-coredump](https://www.freedesktop.org/software/systemd/man/latest/systemd-coredump.html)
- [OpenTelemetry Semantic Conventions](https://opentelemetry.io/docs/specs/semconv/)
- [OpenTelemetry metric cardinality guidance](https://opentelemetry.io/docs/specs/semconv/how-to-write-conventions/)
- [OpenTelemetry Collector agent-to-gateway deployment guidance](https://opentelemetry.io/docs/collector/deploy/other/agent-to-gateway/)
- [Linux Pressure Stall Information (PSI)](https://docs.kernel.org/accounting/psi.html)
- [Linux ftrace documentation](https://docs.kernel.org/trace/ftrace.html)
- [Linux kernel testing/diagnostic tools overview](https://docs.kernel.org/dev-tools/testing-overview.html)


## Reliability, performance and storage integration

Observability supports the service recovery and degraded-mode contracts in [28 — System Reliability](28-system-reliability-fault-tolerance-and-recovery-engineering.md), but does not own service recovery policy. Resource overhead is part of [29 — Performance and Resource Budgets](29-performance-responsiveness-and-resource-budget-architecture.md); storage-full, read-only media, log retention and diagnostic staging must follow [30 — Storage and Data Integrity](30-storage-persistence-and-data-integrity-architecture.md). Diagnostic exporters and bundles must remain bounded and non-blocking for essential services.

Prototype evidence boundaries are defined in [34 — Prototype Readiness](34-prototype-readiness-and-architecture-baseline.md); host/QEMU diagnostic output does not prove hardware reset, persistent storage, PMIC or flash behavior.
