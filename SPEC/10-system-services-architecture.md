# 10 — System Services Architecture

> **Status:** Draft  
> **Architecture decision:** Domain-oriented, brokered system services  
> **Implementation maturity:** Logical service boundaries selected; process layout and hardware adapters require prototype validation

## 1. Purpose

This document defines the system-service layer of TALKEN: service responsibilities, data ownership, IPC boundaries, dependencies, security policy, failure behavior, and the relationship between applications and privileged platform capabilities.

It builds on the accepted Linux, power, security, identity, and application architectures. It does not prescribe one process per logical service, nor does it finalize hardware-dependent providers.

## 2. Design objectives

The service architecture MUST:

1. Expose stable product-level APIs without exposing vendor-specific hardware protocols.
2. Keep privileged operations behind narrow, authenticated service boundaries.
3. Give each sensitive dataset one authoritative logical owner.
4. Support service restart, failure isolation, and hardware unavailability.
5. Keep applications away from privileged system-bus interfaces.
6. Coordinate telephony, audio, notifications, power, owner data, and application lifecycle.
7. Avoid unnecessary daemons and excessive IPC for simple internal operations.
8. Keep the platform event-driven and power-aware.
9. Make APIs observable, testable, versioned, and documented.
10. Allow hardware providers to change without requiring application API changes.

## 3. Service architecture principles

### 3.1 Logical service versus process

A service is first a logical responsibility and API boundary. It does not automatically require a separate process.

The implementation MAY group closely related logical services into one process when they share the same trust level, lifecycle, failure domain, and resource profile.

A service MUST be separated into its own process/security domain when doing so materially reduces privilege, limits attack surface, isolates untrusted input, or provides an independent lifecycle/restart requirement.

The project MUST NOT create one tiny daemon for every feature merely to make the architecture look modular. It MUST also NOT create a single all-powerful monolithic daemon that owns unrelated data and hardware.

### 3.2 One authoritative owner per sensitive dataset

Every sensitive persistent dataset MUST have one authoritative logical service responsible for its schema, validation, lifecycle, and access policy.

Other services and applications use that service's API; they do not open its database directly.

### 3.3 Policy and mechanism

Product policy belongs to TALKEN services. Device-specific mechanisms belong to kernel drivers and established platform daemons where possible.

For example, TALKEN Connectivity Service coordinates product network policy using NetworkManager; it does not reimplement Wi-Fi drivers or connection state machines.

### 3.4 Event-driven operation

Services SHOULD publish state changes rather than require polling. Clients MUST tolerate missed/restarted services and resynchronize their current state after reconnection.

Periodic polling MUST be justified by a measurable need.

## 4. IPC and service discovery

### 4.1 System bus

**Decision:** The D-Bus system bus is the internal control plane for privileged system services and hardware-integration services.

It is used for service discovery, system state, device and modem control, power policy, authentication/key operations, update control, and other authorized system-level requests.

System-bus access MUST be restricted by D-Bus policy, Unix credentials, and SELinux policy. A successful bus connection MUST NOT be treated as authorization for a privileged method.

### 4.2 Session bus and application portals

The per-user session bus is used for user-session components and portal frontend APIs.

Installable applications MUST NOT receive unrestricted access to the system bus or internal TALKEN service names. They interact with system capabilities through:

- The standard XDG Desktop Portal frontend where its API fits.
- TALKEN-specific portal interfaces for phone capabilities.
- Narrow client libraries that invoke those portal APIs.

The portal/backend validates the caller's application identity, publisher/package trust, Unix credentials, SELinux context, owner permission grant, and current device/lock state.

The session bus MUST NOT be treated as an isolation boundary between mutually untrusted applications. Sensitive application-to-system requests MUST be brokered and authorized.

### 4.3 Service naming and API versioning

New public TALKEN D-Bus APIs MUST use a version number from their first release.

Canonical naming pattern:

- Well-known bus name: `org.talken.<Service>1`
- Interface: `org.talken.<Service>1.<Role>`
- Object path: `/org/talken/<Service>1/<Object>`

Example:

- Bus name: `org.talken.Telephony1`
- Interface: `org.talken.Telephony1.Manager`
- Object path: `/org/talken/Telephony1/Manager`

An incompatible API change MUST increment the major interface/service version. Compatible additions MAY be added without a version increment. Old and new versions MAY coexist during migration.

D-Bus introspection XML is the canonical machine-readable API contract and MUST be stored with the service source and installed for development/runtime introspection.

The initial Identity & Profile Service profile-preference interface is recorded in [`interfaces/dbus/org.talken.Identity1.ProfilePreferences.xml`](../interfaces/dbus/org.talken.Identity1.ProfilePreferences.xml), with its authorization, error, revision and persistence contract in [`interfaces/dbus/README.md`](../interfaces/dbus/README.md). These files define the first narrow profile-preference API slice only; they do not complete owner lifecycle, Authentication Service or Key Broker APIs tracked by Issue #35.
Caller binding, Authentication Service/Session Manager coordination, fail-closed behavior and the screen-lock race/lock barrier are specified in [`identity-profile-authorization.md`](../interfaces/dbus/identity-profile-authorization.md). The contract defines behavior without prematurely selecting its internal IPC or process-coordination mechanism.
The semantic state exchange that supports this decision is specified in [`identity-session-auth-exchange.md`](../interfaces/dbus/identity-session-auth-exchange.md): Session Manager resolves the live connection to the active shell session; Authentication Service supplies the current BFU/AFU and interactive authorization state for that binding; Identity & Profile Service combines these with its own policy and storage prerequisites. The private D-Bus wire contract, generation representation and lock-barrier coordinator remain OPEN.
A proposed private wire shape is recorded in [`internal-session-auth-wire-contract.md`](../interfaces/dbus/internal-session-auth-wire-contract.md), its JSON companion, and three introspection XML contracts for Session Manager, Authentication Service and Identity & Profile Service lock draining. Method callers, exact signatures and lock Begin/Drain/Complete ordering are statically checked; names/policies and runtime implementation remain subject to review.

