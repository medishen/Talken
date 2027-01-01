# 21 — Privacy Controls, Permissions and Security Transparency

> **Status:** Draft
> **Architecture decision:** ADR-0018 — PROPOSED
> **Scope:** Owner-facing integration and presentation of privacy/security controls
> **Implementation maturity:** Architecture and requirements only; no target-device behavior has been validated

## 1. Purpose

This document defines how TALKEN makes privacy and security state understandable and controllable by its owner. It integrates existing permission, identity, camera, audio, location, connectivity, notification and security services into coherent system-owned experiences.

This stage does not create a second permission engine or move authority into the UI. The Permission / Portal Broker remains the application-grant authority; domain services remain authoritative for actual resource use and their domain-specific policies. The system shell presents state and sends owner actions to those authorities.

## 2. Goals and non-goals

TALKEN SHOULD let the owner:
- Understand which applications and system components currently access sensitive capabilities.
- Review recent access, the requesting identity, capability, time and relevant foreground/background context.
- Grant, scope, time-limit, deny and revoke application permissions.
- Recognize actual camera, microphone and location use through system-owned indicators.
- Control clipboard exposure and other high-risk data handoffs.
- Review security-relevant events without exposing secrets or turning diagnostics into behavioral surveillance.
- Understand what changes before first unlock (BFU), after first unlock (AFU), and while the device is locked.

This document does not select a visual design, hardware privacy switch, biometric method, cloud account, telemetry provider or exact retention duration. It does not claim that a user-space indicator can detect a compromised kernel, malicious firmware or electrical bypass.

## 3. Authority and trust boundaries

### 3.1 Policy authority

- Permission / Portal Broker is authoritative for application grants, caller identity binding, scope, duration and revocation. Caller identity for a portal request is derived from the live sandbox/process connection and trusted Package Manager metadata; services MUST NOT trust app IDs or publisher strings supplied as request arguments. Privileged backend services authenticate the portal's own D-Bus sender under [ADR-0040](decisions/ADR-0040-dbus-sender-authorization-and-service-access-control.md).
- Camera Service, Audio Policy Service/PipeWire policy, Location Service, Sensor Service, Connectivity Service, Clipboard broker (if implemented), and other domain owners are authoritative for actual resource/session state.
- Authentication Service and Key Broker enforce owner authentication and protected-data access.
- Notification Service owns notification delivery/history; the shell owns presentation.
- Security event collection is owned by a restricted system component and consumes minimized events from authoritative services.
- The system shell and Settings UI are clients. They MUST NOT make a local UI state appear equivalent to an enforced permission or active hardware state.

### 3.2 Source-of-truth rule

Every displayed permission, active-use indicator and access-history record MUST identify its authoritative source and state semantics. A grant means an operation is authorized; it does not mean the resource is currently active. An indicator means a trusted service reports an active or recently active operation; it is not merely a reflection of a permission grant or an app-provided claim.

If a service cannot reliably report actual use, the UI MUST label the state as unavailable or unverified rather than inventing certainty.

### 3.3 Compromise limitations

The UI and event ledger rely on the integrity of the kernel, system services, trusted boot chain and relevant hardware/firmware. They cannot provide trustworthy evidence against a fully compromised kernel or malicious lower-level component capable of bypassing those services. This limitation MUST be documented in owner-facing help.

## 4. Privacy Dashboard

A system-owned Privacy Dashboard SHOULD provide:
- Current active sensitive access, separated from historical access.
- Recent access grouped by application/service and capability.
- A local package/publisher reference where required for owner attribution, capability, event time and foreground/background context. The reference is local-only and is not emitted to remote telemetry or default diagnostic exports.
- A direct route to the relevant permission detail and revocation action.
- Clear distinction between an authorization grant, a resource request, an active session and a completed access event.
- A way to clear owner-visible history, subject to security-event retention rules and legal/safety requirements.

The dashboard MUST NOT expose captured media, microphone content, message content, precise location samples, clipboard contents, passwords, tokens or network payloads. It SHOULD avoid displaying precise location or sensitive resource values when a simple capability/time summary is sufficient.