### 4.4 API design rules

D-Bus APIs MUST:

- Use typed arguments and structured values; avoid ad-hoc encoded JSON or opaque string blobs for normal service data.
- Use standard Properties and PropertiesChanged patterns for observable state.
- Use documented D-Bus error names for failures.
- Define ownership, authorization, units, validity, and lifecycle for each property and method.
- Be asynchronous from the client perspective.
- Avoid excessive request/reply round trips for common operations.
- Handle service restarts and unknown methods gracefully where compatibility is expected.
- Avoid putting secrets or personal content into broadcast signals.

Long-running operations MUST return a well-defined operation/job handle and an initial method reply. Completion/failure is then observable through the operation object or targeted signal; a method call MUST NOT be left without its reply indefinitely.

### 4.6 Common D-Bus sender authorization baseline

All privileged interfaces MUST follow [ADR-0040 — D-Bus Sender Authorization and Service Access Control](decisions/ADR-0040-dbus-sender-authorization-and-service-access-control.md), its [machine-readable policy](../interfaces/dbus/authorization-baseline.json) and [human-readable contract](../interfaces/dbus/authorization-baseline.md).

For each method, the receiver derives the actual unique sender and bus/kernel credentials, including Unix UID and SELinux security label where supported. PID is supplementary only. D-Bus routing policy, SELinux MAC and receiver-side method authorization are independent required layers. Each privileged method has an explicit caller-class allowlist in the method-level access matrix; a missing row is deny-by-default.

Application identity is not a method argument. A portal binds the live sandbox caller to the verified Package Manager package/publisher record and bus credentials. The system-service backend then authenticates the portal's own system-bus sender and applies its own method allowlist. A portal grant is scoped to one capability/resource/operation.

Signals, properties, PropertiesChanged and ObjectManager enumeration require explicit publisher/subscriber rules. Sensitive owner data is not placed in broad broadcasts. Per-connection authorization caches are invalidated on sender disappearance, disconnect, bus/service restart, credential or policy change, session binding change and lock-barrier completion. Owner-sensitive operations are rechecked at the protected side-effect/commit boundary.

The initial [D-Bus/SELinux authorization matrix](../interfaces/dbus/dbus-selinux-authorization-matrix.json) covers the initial Identity & Profile, Session Manager and Authentication Service contracts only; it is not a complete inventory of every TALKEN method. New privileged interfaces must add method rows before implementation or exposure.

### 4.5 Client libraries

TALKEN SHOULD provide generated or maintained client libraries for stable service APIs.

Applications MUST use portal-facing libraries. Trusted platform components MAY use internal service libraries where their privilege and API contract permit it.

## 5. Service domains and responsibility map

The services below are logical contracts. The final process count and exact daemons will be defined during implementation and reviewed against security domains. The per-service base-readiness, capability-dependency, degraded-mode and failure-containment contract is maintained in [the canonical readiness matrix](../interfaces/dbus/service-readiness-matrix.json). Logical-service boundaries do not imply one process per feature; process grouping remains a separate security/lifecycle decision.

### 5.1 Platform control and trust

| Logical service | Owns / controls | Primary dependencies |
|---|---|---|
| Identity & Profile Service | Local owner profile, owner lifecycle, profile metadata, and owner-profile-scoped preference records | Protected device state, Key Broker |
| Authentication Service | Credential verification, lock/unlock state, authentication outcomes | Secure key facilities, owner profile |
| Key Broker | Controlled key activation/release and key-state lifecycle; never exports raw keys to apps | Hardware-backed key facilities, storage encryption |
| Permission & Portal Broker | Owner grants, application capability decisions, portal authorization | App identity, SELinux, D-Bus policy |
| Power Manager | Product power profiles, suspend coordination, wakeup policy | Linux PM, power supply, modem/network state |
| Application Lifecycle Manager | App lifecycle policy and coordination | Flatpak, compositor, cgroups v2, Power Manager |
| Notification Service | Notification records, delivery state, lock-screen redaction metadata | Application identity, owner/lock state, portals |
| Alarm Service | Owner alarm schedules, recurrence, minimal BFU trigger metadata and alarm delivery | Device Setup & Lifecycle, Power Manager, trusted clock/RTC and Audio Policy |
| Update & Recovery Manager | Update authorization/status and recovery coordination | RAUC, boot metadata, verified boot |
| Device Configuration Service | Device-wide configuration policy, system defaults, and device-level configuration state; it does not own owner-profile preference records or policies owned by domain services | Identity/Profile, hardware services |
| Diagnostics Service | Bounded system/security diagnostics and health state | systemd/journald, service health interfaces |

Authentication and Key Broker MUST be separate authorization responsibilities even if a prototype initially hosts them in one process. A successful credential check does not by itself authorize an arbitrary caller to read owner data.

**Owner lifecycle coordination:** Device Setup & Lifecycle is a logical orchestration responsibility, not automatically a new daemon. It coordinates first-run enrollment, owner reset, transfer and retirement through the versioned Identity & Profile owner-lifecycle contract. Identity & Profile remains the sole owner of profile metadata; Authentication verifies credentials and lock state; Key Broker owns keys; Session Manager owns the interactive lock/session barrier; Permission & Portal Broker owns grants; each domain service owns its own data. The coordinator owns only a durable cross-service operation journal and workflow state. The Settings UI and trusted shell are clients and cannot directly create/delete owner records or declare lifecycle completion. See [ADR-0036](decisions/ADR-0036-owner-profile-lifecycle-and-identity-service-contract.md) and the canonical [org.talken.Identity1.OwnerLifecycle D-Bus contract](../interfaces/dbus/org.talken.Identity1.OwnerLifecycle.xml).