System components and emergency paths may access resources under trusted system policy without an ordinary app grant. Such access MUST be attributed to the responsible system component and clearly distinguished from third-party application access. Emergency caller-location and telephony paths MUST NOT be blocked merely because an app-facing permission is denied.

## 5. Permission lifecycle and review

### 5.1 Common lifecycle

Permission handling MUST follow a consistent lifecycle:
1. An app declares a capability and purpose in machine-readable package metadata.
2. The broker validates app identity, publisher/package version, capability declaration, device state and relevant domain policy.
3. A system-owned, non-spoofable prompt is shown when owner consent is required.
4. The owner selects a supported scope/duration or denies the request.
5. The broker persists the grant securely and communicates the decision to the domain service.
6. The domain service independently checks authorization before opening or continuing access.
7. Revocation invalidates future requests and terminates active sessions/handles where technically possible.
8. The dashboard reflects the authoritative result, including pending teardown or a failure to revoke.

Install-time declaration MUST NOT itself grant access. First-party apps MUST NOT bypass the same authorization principles; narrowly defined system capabilities require explicit documented policy.

### 5.2 Grant types

The permission framework SHOULD support these semantic grant types where the capability can enforce them:
- **One-time:** for a single operation or bounded session; expires on completion, cancellation or defined timeout.
- **While in use:** valid only while the app meets the capability-specific foreground/visible-use condition.
- **Time-limited:** expires at a specified bounded time or session boundary.
- **Persistent:** only for capabilities where continuing background use is justified and explicitly authorized.
- **Selected resource:** access only to an owner-selected item, document, contact or destination.

Do not expose a grant type for a capability if the underlying service cannot enforce its semantics. Background access MUST be a separate decision, not an accidental consequence of a foreground grant.

### 5.3 Revocation

Revocation MUST:
- Deny new operations immediately after the authoritative policy update.
- Revoke active stream, subscription, descriptor or capability handles where supported.
- Stop ongoing capture/location/network work when authorization is withdrawn.
- If immediate teardown cannot be guaranteed, show a pending/restricted state, enforce a bounded teardown path and record the failure for diagnostics.
- Never imply that hiding an app preview or indicator is equivalent to stopping capture.

App update MUST NOT silently expand capability access. A new capability or materially broader purpose requires owner review. App removal revokes all app grants. Reinstall behavior and retained data are governed by application identity and owner data-retention policy.

### 5.5 Application installation identity and permission grants

Application permission grants are bound to the verified package/signer trust, OS per-install ID, runtime identity, named capability, purpose, resource scope, access mode, duration and policy generation under [ADR-0041](decisions/ADR-0041-application-identity-sandbox-and-permission-grants.md).

A package manifest or finish-args permission is only a request, not a grant. Package Manager verifies the signed remote commit and signer trust; the portal derives the app from the actual live sandbox connection and trusted runtime mapping. Host UID alone is not app identity. If signer, installation, runtime/MCS binding or grant generation is stale or unknown, sensitive access is denied.

Grants default to DENIED/PROMPT_REQUIRED. One-shot, while-in-use and time-bounded scopes are preferred. Persistent sensitive grants require an explicit reviewed purpose and owner choice. Updates by the same signer preserve only existing scoped grants; new capabilities require review. A signer change blocks activation pending trust review. Reinstall receives a new install ID and MCS pair, and grants are not restored.

Revocation blocks new operations, invalidates handles and stops service-owned streams. Already transferred ordinary file descriptors may remain open until closed or the app process terminates; high-risk paths must use revocable broker handles or process termination and must not claim universal instant FD revocation. Uninstall stops processes and revokes grants; retained data is quarantined until verified same-signer reinstall and trusted migration.

### 5.4 Permission categories

The UI and policy catalogue SHOULD cover, where supported:
- Camera and microphone.
- Approximate and precise location.
- Motion and environmental sensor streams, including high-rate and derived activity data.
- Contacts, messages, call history and phone/telephony operations.
- Notifications and notification content/actions.
- Files, documents, photos and media, preferably selected-resource access.
- Clipboard read/write and sensitive clipboard content.
- Network access and any separately enforceable background/network scope.
- Bluetooth, NFC and nearby-device operations.
- Background execution, wake locks/inhibitors and other resource-consuming capabilities.
- Device identifiers and security-sensitive system APIs.