### 5.2 Communication and connectivity

| Logical service | Owns / controls | Primary integration |
|---|---|---|
| Connectivity Service | Product-level connectivity policy and connection state abstraction | NetworkManager |
| Telephony Service | Modem lifecycle, registration state, SIM status, call sessions, SMS transport coordination, modem error/recovery state | ModemManager and vendor adapter where justified |
| Messaging Service | Durable SMS/MMS records, message state, conversation metadata | Telephony transport, CE owner storage |
| Contacts Service | Authoritative contacts database and contact identifiers | CE owner storage |
| Call History Service | Durable owner call-history records and retention policy | Telephony events, CE owner storage |

The Telephony Service owns modem transport and active call-session state. The Messaging Service owns durable message records. The Contacts Service owns the address book. These data stores MUST NOT be merged merely because their UI is presented together.

SIM and subscriber secrets remain in the modem/SIM trust domain. Applications MUST use the TALKEN services and capability portals, not raw ModemManager APIs or AT commands.

### 5.3 Media, sensors, and device capabilities

| Logical service | Owns / controls | Primary integration |
|---|---|---|
| Audio Policy Service | Product audio modes, call/media/notification routing decisions, audio focus | PipeWire and WirePlumber |
| Camera Service | Camera enumeration, capture-session arbitration, authorization, active-use/privacy state, and lifecycle | libcamera where supported; kernel media/V4L2 |
| Location Service | Location requests, permission, accuracy/availability policy | GNSS/modem/provider adapters; candidate Linux providers |
| Sensor Service | Sensor discovery, sampling policy, buffering, privacy/access mediation | Linux IIO and device-specific drivers |
| Document & Storage Broker | User-selected document access and scoped file handles | Filesystems, portals, owner-data storage |
| Media Library Service | Owner media metadata/index and scoped media selection | Storage, camera, media providers |

A provider library or kernel subsystem does not automatically become a public application API. TALKEN services own authorization, data minimization, and stable product semantics.

### 5.4 Session and user experience

| Logical service | Owns / controls | Primary dependencies |
|---|---|---|
| Session Manager | Owner interactive session and lock/unlock UI lifecycle | Wayland compositor, Identity/Auth |
| Portal Frontend | Application-visible portal endpoints | Session D-Bus, portal backend |
| Application Catalog/Manager | Installed app catalog and user-facing install/update/remove operations | Flatpak remotes, signing trust, Permission Broker |
| Settings UI/API | User-facing configuration operations | Device Configuration and relevant domain services |

The graphical shell and individual applications are clients of the service layer, not owners of device or user-data policy.

## 6. Established platform integrations

The following integrations are accepted as the initial baseline where applicable:

### 6.1 NetworkManager

TALKEN Connectivity Service uses NetworkManager as the connection-management backend for supported Wi-Fi, Ethernet/USB, and mobile broadband interfaces.

The product API MUST normalize connection state, preferred-network policy, airplane mode, and connectivity errors without leaking NetworkManager's full privileged interface to applications.

### 6.2 ModemManager

TALKEN Telephony Service uses ModemManager as the initial host-side modem integration.

The service MUST normalize supported modem capabilities and hide vendor-specific commands. Voice, SMS, emergency calling, audio paths, SIM/eSIM, and operator-specific behavior MUST be validated with a candidate modem and target operators before the modem is accepted.

### 6.3 PipeWire and WirePlumber

PipeWire provides the media graph and data transport. **WirePlumber is selected as the preferred PipeWire session/policy manager** for device handling, stream linking, and client/device permissions.

TALKEN Audio Policy Service owns product-level decisions such as call mode, earpiece/speaker/Bluetooth routing, audio focus, notification ducking, mute state, and lock/emergency behavior. It expresses those decisions through the supported PipeWire/WirePlumber integration; it MUST NOT duplicate the entire media graph or device session manager.

### 6.4 Camera

libcamera is the preferred camera abstraction candidate because it provides a hardware pipeline abstraction over Linux media and V4L2 interfaces. It is **not yet an unconditional platform dependency**: support depends on the selected SoC/ISP, kernel drivers, and vendor pipeline.

If the chosen hardware cannot support libcamera with a maintainable pipeline handler, a documented exception and a new ADR are required.

### 6.5 Sensors

Linux IIO is the preferred kernel-facing subsystem for supported sensors. TALKEN Sensor Service consumes the supported IIO interfaces and exposes product-level data, sampling, and permission policy. Direct sysfs/IIO access by ordinary applications is prohibited.

### 6.6 Updates and service lifecycle

RAUC remains the selected update framework. systemd owns system and user service lifecycle, restart policies, and dependency ordering. D-Bus activation MAY be used for suitable noncritical services; critical boot, security, telephony, and power services MUST have explicit startup/availability policy.

## 7. Data ownership and access policy

Each data owner is authoritative for writes and schema changes.