This is a product-facing catalogue, not a claim that every category is currently implemented or that all categories share one enforcement mechanism. Each category MUST map to its owning service and an explicit authorization contract.

## 6. System-owned privacy indicators

### 6.1 Indicator semantics

The system shell SHOULD provide persistent, accessible, low-distraction indicators for active camera and microphone capture and a clear active-use indication for location where feasible. Additional indicators may be provided for clipboard access, screen capture, tethering or other sensitive activity when a reliable authoritative event exists.

Indicators MUST:
- Be rendered by trusted system UI, not by the requesting app.
- Be driven by authoritative service state or a trusted event channel.
- Distinguish active use from a recent-access history item.
- Identify the responsible app or system component on inspection.
- Remain visible above ordinary application surfaces and be accessible to assistive technology.
- Update on start, stop, revoke, app crash, service restart and hardware/provider failure.
- Avoid false assurance: unavailable/unverified state must be presented as such.

### 6.2 Camera and microphone

Camera Service and Audio Policy Service MUST publish active capture state with attribution to the owning application or system path. The microphone indicator covers live capture, not merely an open permission. Muted, suspended and hardware-unavailable states must be distinguishable when the platform exposes them reliably.

A hardware shutter or electrical microphone disconnect is not selected here. It remains a separate hardware/product study. If physical controls are later selected, software state and physical state must be shown separately.

### 6.3 Location and sensors

Location and Sensor Services SHOULD report active subscriptions/sampling sessions, requesting identity, precision/rate class and background status without exposing the actual measurement stream. GNSS/network/sensor-derived provider provenance remains available to the service and may be summarized for the owner.

High-rate motion access and background location deserve clear, prominent treatment. A location grant alone MUST NOT be presented as proof that the device is currently determining or transmitting location.

## 7. Clipboard and sensitive data handoff

A TALKEN Clipboard Broker or equivalent trusted compositor/portal integration SHOULD mediate cross-application clipboard reads where the platform can enforce it.

- Clipboard reads by an app SHOULD be denied or require an explicit user gesture/consent unless a documented, narrow exception applies.
- The system SHOULD show a brief system-owned notice when an app reads clipboard data, if reliable attribution is available.
- Clipboard writes and reads MUST NOT be confused; an app writing selected text does not authorize later reads.
- Sensitive clipboard entries (for example credentials, authentication codes or payment data) SHOULD support short expiry and restricted reuse where the source and clipboard implementation can preserve that metadata.
- Clipboard contents MUST NOT appear in access history, logs, crash reports, analytics or notification previews.
- Cross-app paste MUST be explicit and user-mediated; background polling/monitoring is prohibited.
- Clipboard clearing MUST be owner-controlled and MUST NOT silently destroy data while an explicit paste operation is in progress.

The exact clipboard protocol, data classification and compatibility behavior remain OPEN pending compositor/portal prototype work.

## 8. Security events and access history

### 8.1 Separate event classes

TALKEN MUST distinguish:
- **Privacy access history:** owner-facing summaries of sensitive capability use.
- **Security event log:** security-relevant events such as authorization denials, policy changes, integrity failures, privileged service failures, update verification failures and security configuration changes.
- **Diagnostics:** operational troubleshooting data.
- **Analytics/telemetry:** product usage measurement, which is not required by this architecture and MUST NOT be enabled by default.

These datasets have different purposes, access controls and retention policies. They MUST NOT be collapsed into a single unrestricted log.

### 8.2 Data minimization and retention

Privacy access history MAY retain a locally scoped package/service reference when necessary to show the owner which app or trusted component requested a capability. This reference is stored only in the protected local privacy-history store, is subject to bounded retention and owner deletion rules, and is not copied into default metrics, traces, crash records, diagnostic bundles or remote telemetry. Event fields MUST NOT contain per-install IDs, owner IDs, hardware/subscriber IDs, certificate IDs or pairwise remote subjects. Events otherwise contain only capability/event type, result, coarse context and timestamp; they MUST NOT contain resource payloads, precise location samples, message/media content, clipboard contents, credentials, private keys or full URLs by default.

Retention duration and storage quota remain OPEN and MUST be chosen through a documented privacy/security trade-off. The implementation MUST use bounded storage, protect logs from ordinary apps, define behavior on storage exhaustion and avoid unbounded polling or high-frequency event writes. Owner deletion of dashboard history MUST be supported where it does not conflict with protected security evidence or applicable obligations; any exception must be explicit and narrowly scoped.

Security-event export MUST be off by default, initiated by the owner, previewable, minimized and free of secrets. No cloud upload or remote telemetry is implied.

## 9. BFU, AFU and locked-device behavior

The existing BFU/AFU model remains unchanged and follows [ADR-0037 — BFU Data Minimization and DE Allowlist](decisions/ADR-0037-bfu-data-minimization-and-de-allowlist.md):

- After boot and before first successful owner unlock, CE data is unavailable and installable third-party apps do not execute.
- The only persistent owner-DE filesystem records are the lock-screen presentation projection and the minimal alarm schedule defined in the [field-level allowlist](bfu-de-allowlist.md) and [machine-readable registry](bfu-de-allowlist.json).
- Authentication verifier and retry state remain inside the protected authenticator provider, not in readable DE files.
- BFU notifications have no persistent content/history and no app identity or preview. A generic live event indication may exist only in volatile memory.
- Telephony may maintain live call-control state in volatile memory. BFU incoming-call presentation is generic and exposes no number, contact, photo, call history, transcript or recording.
- Personal message content is CE-only. The first-generation baseline does not claim durable BFU SMS/MMS content storage or previews.
- Alarm Service reads only the minimal DE schedule; Power Manager owns wake policy and receives an authorized wake request, not alarm labels or content.
- After first unlock, owner-authorized background services may continue under policy while the screen is locked.
- Screen lock does not automatically destroy every AFU key; it blocks interactive access and requires re-authentication according to the authentication policy.

The dashboard MUST NOT reveal personal app names, message details, contacts, precise locations, alarm labels, sender identity or sensitive access history in BFU. Permission changes requiring owner authentication remain unavailable until authentication. Emergency calls and trusted safety functions use narrowly scoped, attributable system paths and do not depend on CE contacts or owner data.

## 10. Accessibility, localization and interaction

Privacy controls MUST be usable with touch, keyboard/switch navigation and assistive technology. Indicators require accessible names and state announcements; color alone MUST NOT communicate active access or revocation. Prompts must identify the requesting app, capability and consequence in plain language, avoid dark patterns, and provide deny as a clear option.

The permission and dashboard experience MUST support localization, RTL layouts and mixed-direction app/publisher identifiers. Critical indicators and revocation controls must remain understandable at large text sizes.

## 11. Failure and degraded behavior

- If the broker is unavailable, new sensitive app access fails closed.
- If an indicator source becomes unavailable during active use, the system must not silently clear the indicator; show an unavailable/uncertain state and attempt bounded reconciliation.
- Service restart must reconcile active sessions and permissions before restoring access.
- A stale event must not be represented as current use.
- Revocation failure is a security event and must be visible to the owner where meaningful.
- Logging failure must not grant access or weaken enforcement.
- UI crash/restart must not change grants or stop policy enforcement.
- Emergency system paths must remain available according to their separate trusted policy.

## 12. Requirements

### PRV — Owner privacy controls

- **PRV-001:** TALKEN MUST provide a system-owned dashboard for current and recent sensitive capability use.
- **PRV-002:** Dashboard records MUST distinguish grants, requests, active sessions and completed access.
- **PRV-003:** Each access record MUST be attributable to an app or trusted system component where the source provides reliable identity.
- **PRV-004:** Dashboard and logs MUST NOT expose protected resource payloads or secrets.
- **PRV-005:** The owner MUST be able to review and revoke application grants.
- **PRV-006:** The UI MUST NOT act as the permission authority or claim enforcement based solely on local presentation state.
- **PRV-007:** The owner SHOULD be able to clear privacy-dashboard history, subject to narrowly documented security-evidence and legal-retention exceptions.