| Data | Authoritative owner | Access pattern |
|---|---|---|
| Owner profile and profile preferences | Identity/Profile Service | Authenticated internal API |
| Device-wide configuration policy and device-level configuration state | Device Configuration Service | Authorized internal API; policy-specific operations may delegate to the authoritative domain service |
| Credentials and key metadata | Authentication Service / Key Broker | Narrow privileged API; no raw key export |
| App permissions and grants | Permission & Portal Broker | Owner-authorized portal/API |
| Contacts | Contacts Service | Scoped broker methods |
| Messages | Messaging Service | Owner UI and explicitly authorized app methods |
| Active calls and modem state | Telephony Service | Restricted telephony capability |
| Call history | Call History Service | Owner UI and explicit grants |
| Notifications | Notification Service | Submit/query/acknowledge through authorized API |
| Owner alarm schedules and trigger state | Alarm Service | Owner-authorized schedule API; allowlisted minimal BFU trigger state |
| Documents and file selections | Storage/Document Broker | Scoped file handles or document IDs |
| Media metadata | Media Library Service | Scoped media queries/selections |
| Connectivity state | Connectivity Service | Read-only state; privileged mutations brokered |
| Power policy state | Power Manager | Read-only app-visible state; bounded privileged requests |
| Application state/catalog | Application Manager | Signed package and catalog APIs |
| Diagnostic records | Diagnostics Service | Restricted export, redact sensitive content |

The authoritative owner MAY delegate storage operations to a shared storage layer, but schema authority and access policy remain with the logical dataset owner.

**Settings ownership rule:** the Settings UI/API is a user-facing client/facade, not a universal data owner or privileged policy authority. It MUST route each operation to the service that owns the affected data or policy:
- owner-profile-scoped preferences (for example a per-owner shell appearance preference) belong to Identity & Profile Service;
- device-wide configuration policy and device-level configuration state belong to Device Configuration Service;
- connectivity, power, audio, privacy grants, and other domain policies remain owned by their respective authoritative services.

The Device Configuration Service MUST NOT create a second writable copy of owner-profile preference records. A shared UI may display settings from several services, but it MUST NOT bypass their authorization, commit, revocation, or lifecycle contracts. The first P0 settings vertical slice uses one low-risk profile-scoped preference owned by Identity & Profile Service; it does not introduce a separate Settings Service.



### 7.1 Settings routing and profile-preference access contract

The Settings UI may present one coherent settings experience, but each read/write operation MUST retain the authority and authorization of its actual owner:

- **Profile-scoped preference:** Identity & Profile Service owns the record, schema and commit. The profile preference API MUST be narrow and versioned; validate each supported key and value type; bind access to the active owner/profile context; and define typed unavailable, locked, denied, invalid-value and stale-update errors.
- **Device-wide configuration:** Device Configuration Service owns device-wide defaults, policy and device-level configuration state. It MUST NOT keep a second writable copy of owner-profile preference records.
- **Domain setting:** Connectivity, Power, Audio, Camera, Location, Permission/Portal and other domain services remain authoritative for their policies and active state. A Settings screen may request a change, but it MUST NOT treat its local UI state as proof that the domain accepted or applied it.
- **Authentication/key boundary:** Identity & Profile Service MUST NOT verify owner credentials or release encryption keys. Authentication Service owns credential verification and lock/unlock outcomes; Key Broker owns controlled key activation/release. Successful authentication does not grant blanket access to all owner data.
- **Session and storage boundary:** Owner-private profile preferences are unavailable before the first successful owner unlock after boot and follow the owner-data/lock policy. A profile API call MUST derive the authorized active-profile context from trusted system/session state; it MUST NOT trust an arbitrary profile identifier supplied by a caller.
- **Client boundary:** The system shell/Settings UI uses only the documented authorized service APIs. Installable apps do not call the Identity/Profile or Device Configuration system-bus interfaces directly; app-facing access, where allowed, goes through the Permission & Portal Broker and narrowly scoped portals.
- **P0 test boundary:** A synthetic development-owner context MAY be used only in an explicitly test-only P0 configuration. It MUST be separate from production owner enrollment, credential verification and Key Broker release, and MUST NOT be described as proof of BFU/AFU or production authentication.