### PER — Permission lifecycle

- **PER-001:** Sensitive app capabilities MUST be default-deny unless an explicit documented system policy applies.
- **PER-002:** Grants MUST bind to verified app identity and declared capability.
- **PER-003:** Grant scope and duration MUST be capability-specific and only offered when enforceable.
- **PER-004:** App updates MUST NOT silently broaden granted capabilities.
- **PER-005:** Revocation MUST block new operations and terminate active handles/sessions where supported.
- **PER-006:** Background access MUST require a distinct capability-specific policy and owner authorization.
- **PER-007:** App removal MUST revoke its grants.

### IND — Privacy indicators

- **IND-001:** Camera and microphone active capture MUST have system-owned indicators driven by authoritative service state.
- **IND-002:** Location active-use indication SHOULD reflect actual active provider/subscription state, not permission alone.
- **IND-003:** Indicators MUST identify the responsible app/system component on inspection.
- **IND-004:** An unavailable or unverified source MUST NOT be displayed as a confirmed inactive state.
- **IND-005:** Apps MUST NOT be able to forge, suppress or cover system privacy indicators.

### CLIP — Clipboard and data handoff

- **CLIP-001:** Cross-app clipboard reads SHOULD be mediated by a trusted system component.
- **CLIP-002:** Background clipboard polling MUST be prohibited for ordinary apps.
- **CLIP-003:** Clipboard contents MUST NOT be written to logs, access history, diagnostics or analytics.
- **CLIP-004:** Clipboard read notices MUST be system-owned where reliable attribution is available.

### SEV — Security events and history

- **SEV-001:** Privacy history, security events, diagnostics and analytics MUST remain logically and access-control separated.
- **SEV-002:** Security and privacy events MUST minimize metadata and exclude resource payloads and secrets.
- **SEV-003:** Event storage MUST be bounded and protected from ordinary applications.
- **SEV-004:** Security-event export MUST be owner-initiated, minimized and disabled by default.
- **SEV-005:** Retention, deletion and storage-exhaustion behavior MUST be documented before production.

### BFU/AFU and UX

- **PRV-008:** Privacy surfaces MUST preserve the BFU/AFU and DE/CE boundaries.
- **PRV-009:** BFU notifications and access summaries MUST redact personal content by default.
- **PRV-010:** Emergency system paths MUST remain separate from ordinary app grants and be narrowly attributable.
- **PRV-011:** Privacy indicators and prompts MUST be accessible and MUST NOT rely on color alone.
- **PRV-012:** The UI MUST disclose the limits of user-space indicators against lower-level compromise.
- **PRV-013:** The system MUST NOT expose a global device ID or raw hardware/subscriber identifiers to ordinary apps; exceptional releases MUST be purpose- and caller-scoped under ADR-0039.
- **PRV-014:** Wi-Fi/Bluetooth selection and nearby-device metadata MUST be mediated by trusted portals; broad scan results and persistent BSSID/MAC history are not available to ordinary apps by default.
- **PRV-015:** Local privacy history MAY use a protected local package reference for owner attribution, but this reference MUST NOT enter default remote telemetry, metrics, traces, crash records or diagnostic exports.
- **PRV-016:** Permission and portal decisions MUST bind to the actual live caller and verified package/publisher identity from the trusted runtime; caller-supplied app identifiers MUST NOT authorize access.
- **PRV-017:** Any privileged backend call from a portal MUST independently authenticate the portal's D-Bus sender and apply receiver-side method authorization; a portal grant is limited to its named capability and resource scope.
- **PRV-018:** Application grants MUST bind verified app/signer trust, per-install identity, capability, purpose, resource scope, access mode, duration and policy generation.
- **PRV-019:** Package permission declarations MUST NOT themselves grant access; actual runtime caller binding and current broker grant are required.
- **PRV-020:** New capabilities requested by an update MUST require owner review; signer/remote trust changes MUST block activation pending authenticated review.
- **PRV-021:** Reinstall MUST receive a new install ID/MCS pair and MUST NOT restore old permission grants, even when app data retention was selected.
- **PRV-022:** Revocation MUST block new operations and stop/revoke service-owned streams/handles where supported; limitations of already transferred raw file descriptors MUST be disclosed accurately.