The exact D-Bus member names, signatures, error names, compatibility rules and introspection XML are maintained under the canonical contract work in [Issue #49](https://github.com/medishen/Talken/issues/49), with owner/profile semantics tracked by [Issue #35](https://github.com/medishen/Talken/issues/35). This section defines the authority invariants; it does not prematurely choose a backing database or storage engine.

## 8. Cross-service workflows

### 8.1 Incoming call

1. Modem reports a call event through ModemManager.
2. Telephony Service validates and updates the active call session.
3. Telephony Service requests the required audio mode from Audio Policy Service.
4. Notification Service presents call UI/alert state according to owner lock state.
5. Session Manager presents the incoming-call surface.
6. Power Manager coordinates display wake and any required CPU wake.
7. Owner action returns through a trusted call-control API to Telephony Service.

The Dialer UI does not directly command ModemManager or manipulate audio devices.

### 8.2 Application requests a contact

1. Application requests a contact operation through the TALKEN contacts portal.
2. Portal identifies the caller and checks app trust and current grant.
3. If necessary, owner selection/consent is requested.
4. Contacts Service returns only the selected/authorized contact fields.
5. The portal returns a scoped result to the application.
6. The app does not receive the full contacts database.

### 8.3 Application requests microphone

1. Application requests microphone access through a portal.
2. Permission Broker checks identity, declared capability, owner grant, device/lock state, and policy.
3. Audio Policy Service coordinates access and exposes only the authorized PipeWire stream.
4. Revocation or lock-state change causes the stream/handle to be revoked or the app to be stopped according to policy.

### 8.4 Connectivity change

1. NetworkManager reports device/connection state.
2. Connectivity Service updates its product-level state and publishes a normalized change.
3. Power Manager and relevant UI/telephony services react to the event.
4. Applications receive only the connectivity state exposed by their permitted API.

## 9. Availability and failure semantics

All service clients MUST assume that a service may be unavailable, restarting, or reporting degraded hardware.

Each service contract MUST define:

- Startup readiness and critical dependencies.
- Whether operations are safe before owner unlock.
- Timeout and cancellation behavior.
- Error mapping for unavailable hardware, permission denial, invalid state, and internal failure.
- Retry/backoff policy and idempotency behavior.
- State resynchronization after service restart.
- Whether last-known state may be cached and how stale it can be.
- User-visible fallback behavior.

Services MUST NOT hold a device in a high-power state indefinitely because a client disappears. Hardware reset/recovery MUST be owned by the relevant subsystem service/driver, not by an arbitrary UI process.

Critical-service failures MUST be isolated so that a camera or media provider crash does not take down telephony, authentication, the shell, or system recovery.

## 10. Privilege and deployment model

The service deployment model has four broad groups:

1. **Early/core system services:** boot, security, key management, update/recovery coordination, power and connectivity control. Run as system services with dedicated identities and strict SELinux domains.
2. **Hardware integration services:** telephony adapters, camera integration, audio policy, sensor/location providers. Use narrowly scoped device access and dedicated security domains.
3. **Owner-data services:** contacts, messaging, call history, profile and document services. Access CE data only when the owner-data state permits it; use restricted identities and APIs.
4. **Session services:** notification, portal frontend, app lifecycle, session/UI coordination. Run with user/session scope where appropriate and broker privileged actions through system services.

The final number of processes and which logical services share a process are implementation decisions. Shared process placement MUST NOT collapse distinct data ownership or authorization requirements.

## 10.1 Application package and runtime authority

Package Manager owns signed package installation records, configured remote trust, app ID, signer key fingerprint, version/ref and commit checksum. A trusted Application Runtime Coordinator (logical responsibility, not an automatic new-daemon requirement) binds each launch to a random runtime-instance ID, the OS install ID, MCS pair, cgroup v2 scope and actual live IPC sender. Permission & Portal Broker owns the grant ledger and prompts; domain services remain authoritative for their own operations/data.

The host UID identifies the owner session and is not unique per app. The trusted runtime/package identity tuple and SELinux MCS/TE label provide app-level attribution. Cgroup v2 is used for resource/lifecycle control and is not sufficient identity evidence. See [ADR-0041](decisions/ADR-0041-application-identity-sandbox-and-permission-grants.md) and the [application identity policy](application-identity-sandbox-permission-policy.md).

The system MUST NOT activate an app unless the signed package, runtime binding, SELinux Enforcing/MCS constraints and private-data label are valid. Permission Broker failures or stale grant state deny sensitive capabilities. Persistent grants are exceptional and explicitly owner-approved. Updates cannot silently widen capabilities; uninstall revokes grants and handles. Retained app data remains quarantined until verified reinstall and trusted migration.

## 11. Observability and diagnostics

Every service MUST expose a minimal health/readiness state to authorized diagnostic tooling.

Diagnostics SHOULD include service version, readiness, restart count, last failure category, dependency availability, and bounded operational counters.

Logs MUST be structured where practical, rate-limited, and redacted. Credentials, keys, message bodies, contact details, location histories, and raw subscriber/device identifiers MUST NOT be logged by default.

Production diagnostics MUST be exportable through an owner-authorized and privacy-aware process.

## 12. Service requirements

- **SRV-001:** Privileged system services MUST use the D-Bus system bus for authorized internal control-plane communication.
- **SRV-002:** Installable applications MUST use session-bus portal APIs and MUST NOT access internal system-service APIs directly.
- **SRV-003:** System-bus method access MUST be authorized using D-Bus policy, Unix credentials, and SELinux policy as appropriate.
- **SRV-004:** Every public TALKEN D-Bus API MUST be versioned from its first release.
- **SRV-005:** D-Bus introspection XML MUST be the canonical machine-readable API contract.
- **SRV-006:** Each sensitive persistent dataset MUST have one authoritative logical owner.
- **SRV-007:** Services MUST define readiness, failure, timeout, restart, and resynchronization behavior.
- **SRV-008:** Long-running operations MUST expose a job/operation handle and a method reply; clients MUST NOT wait indefinitely without a reply.
- **SRV-009:** Services SHOULD use event-driven state publication rather than unnecessary polling.
- **SRV-010:** Logical service boundaries MUST NOT force one process per feature or one monolithic privileged process.
- **SRV-011:** TALKEN Connectivity Service MUST abstract NetworkManager behind a product API.
- **SRV-012:** TALKEN Telephony Service MUST abstract ModemManager and vendor-specific modem protocols.
- **SRV-013:** TALKEN Audio Policy Service MUST coordinate product audio behavior using PipeWire and WirePlumber.
- **SRV-014:** TALKEN Sensor Service SHOULD use Linux IIO interfaces for supported sensors.
- **SRV-015:** libcamera SHOULD be used as the camera abstraction when supported by the selected hardware and maintained pipeline.
- **SRV-016:** Owner-data and device-capability access MUST pass through an authorized broker or owning service.
- **SRV-017:** Services MUST NOT expose raw credentials, owner encryption keys, SIM secrets, or private content through broadcast signals.
- **SRV-018:** Critical service failures MUST be isolated from unrelated platform functions.
- **SRV-019:** Service logs and diagnostics MUST minimize personal data and secrets.
- **SRV-020:** Process grouping MUST preserve data ownership, least privilege, and independently required lifecycle boundaries.
- **SRV-021:** Modem control MUST remain behind TALKEN Telephony Service and ModemManager/vendor adapters; applications MUST NOT access raw modem control ports.
- **SRV-022:** Connectivity Service MUST abstract NetworkManager and coordinate data connections, radio state, roaming policy, and handover without exposing privileged NetworkManager APIs to applications.
- **SRV-023:** Bluetooth control MUST use a trusted system integration boundary; BlueZ is the preferred stack candidate, with audio integrated through PipeWire/WirePlumber where supported.
- **SRV-024:** Location Service MUST normalize provider output and expose source, age, validity, and accuracy metadata with permission-mediated access.
- **SRV-025:** If NFC is selected, raw NFC controller and secure-element access MUST be restricted behind an authorized system broker.
- **SRV-026:** SIM/eSIM profile operations and subscriber identifiers MUST be exposed only to authorized Telephony/Identity workflows and trusted system UI.
- **SRV-027:** Modem and radio firmware/configuration updates MUST follow authenticated platform/vendor update and recovery procedures.
- **SRV-028:** Radio diagnostics MUST redact subscriber, device, network, Bluetooth, and location identifiers by default.
- **SRV-029:** TALKEN Audio Policy Service MUST be the sole product-level authority for audio focus, interruption, route policy, and microphone privacy state.
- **SRV-030:** Telephony Service MUST own modem call state while Audio Policy Service owns host audio routing policy; the two MUST coordinate through a versioned API.
- **SRV-031:** PipeWire MUST provide the userspace media graph and WirePlumber MUST manage device/session policy under TALKEN-specific access rules.
- **SRV-032:** Ordinary applications MUST access audio capture/playback through approved APIs and permission controls; unrestricted raw ALSA and privileged graph/device control MUST NOT be exposed.
- **SRV-033:** Camera Service MUST be the authoritative logical owner of camera enumeration, capture-session lifecycle, arbitration, and active-use state.
- **SRV-034:** Applications MUST access camera capture through a versioned, permission-mediated portal/API and MUST NOT access raw camera, media-controller, ISP, or vendor device interfaces.
- **SRV-035:** Camera Service MUST validate authenticated application identity, owner grants, and device/lock state before creating or continuing capture sessions.
- **SRV-036:** Loss or revocation of camera authorization MUST stop the affected capture session and revoke client access to active streams/buffers.
- **SRV-037:** The system MUST expose active camera use through a system-owned indicator that applications cannot forge or suppress.
- **SRV-038:** Camera Service MUST release capture resources and power references after sessions and isolate camera-provider failures from unrelated critical services.
- **SRV-039:** Sensor Service MUST own physical sensor discovery, normalized measurement/event contracts, sampling arbitration, calibration metadata, and lifecycle.
- **SRV-040:** Location Service MUST own normalized location requests, provider arbitration, source/quality metadata, permission enforcement, and provider lifecycle.
- **SRV-041:** Applications MUST access sensor and location capabilities through versioned permission-mediated TALKEN portal APIs and MUST NOT access raw kernel/provider interfaces.
- **SRV-042:** Sensor and location results MUST expose relevant units, coordinate frames, timestamps, validity, provenance, and accuracy/uncertainty metadata where supported.
- **SRV-043:** Sensor Service MUST arbitrate concurrent sampling requests and enforce rate, duration, batching, background, and wakeup policy.
- **SRV-044:** Location Service MUST distinguish GNSS, network-derived, assisted, and sensor-fused results and MUST NOT present stale or degraded results as fresh precise fixes.
- **SRV-051:** Every privileged D-Bus method MUST have an explicit method-level caller-class allowlist and receiver-side authorization rule; a missing matrix entry means deny.
- **SRV-052:** Privileged service caller identity MUST be derived from the actual unique sender and bus-provided UID/SELinux label; caller-supplied identity arguments are not proof and PID is supplementary only.
- **SRV-053:** D-Bus routing policy, SELinux MAC and receiver-side authorization MUST be applied as independent layers for privileged IPC.
- **SRV-054:** Portals MUST bind app package/publisher identity to the live sandbox caller using trusted Package Manager/runtime metadata and pass only a scoped request to the privileged backend.
- **SRV-055:** Signals, properties and ObjectManager enumeration MUST have explicit authorized publisher/subscriber policy and MUST NOT bypass method-level access control.
- **SRV-056:** Package Manager MUST persist verified Flatpak remote signer, app ID, architecture/ref and signed commit provenance before activation.
- **SRV-057:** Application Runtime Coordinator MUST bind live sandbox instances to install ID, package/signer trust, MCS pair, process scope and actual IPC sender credentials.
- **SRV-058:** Permission & Portal Broker grants MUST be capability-, purpose-, resource-, duration- and install-generation-scoped; receiver services remain authoritative.
- **SRV-059:** Sensitive capability access MUST fail closed when the grant store, caller binding, SELinux enforcement or MCS constraints are unavailable/unknown.
- **SRV-060:** Revocation and uninstall MUST invalidate app grants, broker handles and runtime registration; retained data is quarantined until trusted reinstall migration.
- **SRV-061:** New app capabilities requested by an update MUST remain denied until owner review; signer trust changes require authenticated rotation/review.

## 13. Open decisions and required validation

1. Exact process boundaries and SELinux domains for the logical service inventory.
2. Canonical D-Bus interface XML layout, API review process, and compatibility policy.
3. Portal frontend/backend split and caller identity verification.
4. Detailed owner-data schemas and API contracts for Contacts, Messaging, and Call History.
5. End-to-end telephony/call/audio integration with candidate modem hardware.
6. PipeWire/WirePlumber phone audio policy, Audio Policy Service contracts, and modem audio path.
7. Flatpak portal and SELinux integration on the chosen Yocto release.
8. Camera pipeline availability and libcamera support for the selected SoC/ISP.
9. Location and GNSS provider selection, accuracy, background policy, and privacy.
10. Sensor inventory, IIO driver availability, sampling, and power policy.
11. Service startup ordering, D-Bus activation, and recovery after dependency failure.
12. Service health API, log retention, diagnostic export, and privacy policy.
13. Background event delivery and notification behavior in BFU/AFU.
14. App lifecycle integration with memory pressure, suspend/resume, and telephony events.

## 14. Exit criteria

The service architecture can be promoted to an implementation baseline when:

- Each logical service has a reviewed responsibility, owner, API, and security domain.
- Canonical D-Bus interfaces and portal APIs exist for the first implementation slice.
- Internal system-bus and application portal authorization tests pass.
- A prototype demonstrates an end-to-end incoming call workflow or, before modem availability, a deterministic hardware-independent service simulation.
- Contacts/document access is mediated without exposing owner databases.
- Audio routing and application lifecycle are coordinated through service contracts.
- Service failure/restart tests show isolation and recovery.
- Diagnostics are useful without logging personal content or secrets.
- The process layout has been measured for boot time, RAM, CPU, and idle power.

## 15. References

- [D-Bus Specification](https://dbus.freedesktop.org/doc/dbus-specification.html)
- [D-Bus API Design Guidelines](https://dbus.freedesktop.org/doc/dbus-api-design.html)
- [ADR-0040 — D-Bus Sender Authorization and Service Access Control](decisions/ADR-0040-dbus-sender-authorization-and-service-access-control.md)
- [systemd Service Manager](https://www.freedesktop.org/software/systemd/man/latest/systemd.html)
- [NetworkManager Reference Manual](https://networkmanager.pages.freedesktop.org/NetworkManager/NetworkManager/)
- [ModemManager Reference Manual](https://freedesktop.org/software/ModemManager/doc/latest/)
- [PipeWire Session Manager](https://docs.pipewire.org/page_session_manager.html)
- [WirePlumber Documentation](https://pipewire.pages.freedesktop.org/wireplumber/)
- [XDG Desktop Portal API Reference](https://docs.flatpak.org/en/latest/portal-api-reference.html)
- [libcamera Architecture](https://docs.libcamera.org/master/libcamera_architecture.html)
- [Linux IIO Subsystem](https://docs.kernel.org/driver-api/iio/index.html)
- [05 — Software Architecture](05-software-architecture.md)
- [07 — Security Architecture](07-security-architecture.md)
- [08 — Data and Identity Architecture](08-data-and-identity-architecture.md)
- [09 — Application Architecture](09-application-architecture.md)


## 15. Connectivity policy service contracts

The product-level network security policy is defined in [20 — Connectivity and Network Security Architecture](20-connectivity-and-network-security-architecture.md) and proposed [ADR-0017](decisions/ADR-0017-connectivity-network-security.md). NetworkManager remains the connection manager; Connectivity Service owns policy.

- **SRV-045:** TALKEN Connectivity Service MUST own product-level connection trust, auto-join, metering, app network grant, VPN coordination and hotspot policy.
- **SRV-046:** A privileged firewall policy component MUST apply a single documented host firewall ruleset with controlled atomic updates.
- **SRV-047:** Applications MUST NOT access NetworkManager, firewall administration, route administration or resolver configuration directly.
- **SRV-048:** Resolver and per-link DNS policy MUST have one documented authority and coordinated VPN/split-DNS behavior.
- **SRV-049:** Network credentials MUST be handled by authorized system services and protected credential storage.
- **SRV-050:** Network policy MUST expose explicit degraded/failure state for firewall, DNS and VPN policy enforcement.


## 16. Privacy state and security-event integration

The Permission / Portal Broker publishes authoritative grant and revocation outcomes. Domain services publish attributable active-session state and revocation/teardown outcomes for their own capabilities. The shell consumes these contracts for indicators and dashboard presentation but is not a policy authority.

A restricted security-event component may collect minimized events from services. Privacy access history, security events, diagnostics and analytics remain logically separated, bounded and access-controlled. Events must not contain media, audio, message, clipboard, precise-location or credential payloads.

See [21 — Privacy Controls, Permissions and Security Transparency](21-privacy-controls-permissions-and-security-transparency.md) and ADR-0018 (PROPOSED). Exact D-Bus interfaces, event schema, retention and storage quotas remain OPEN pending implementation design.


## 16. Privacy state and security-event integration

The Permission / Portal Broker publishes authoritative grant and revocation outcomes. Domain services publish attributable active-session state and revocation/teardown outcomes for their own capabilities. The shell consumes these contracts for indicators and dashboard presentation but is not a policy authority.

A restricted security-event component may collect minimized events from services. Privacy access history, security events, diagnostics and analytics remain logically separated, bounded and access-controlled. Events must not contain media, audio, message, clipboard, precise-location or credential payloads.

See [21 — Privacy Controls, Permissions and Security Transparency](21-privacy-controls-permissions-and-security-transparency.md) and ADR-0018 (PROPOSED). Exact D-Bus interfaces, event schema, retention and storage quotas remain OPEN pending implementation design.


## Accessibility provider integration

Accessibility providers (screen reader, speech, Braille and alternative-input adapters) are replaceable components. They do not become authoritative owners of application data, telephony, permissions or audio routing. The system shell coordinates global presentation and settings; Audio Policy Service owns audio routing/priority; Input and compositor policy own focus and dispatch; Power Manager coordinates resource policy. Provider APIs and failure behavior are specified in [22 — Accessibility, Assistive Technology and Inclusive Interaction](22-accessibility-assistive-technology-and-inclusive-interaction.md).


## Locale-neutral service contracts (Stage 23)

System-service APIs MUST remain language-neutral and MUST NOT use translated human-readable strings as machine protocol values. Authoritative services preserve typed domain values and original user content; presentation formatting belongs at the UI/client boundary using explicit locale preferences. Locale or regional hints MUST NOT silently override domain-authoritative telephony, emergency, security or regulatory policy. See Stage 23 for normative requirements.


## 19. Device setup and lifecycle coordination (Stage 24)

A logical **Device Setup & Lifecycle** responsibility coordinates manufacturing/owner-enrollment state transitions, first-run progress, migration/reset/transfer operation handles and cross-service completion. It MUST NOT become the authoritative owner of profile data, credentials, cryptographic keys, SIM/eSIM state or domain records.

It coordinates with:
- Identity & Profile Service for owner profile creation/removal and ownership metadata.
- Authentication Service for owner authorization and BFU/AFU state.
- Key Broker for protected key creation, use, revocation and destruction.
- Update & Recovery Manager for signed recovery, OS restoration and update/reset serialization.
- Connectivity Service and Telephony Service for optional network and subscriber onboarding.
- Contacts, Messaging, Call History and other data owners for import/export/restore.
- Diagnostics Service for bounded, secret-free lifecycle evidence.
- Power Manager for safe long-running operations, interruption and suspend policy.

The coordinator SHOULD be hosted in an existing trusted process when its trust, lifecycle and failure boundaries align; a new daemon is not mandated. APIs MUST be typed, versioned, authorized, idempotent and queryable after client/service restart.

See [24 — Device Setup, Provisioning and Lifecycle](24-device-setup-provisioning-and-lifecycle.md) and ADR-0021 (PROPOSED).


## 20. Service contract, resilience and fault-injection testing (Stage 26)

Every critical logical service contract must be validated for authorization, typed errors, bounds, timeout/cancellation, idempotency, duplicate requests, process restart, dependency loss and client resynchronization. Readiness must be tested as a service contract, not inferred from process existence.

Fault-injection tests must confirm isolation: failure of an optional camera, media or sensor provider must not cascade into authentication, core telephony, recovery or unrelated services. Clients must not mistake stale cached properties for live authoritative state. Progress/operation handles must survive client disconnect and reconnect according to the API contract.

Test procedures, execution metadata and release evidence follow [26 — Testing Strategy, Quality Assurance and Verification Engineering](26-testing-strategy-quality-assurance-and-verification-engineering.md). Issue #54 remains the canonical service readiness/restart/fault work item; ADR-0023 is PROPOSED.


## 21. Health, metrics and diagnostics service contracts (Stage 27)

Every critical logical service SHOULD publish compact, versioned health/readiness information through its existing authorized service contract. Health MUST distinguish process existence from readiness and represent critical dependency state, staleness and degraded/unavailable behavior.

The Diagnostics Coordinator is a logical cross-service collection/export responsibility; it does not become the authoritative owner of service data, security events, privacy history, keys or permission decisions. It queries providers through approved APIs and handles bounded collection, redaction, bundle manifest, authorization, cancellation and expiry.

Service logs use stable event codes and structured fields; metrics use documented units and low-cardinality dimensions. Trace context may cross asynchronous D-Bus operations where enabled, but is bounded and contains no identity or secret data. A telemetry/diagnostic backend failure must never block the service operation.

See [27 — Observability, Diagnostics, Logging and Crash Reporting](27-observability-diagnostics-logging-and-crash-reporting.md), Issue #54 and ADR-0024 (PROPOSED).


## Reliability, resource and persistence contracts

Every logical service shall align its health/readiness, restart, degraded state and dependency recovery with [28 — System Reliability](28-system-reliability-fault-tolerance-and-recovery-engineering.md). Workload latency, resource allocation, backpressure and deferrable work are governed by [29 — Performance and Resource Budgets](29-performance-responsiveness-and-resource-budget-architecture.md). Authoritative state, durable commits and migration semantics are governed by [30 — Storage and Data Integrity](30-storage-persistence-and-data-integrity-architecture.md). These additions do not change the service ownership or D-Bus/portal boundaries accepted in ADR-0007.


## 22. Critical service process isolation and lifecycle (proposed)

The logical-service/process distinction in Section 3.1 remains in force. For the owner-session security path, the proposed process model requires distinct process identities for Identity & Profile Service, Session Manager and Authentication Service, with the trusted system shell outside all three privileged processes. This is a focused security boundary, not a requirement to create a daemon for every logical service. Ownership, startup/readiness, restart invalidation, resource measurement and unresolved platform identities are documented in [service-process-isolation.md](../interfaces/dbus/service-process-isolation.md) and its machine-readable companion. This design is PROPOSED only: exact Unix identities, SELinux domains, systemd activation/dependency details and target resource budgets remain OPEN. No runtime implementation or P0 authorization is implied.


## 23. Critical service lifecycle and readiness contract (proposed)

The critical service lifecycle contract defines the distinction between process liveness, readiness and degraded capability; service-specific prerequisites; dependency-loss behavior; bounded restart and watchdog principles; and graceful shutdown. It explicitly preserves the Identity & Profile interactive lock drain barrier and the existing transaction durability rules. Numeric deadlines, watchdog intervals and exact systemd unit policy remain OPEN until the pinned target profile and measurements exist. See [service-lifecycle-readiness-contract.md](../interfaces/dbus/service-lifecycle-readiness-contract.md) and its machine-readable companion. The contract is PROPOSED and static-only; it does not authorize P0 or claim runtime implementation.