## 13. Open decisions

1. Exact dashboard navigation, hierarchy and visual language.
2. Permission prompt wording and category-specific grant matrix.
3. Exact definition of foreground/visible use for each capability.
4. Event schema, timestamp source, retention durations, quotas and deletion exceptions.
5. Which security events are owner-visible and which require privileged access only.
6. Clipboard broker integration with Qt/Wayland/XDG portals and legacy clipboard behavior.
7. Whether clipboard read notices are reliable across all supported clients.
8. Hardware privacy switches/shutters and electrical mute feasibility.
9. Which location/sensor use states can be reliably reported by selected providers.
10. BFU-safe security status and event allowlist.
11. Whether owner-controlled export needs a dedicated signed diagnostic bundle format.
12. Accessibility, RTL and usability validation on the final display/input hardware.

## 14. Exit criteria

- Permission matrix maps each capability to its authority, grant semantics, prompt, revocation path and test.
- Broker and domain services enforce decisions independently of UI.
- Camera/microphone indicators are validated against actual capture start/stop, crashes, revocation and service restart.
- Location/sensor active-use status is validated against provider/subscription state.
- Clipboard access mediation and leakage tests pass for supported applications.
- BFU/AFU privacy surfaces pass data-redaction tests.
- Event schemas pass privacy review, bounded-storage tests and access-control tests.
- Accessibility and RTL interaction are validated.
- Failure injection demonstrates fail-closed behavior without misleading indicators.
- All claims are supported by evidence from the selected software image and hardware; architecture documents alone do not count as verification.

## 15. Related architecture

- [07 — Security Architecture](07-security-architecture.md)
- [08 — Data and Identity Architecture](08-data-and-identity-architecture.md)
- [09 — Application Architecture](09-application-architecture.md)
- [10 — System Services Architecture](10-system-services-architecture.md)
- [11 — User Experience Architecture](11-user-experience-architecture.md)
- [16 — Audio and Acoustic Architecture](16-audio-and-acoustic-architecture.md)
- [17 — Camera and Imaging Architecture](17-camera-and-imaging-architecture.md)
- [18 — Location and Sensor Architecture](18-location-and-sensor-architecture.md)
- [20 — Connectivity and Network Security Architecture](20-connectivity-and-network-security-architecture.md)
- [ADR-0018 — Privacy Controls and Permission Transparency](decisions/ADR-0018-privacy-controls-and-permission-transparency.md)
- [ADR-0039 — Purpose-Scoped Device and Application Identifiers](decisions/ADR-0039-purpose-scoped-device-and-application-identifiers.md)
- [ADR-0040 — D-Bus Sender Authorization and Service Access Control](decisions/ADR-0040-dbus-sender-authorization-and-service-access-control.md)
- Issues #47, #101, #112 and the Stage 21 implementation/validation issues.


## 19. Diagnostics and privacy-history separation (Stage 27)

Owner-facing privacy access history remains distinct from operational logs, security-event records, metrics, traces and crash diagnostics. Camera/microphone/location/clipboard access history continues to be sourced from authoritative Permission/Portal Broker and domain-service state; general telemetry is not a substitute for that history.

The diagnostics pipeline MUST NOT duplicate resource payloads, precise location samples, clipboard contents, messages, media or biometric/authentication material. A diagnostic bundle may include a minimized event reference or summary only where the owner explicitly selects it and policy permits it.

Local diagnostics and bundle export are owner-controlled, previewed and protected. Remote telemetry remains disabled by default. See [27 — Observability, Diagnostics, Logging and Crash Reporting](27-observability-diagnostics-logging-and-crash-reporting.md), ADR-0024 (PROPOSED), and Issues #128 and #150.
