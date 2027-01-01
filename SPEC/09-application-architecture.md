# 09 — Application Architecture

> **Status:** Draft  
> **Architecture decision:** Flatpak-based application deployment and sandbox baseline  
> **Implementation maturity:** Logical model selected; Yocto, SELinux, and mobile portal integration must be prototyped

## 1. Purpose

This document defines how applications are built, identified, packaged, distributed, installed, launched, isolated, authorized, updated, and removed on TALKEN.

It applies to first-party and third-party user applications. It does not redefine the kernel, system-service, identity, or security architecture; it specifies how applications interact with those systems.

## 2. Design objectives

The application platform MUST:

1. Run native Linux applications with a stable and documented TALKEN API.
2. Prevent applications from freely accessing the host filesystem, other applications, privileged services, or hardware devices.
3. Mediate access to owner data and hardware capabilities through explicit system services.
4. Support independent application updates without requiring a full operating-system update.
5. Keep application identity, publisher identity, and installation identity distinct.
6. Control background work, resource consumption, and wakeups.
7. Provide a credible path for third-party developers without promising Android APK compatibility.
8. Preserve a small, reliable platform that can be maintained by the TALKEN project.

## 3. Application classes

TALKEN defines three classes.

### 3.1 Core platform components

Examples include the launcher, lock screen, system settings required for device administration, compositor, authentication and key services, permission broker, Power Manager, telephony services, update/recovery services, and other privileged system components.

- Installed and updated as part of the signed Yocto system image.
- Owned by the operating-system build and release process.
- May implement privileged services, but MUST still use least privilege and SELinux domains.
- MUST expose narrow APIs rather than granting broad privileges to user-facing applications.
- MUST NOT be treated as trusted merely because they are first-party or included in the image; security policy remains mandatory.

### 3.2 First-party user applications

Examples may include dialer, messaging, contacts, camera, media, files, and other user-facing applications.

- Built as ordinary native applications using the TALKEN application platform.
- SHOULD use the same sandbox and brokered capability model as third-party apps.
- MAY receive specific elevated capabilities only through explicit, reviewable grants tied to package identity and signed publisher identity.
- MUST NOT receive unrestricted root, system-bus, filesystem, or device access merely because they are first-party.

### 3.3 Third-party applications

- Installed and updated independently from the base operating-system image.
- MUST run in an application sandbox.
- MUST use documented TALKEN APIs and capability brokers for sensitive resources.
- MUST be signed and distributed through an explicitly trusted repository or installation authority.
- MUST NOT install drivers, kernel modules, udev rules, system services, or privileged boot components as ordinary applications.

## 4. Packaging and application runtime

### 4.1 Decision: Flatpak baseline

**ACCEPTED:** Flatpak is selected as the initial packaging and sandbox deployment baseline for installable user applications.

Flatpak provides application/runtime separation and default sandbox restrictions. By default, applications do not receive unrestricted host filesystem, network, device-node, process, or system-bus access. Portals provide a defined mechanism for requesting selected host resources. These mechanisms align with TALKEN's least-privilege model.

Flatpak is not a complete mobile operating-system architecture. Its existing ecosystem is primarily desktop-oriented. TALKEN MUST provide its own mobile lifecycle, touch UX, permission policy, and phone-specific system APIs. No assumption is made that desktop portals or desktop application behavior are sufficient.

The selection is conditional on successful integration with the selected Yocto build, SELinux policy, Wayland compositor, and target hardware. If those integrations cannot meet the requirements, a new ADR is required rather than silently replacing the sandbox.

### 4.2 Application runtime

TALKEN SHOULD maintain a versioned Flatpak runtime named **org.talken.Platform**.

The runtime will contain the supported application ABI and shared libraries, including the project-approved Qt 6 / Qt Quick stack and required common dependencies.

- Runtime versions MUST be explicitly versioned.
- Applications MUST declare the runtime branch they require.
- Multiple supported runtime branches MAY coexist during compatibility transitions.
- Application-specific dependencies SHOULD be bundled when they are not part of the approved runtime.
- The runtime MUST NOT expose privileged host APIs or credentials.
- Runtime updates MUST be tested against applications that depend on the affected ABI.

The exact Qt modules, ABI policy, runtime size, and support duration remain open for validation.

### 4.3 Package scope

Flatpak is for user-facing applications and their user-space dependencies. It MUST NOT be used as the deployment mechanism for:

- Kernel or device drivers.
- Bootloader, modem, or other privileged firmware.
- Host system daemons requiring privileged host integration.
- udev rules or host-level systemd units.
- Hardware configuration that belongs in the Yocto image or BSP.

Those components remain part of the system image, firmware lifecycle, or hardware-specific integration.

### 4.4 Application and installation identifiers

Each application MUST have a stable reverse-DNS-style package identifier, for example **org.example.Reader**, bound to its package manifest and verified signing/publisher identity. This is a local sandbox principal only; it is not a network identity or a global device ID.

Each installation additionally receives a cryptographically random identifier with at least 128 bits of entropy. It MUST:
- be visible only to that app's own trusted process context;
- remain stable across ordinary updates of the same installed app;
- be regenerated on uninstall/reinstall by default, even if user data retention is separately selected;
- not be derived from owner ID, device identity, hardware serial, SIM/subscriber, Wi-Fi/Bluetooth identifiers or another app;
- not be enumerable through an app-facing package-list or cross-app identity API.

The package ID is stable across ordinary updates. A publisher/signing-identity change requires the package manager's authenticated migration/rebinding policy and cannot be self-asserted by the app. Changing package identity is a migration, not a routine rename.

No general `GetDeviceId()`, `GetHardwareId()` or `GetSubscriberId()` API is exposed to applications. Hardware MAC/BSSID, IMEI/IMSI/ICCID/EID, cell IDs, physical serial and device certificate/key identifiers remain within their authoritative system/provider domains. See [ADR-0039](decisions/ADR-0039-purpose-scoped-device-and-application-identifiers.md).

## 5. Build and distribution model

### 5.1 Build

Application builds SHOULD use declarative, reviewable manifests and reproducible source references.

Each release MUST record:

- Application ID and version.
- Publisher/signing identity.
- Required TALKEN runtime branch.
- Declared capabilities and permissions.
- Source revision and build inputs.
- Architecture and supported device variants.
- SBOM and vulnerability review evidence appropriate to the release policy.

Release artifacts and repository commits MUST be authenticated. Signing keys MUST remain outside source repositories, application packages, and ordinary build outputs.

### 5.2 Repository trust

**Decision:** The first-generation production image MUST ship with a TALKEN-controlled trusted application remote. No third-party global remote, including Flathub, is enabled by default.

Applications are installable only when their repository and signature chain are trusted by the device. A valid package signature proves authorization by a configured publisher key; it does not prove that the application is safe or non-malicious.

The initial catalog is curated by TALKEN maintainers. Additional publisher authorities or user-added remotes require a separate trust and policy design.

### 5.3 Sideloading and developer mode

Unrestricted installation of arbitrary unsigned native binaries is prohibited in production.

Development builds MAY support a development remote with separate development keys. A development trust anchor MUST NOT be accepted by production devices.

A future owner-facing sideloading flow may be considered, but it MUST preserve signature verification, sandbox restrictions, capability review, and clear trust warnings. Developer mode MUST NOT silently disable application sandboxing.

### 5.4 Storefront

The package and repository architecture is defined here; a full app-store UI, payment system, publisher onboarding process, ratings, and review workflow are not part of this decision.

Whether a first public TALKEN release includes a graphical app catalog or only a curated application manager remains OPEN.

## 6. Sandbox architecture

### 6.1 Default-deny environment

Every installable application MUST run with a restrictive default sandbox.

The baseline MUST provide, where supported and correctly integrated:

- Separate mount, PID, IPC, and network namespaces as appropriate.
- Restricted filesystem view and a private writable application-data area.
- No direct access to other application data.
- No direct access to host device nodes by default.
- No unrestricted host process visibility or ptrace.
- Seccomp syscall filtering.
- No-new-privileges behavior and no application capabilities.
- Restricted session D-Bus ownership and method access.
- No direct system D-Bus access.
- No unrestricted host network access unless explicitly granted.
- Wayland-only graphics access; no X11 compatibility socket exposed to apps.
- Resource limits and accounting through cgroups v2 where supported.
- SELinux enforcement as an additional mandatory access-control layer.

The exact namespace and syscall configuration MUST be tested against the runtime and target kernel. A sandbox flag MUST NOT be assumed effective merely because it appears in a manifest.

### 6.2 SELinux integration

Flatpak/bubblewrap isolation and SELinux are complementary controls.

Production applications MUST remain confined by SELinux. The project MUST validate the SELinux context mapping for individual applications or well-defined application trust classes, including how dynamic application identities are labeled and how portal access is allowed.

A generic unconfined application domain is prohibited. If the chosen Flatpak integration cannot maintain the required SELinux boundary, the integration is not production-ready and must be fixed or reconsidered through an ADR.

The accepted per-install trust-class and MCS model is defined in [ADR-0041 — Application Identity, Sandbox Confinement and Permission Grants](decisions/ADR-0041-application-identity-sandbox-and-permission-grants.md) and the [canonical application identity/sandbox policy](application-identity-sandbox-permission-policy.json). TALKEN uses one confined app process type and a unique MCS category pair per installation, with a separately labeled app-data type. Both types must actually be MCS-constrained in the selected policy; labels without enforcing constraints are not isolation evidence. No unique host UID per app is required or assumed.

### 6.3 Package trust and live runtime identity

Package Manager verifies the configured Flatpak remote trust and signed commit before installation/activation. The install record binds app ID, remote, signer key fingerprint, architecture, branch/ref, commit checksum, runtime version and declared capabilities. If an aggregate remote key signs multiple apps, the trust principal is that remote—not an independently proven human publisher. App metadata such as developer_name is not publisher proof.

Package Manager issues the random OS per-install ID defined by ADR-0039. The trusted Application Runtime Coordinator (a logical responsibility, not a mandatory new daemon) creates a runtime-instance ID and records the actual Flatpak commit, host UID/user-namespace map, cgroup v2 scope, SELinux label/MCS pair and process-instance binding. The portal resolves the live session-bus connection to this record using the actual D-Bus sender, peer credentials and current sandbox/process membership. PID alone is insufficient; stale or ambiguous bindings are denied.

The host UID identifies the owner session, not the app. Flatpak user namespaces and the runtime identity tuple provide the app binding. Cgroup v2 supports accounting/termination but is not an authorization identity. No app can select its MCS pair or claim its own package/signer identity.

### 6.4 Per-installation MCS and app-private data

The common confined application process type and app-private data type are defined in ADR-0041. Each installation receives one unique MCS category pair at sensitivity s0; its processes and private data share that pair. Both policy types must be included in the MCS-constrained type set. Type Enforcement and Unix DAC remain independently required. A distinct pair is allocated for each concurrently retained installation; exhaustion denies activation rather than falling back to shared labels or an unconfined domain. Category reuse is allowed only after processes, handles, mappings and retained data references are gone or the data is quarantined/deleted.

Applications MUST NOT receive unrestricted system-bus access.

Applications SHOULD communicate with TALKEN system capabilities through portal APIs and documented client libraries. The privileged service APIs and logical ownership rules behind those portals are defined in [10 — System Services Architecture](10-system-services-architecture.md). The host portal/backend performs caller identity checks and authorization. A sandboxed app's ability to connect to a D-Bus endpoint is not itself a permission.

Unrelated applications MUST NOT receive one another's private D-Bus names or sensitive message payloads.

The application identity used by a portal is derived from the live caller context: actual session-bus unique sender, bus/kernel credentials and SELinux label, plus the trusted sandbox/runtime mapping to the Package Manager's installed package ID and verified publisher/signing record. The app MUST NOT supply its own package ID, publisher, UID/PID or SELinux label as proof. PID is supplementary only. If the selected runtime cannot reliably bind the live connection to the installed package identity, the portal denies the request rather than falling back to a caller claim.

When a portal calls a privileged backend on the system bus, the backend independently authenticates the portal's unique sender, Unix UID and SELinux label and applies its own per-method caller allowlist. The app receives only the capability-scoped result or resource handle; a portal grant never gives it direct backend credentials or privileged system-bus access. These rules follow [ADR-0040](decisions/ADR-0040-dbus-sender-authorization-and-service-access-control.md).

### 6.4 Brokered host access

The host MUST grant access through narrow brokers or portals rather than broad filesystem/device permissions.

The project will use the XDG Desktop Portal framework where an existing portal meets TALKEN's needs and create TALKEN-specific portal interfaces/backends for phone capabilities that are not adequately covered by existing desktop portals.

The permission broker MUST combine:
- Application ID and verified publisher identity.
- Installed package version and declared capability.
- Current owner permission/grant.
- Relevant device and lock state.
- SELinux and service authorization policy.
- Capability-specific restrictions and audit behavior.

The broker MUST return only the minimum resource handle, data, or operation result required. It MUST NOT expose broad service credentials. The grant record is bound to app ID, verified signer, per-install ID/generation, capability, purpose, resource scope, access mode, duration and policy generation. Grant IDs are record references, not bearer tokens. Grant states are DENIED, PROMPT_REQUIRED, GRANTED, REVOKED, EXPIRED and BLOCKED_BY_POLICY. One-shot, while-in-use and time-bounded grants are preferred; persistent sensitive grants require an explicitly reviewed purpose and owner consent. Every receiver re-checks the live caller and grant scope at the side-effect/commit boundary.

## 7. Capability and permission model

### 7.1 General rules

- Permissions MUST be default-deny for sensitive capabilities.
- Applications MUST declare the capabilities they require.
- The user MUST be able to review and revoke grants.
- Grants SHOULD be scoped to the resource, operation, and duration where practical.
- A grant MUST NOT silently expand from one item to an entire data class.
- First-party status MUST NOT bypass the permission model.
- Permission decisions MUST be persisted securely and bound to application identity.
- Revocation MUST take effect immediately where practical; otherwise, the app or affected service must be restarted or its handle revoked.

### 7.2 Capability classes

| Capability | Default policy | Access path |
|---|---|---|
| App-private storage | Allowed within app sandbox | Private app data directory |
| Shared files/documents | Denied until user selects/grants | Document portal |
| Contacts | Denied | TALKEN Contacts broker |
| Messages and call history | Denied | TALKEN Communication broker |
| Phone/call control | Denied; restricted system capability | TALKEN Telephony API |
| Microphone | Denied | Audio/permission broker and PipeWire |
| Camera | Denied | Camera broker and media pipeline |
| Location | Denied | TALKEN Location broker |
| Bluetooth/NFC | Denied unless required | Connectivity/device broker |
| Nearby Wi-Fi/Bluetooth selection | User-mediated; no raw scan-list access by default | Trusted system selection portal; returns selected result or narrow revocable handle |
| Notifications | Allowed through notification service with content policy | Notification portal/API |
| Network access | Denied by default; app must request it | Sandbox network permission and policy |
| Power/suspend inhibitor | Denied; bounded request only | TALKEN Power Manager broker |
| Device identifiers | Denied | Narrow privileged API only where justified |

The exact permission names, prompt wording, one-time/while-in-use/always behavior, and special first-party capability policy remain OPEN and are tracked in issues.

### 7.3 Sensitive data

Applications MUST NOT receive raw owner databases. Brokers MUST expose operation-specific APIs, such as selecting a contact, rather than unrestricted access to the contacts database where the use case permits.

Messages, call history, SIM/subscriber identifiers, IMEI/IMEISV, IMSI, ICCID, EID, MSISDN, hardware MAC/BSSID, cell IDs, device identity certificates/keys/fingerprints, credentials and owner encryption keys MUST never be exposed to ordinary apps as raw identifiers or secrets. Pairwise remote identity, when later approved, is brokered and scoped per relying party; no general device identity getter exists. See [ADR-0039](decisions/ADR-0039-purpose-scoped-device-and-application-identifiers.md).

### 7.4 Before First Unlock

Applications MUST NOT launch or receive personal data before the owner has completed the first unlock after boot unless they are explicitly designated core platform components with a documented need.

Third-party applications MUST NOT run in BFU by default. Lock-screen notifications and application previews MUST follow the redaction policy defined in the data and identity architecture.

## 8. Application lifecycle

The product defines these logical lifecycle states:

1. **Installed:** package and runtime are verified and available.
2. **Starting:** the application is launched in its sandbox and permissions are revalidated.
3. **Foreground:** the app owns the active user interaction surface.
4. **Background:** the app has no active surface but may perform bounded, authorized work.
5. **Suspended:** app execution is frozen or otherwise quiesced to reduce energy use.
6. **Terminated:** no app process remains; persistent private data remains subject to retention policy.
7. **Updating:** the new package/runtime is verified and installed transactionally.
8. **Removing:** processes are stopped, grants revoked, and app data is removed or retained according to the owner's explicit choice.

The TALKEN application lifecycle service MUST coordinate these states with the compositor, notification service, Power Manager, and permission broker.

### 8.1 Foreground and background policy

- Foreground applications receive the interactive responsiveness budget.
- Background execution MUST be bounded by purpose, duration, and declared need.
- Apps MUST use scheduled or event-driven work instead of continuous polling.
- Arbitrary persistent background daemons are prohibited for ordinary applications.
- Time-sensitive events SHOULD be delivered through brokered notification or event mechanisms.
- Wakeup requests MUST be mediated by the Power Manager and subject to quotas and expiry.
- Calls and other explicitly critical system operations are managed by system services, not by keeping an app process permanently alive.

### 8.2 Resource management

Applications MUST run under resource accounting and limits appropriate to their class.

The platform SHOULD use cgroups v2 for CPU, memory, process, and I/O control where supported. The system MUST protect critical platform services from resource exhaustion by user applications.

Memory pressure, app termination, and restoration behavior MUST be predictable. An app MUST persist user data through documented application storage APIs rather than relying on its process remaining alive.

### 8.3 Application state persistence

The application lifecycle API SHOULD provide a clear notification before suspension or termination when feasible. Applications MUST treat process memory as volatile and persist important user state explicitly.

The system MUST NOT promise that a background application remains resident indefinitely.

## 9. Installation, update, and removal

### 9.1 Installation

Before installation, TALKEN MUST verify:

- Repository and publisher trust.
- Package signature and commit integrity.
- Application ID and version.
- Runtime compatibility.
- Declared capabilities.
- Device/architecture compatibility.
- Available storage and policy constraints.

Installation MUST NOT grant sensitive permissions merely because the package requests them.

### 9.2 Update

Application updates are independent from base OS A/B updates.

- The new package and required runtime MUST be authenticated before activation.
- Update installation SHOULD be transactional so a failed update does not leave a partially installed application.
- Data migration MUST be explicit and versioned.
- An app update MUST NOT silently gain new capabilities. Newly requested permissions require owner review.
- A failed app update SHOULD permit return to the last known-good app version when the deployment mechanism and retained storage allow it.
- Security revocation MUST be able to block a compromised publisher or package version.

### 9.3 Removal

Removing an app MUST terminate its processes, revoke all its grants, remove its package data or retain it only after an explicit user choice, and remove its runtime dependencies only when no remaining app requires them. The runtime coordinator must also remove the install/runtime registry and release the MCS pair only after all processes, descriptors, mappings, portal handles and retained-data references have been resolved. Retained app data is quarantined under the old MCS pair and may be migrated/re-labeled only after a verified reinstall of the same app ID and signer lineage; grants are never restored. Ordinary Linux file descriptors already transferred to an app cannot universally be revoked, so high-risk paths use broker-owned handles or process termination and must not claim universal instant FD revocation.

## 10. Developer platform and API compatibility

TALKEN MUST publish a versioned native application SDK.

The SDK SHOULD provide:

- Qt 6 / Qt Quick UI integration.
- Stable client libraries for TALKEN portals and service APIs.
- Typed capability and permission requests.
- Application lifecycle and state-persistence hooks.
- Notification and file/document access APIs.
- Development tools to inspect manifests, sandbox permissions, logs, and runtime compatibility.
- Test harnesses for portal authorization and lifecycle behavior.

Applications MUST declare the minimum and maximum compatible TALKEN platform API versions. The project MUST document deprecation and migration policy before publishing a stable third-party SDK.

The exact API versioning scheme, supported language bindings, toolchain, emulator, and SDK distribution are OPEN.

## 11. Application security and review

- Application manifests and capability requests MUST be machine-readable and reviewable.
- Release packages MUST be signed by a trusted publisher.
- The TALKEN catalog MUST reject applications with unapproved broad filesystem, system-bus, device, or privileged execution permissions.
- The project SHOULD scan dependencies and generate an SBOM for published applications.
- Vulnerability reports MUST be linked to affected package versions.
- The owner MUST be able to inspect granted permissions and revoke them.
- Critical permission changes MUST be visible before the app update is activated.
- Application crashes MUST NOT compromise system service availability.

A package signature is a statement about package origin/integrity under a configured key; it is not proof that the app is benign.

## 12. Application requirements

- **APP-001:** User-installable applications MUST use the accepted Flatpak deployment baseline unless a later ADR supersedes it.
- **APP-002:** Core privileged platform services and drivers MUST remain part of the Yocto image or firmware lifecycle, not ordinary application packages.
- **APP-003:** The project MUST maintain a versioned org.talken.Platform runtime for supported installable applications.
- **APP-004:** Every application MUST have a stable package ID bound to its publisher/signing identity.
- **APP-005:** Production images MUST trust only explicitly configured TALKEN application remotes by default.
- **APP-006:** Installable applications MUST run in a restrictive default sandbox.
- **APP-007:** Production applications MUST be confined by SELinux in addition to sandbox mechanisms.
- **APP-008:** Application processes MUST NOT have unrestricted system-bus access.
- **APP-009:** Host files, device nodes, network, and sensitive services MUST be unavailable by default unless a specific policy grants access.
- **APP-010:** Sensitive hardware and owner data access MUST be mediated by authorized portal/broker APIs.
- **APP-011:** Permissions MUST be default-deny for sensitive capabilities and revocable by the owner.
- **APP-012:** Third-party apps MUST NOT access raw owner databases or cryptographic secrets.
- **APP-013:** Third-party applications MUST NOT execute in BFU by default.
- **APP-014:** Background work and wakeups MUST be bounded and coordinated by the application lifecycle service and Power Manager.
- **APP-015:** Applications MUST be resilient to suspension and process termination.
- **APP-016:** App installation and update MUST verify signatures and runtime compatibility.
- **APP-017:** App updates MUST NOT silently expand capabilities or permissions.
- **APP-018:** App removal MUST stop processes and revoke grants, with explicit data-retention behavior.
- **APP-019:** Arbitrary unsigned native binaries MUST NOT be installable in production.
- **APP-020:** A stable developer SDK and API compatibility policy MUST exist before public third-party app distribution.
- **APP-021:** Core platform services MUST remain available and protected under application resource exhaustion.
- **APP-022:** Each published application SHOULD include manifest, dependency, and vulnerability evidence.
- **APP-023:** Application microphone capture MUST be permission-mediated, attributable to the requesting application, revocable, and accompanied by a system-owned capture indicator.
- **APP-024:** Applications MUST access camera capture through the authenticated TALKEN camera portal/API; direct raw camera, media-controller, ISP, and vendor device access MUST NOT be granted.
- **APP-025:** Applications MUST access location and sensor capabilities through authenticated TALKEN portal APIs with explicit precision, sampling-rate, duration, foreground/background, and revocation policy; raw kernel/provider interfaces MUST NOT be granted.
- **APP-031:** An application MUST receive only its own random at-least-128-bit per-install identifier; it MUST be stable across updates and regenerated on uninstall/reinstall by default.
- **APP-032:** Applications MUST NOT receive global device IDs, raw hardware/subscriber/radio identifiers, device certificate/key identifiers or another application's package/install identity.
- **APP-033:** Application package identity and publisher/signing identity MUST remain local sandbox attribution and MUST NOT be treated as a remote device identity.
- **APP-034:** Wi-Fi/Bluetooth discovery and selection MUST be mediated by trusted portals; full raw scans and persistent nearby-device histories MUST NOT be exposed to ordinary apps by default.
- **APP-035:** Any approved remote device-authentication use MUST be brokered with a distinct pairwise relying-party-scoped credential; apps MUST NOT receive the root device key/certificate or a global device ID.
- **APP-036:** A portal MUST derive application identity from the actual live sandbox/process/connection context and trusted Package Manager installation metadata; caller-supplied app IDs or publisher claims MUST NOT be trusted.
- **APP-037:** A privileged portal backend MUST independently authenticate the portal's actual system-bus sender, Unix UID and SELinux label and MUST enforce a per-method caller-class allowlist.
- **APP-038:** Applications MUST NOT receive direct privileged system-bus access; portal grants MUST authorize only the named capability, resource and operation scope.
- **APP-039:** Unknown, stale or unresolvable app/process/package bindings MUST fail closed without a fallback to caller-provided identity.
- **APP-040:** Signals, properties and ObjectManager results exposed through portals MUST be limited to the authorized subscriber and data scope; unrelated owner data and sensitive broadcasts are prohibited.
- **APP-041:** Package Manager MUST verify the configured Flatpak remote trust and signed commit before application activation and record the exact app ID, remote signer, architecture, ref and commit checksum.
- **APP-042:** Portal caller identity MUST bind the actual live D-Bus sender and peer credentials to the trusted sandbox/runtime launch record; caller-supplied app ID, publisher or manifest metadata MUST NOT prove identity.
- **APP-043:** TALKEN MUST NOT require a unique host Unix UID per app; host UID identifies the owner account and MUST NOT be treated as the app principal.
- **APP-044:** Each installed app instance MUST receive a distinct MCS category pair applied to its confined process and private data; both SELinux types MUST be MCS-constrained in Enforcing policy.
- **APP-045:** MCS allocation exhaustion, missing constraints, SELinux Permissive/Disabled mode or stale runtime binding MUST deny production app activation/access; no shared-label or unconfined fallback is allowed.
- **APP-046:** App updates by the same verified signer MUST NOT silently widen grants; new capabilities require owner review and signer changes block activation pending trust review.
- **APP-047:** Permission grants MUST bind app ID, verified signer, install ID/generation, capability, purpose, resource, access mode, duration and policy generation.
- **APP-048:** Grant IDs MUST NOT be bearer credentials; receivers MUST re-check live caller and operation/resource scope at the protected side-effect/commit boundary.
- **APP-049:** Revocation MUST deny new operations and stop/revoke service-owned streams/handles where supported; high-risk access MUST NOT depend on unrevocable raw descriptors.
- **APP-050:** Uninstall MUST stop app processes, revoke grants/portal handles and remove runtime identity; retained data remains quarantined until verified same-app/signer reinstall and explicit trusted migration.
- **APP-051:** App reinstall MUST receive a new OS install ID and MCS pair by default; permission grants MUST NOT be restored from retained app data.


## 13. Open decisions and required validation

1. Flatpak + Yocto integration and production maintenance of the required layer/recipes.
2. SELinux labeling and policy integration for per-application sandbox instances.
3. Mobile-compatible xdg-desktop-portal backend and custom TALKEN portals.
4. First-generation app catalog/storefront and publisher onboarding policy.
5. Exact capability names, user prompts, grant duration, and permission-management UX.
6. TALKEN Platform runtime composition, Qt module set, ABI policy, and release support.
7. Native SDK language bindings, API versioning, and development tools.
8. Application lifecycle service and cgroups v2 policy on target hardware.
9. Background notification/event delivery and modem-triggered app behavior.
10. App update rollback, data migration, and publisher revocation policy.
11. Accessibility and UI integration requirements for third-party apps.
12. Web application/runtime support, if any.

## 14. Exit criteria

The application architecture can be promoted to an implementation baseline when:

- A Flatpak app can be built, signed, installed, launched, updated, and removed on a Yocto-based prototype.
- Sandbox defaults block host filesystem, device, process, system-bus, and unauthorized network access.
- SELinux remains enforcing and confines app processes with auditable policy.
- The TALKEN portal/backend supports at least file selection, notifications, and a representative sensitive capability.
- App identity, permission grants, and publisher signatures are verified.
- The foreground/background/suspend/terminate lifecycle works with the Power Manager.
- Resource exhaustion by an app does not take down critical system services.
- App update and permission-expansion behavior is tested.
- A first-party app uses the same brokered API model expected of third-party apps.
- Public distribution is blocked until the SDK, support policy, and security review process are ready.

## 15. References

- [Flatpak Introduction](https://docs.flatpak.org/en/latest/introduction.html)
- [Flatpak Basic Concepts](https://docs.flatpak.org/en/latest/basic-concepts.html)
- [Flatpak Sandbox Permissions](https://docs.flatpak.org/en/latest/sandbox-permissions.html)
- [Flatpak Builder and Repository Signing](https://docs.flatpak.org/en/latest/flatpak-builder.html)
- [XDG Desktop Portal API Reference](https://docs.flatpak.org/en/latest/portal-api-reference.html)
- [OpenEmbedded Layer Index: meta-flatpak status](https://layers.openembedded.org/layerindex/branch/master/layer/meta-flatpak/)
- [Flatpak SELinux policy package](https://packages.fedoraproject.org/pkgs/flatpak/flatpak-selinux/)
- [ADR-0040 — D-Bus Sender Authorization and Service Access Control](decisions/ADR-0040-dbus-sender-authorization-and-service-access-control.md)
- [ADR-0041 — Application Identity, Sandbox Confinement and Permission Grants](decisions/ADR-0041-application-identity-sandbox-and-permission-grants.md)
- [Application identity, sandbox and permission policy](application-identity-sandbox-permission-policy.md)
- [08 — Data and Identity Architecture](08-data-and-identity-architecture.md)
- [07 — Security Architecture](07-security-architecture.md)
- [06 — Power Architecture](06-power-architecture.md)


## 16. Application network permissions

The application network policy remains default-deny as defined by APP-009 and is detailed in [20 — Connectivity and Network Security Architecture](20-connectivity-and-network-security-architecture.md).

- **APP-026:** Application network access MUST be an explicit, attributable and revocable capability.
- **APP-027:** App installation/update MUST NOT silently expand network capability.
- **APP-028:** Applications MUST NOT administer host firewall, routes, DNS, VPN, modem or network configuration.
- **APP-029:** Fine-grained per-app or per-destination enforcement MUST NOT be claimed until app identity attribution and packet enforcement are validated.
- **APP-030:** Background network activity MUST be governed by application lifecycle, owner policy and power constraints.


## 17. Privacy dashboard and permission transparency integration

The Permission / Portal Broker remains the authority for application grants. The system shell and Settings UI MUST NOT independently authorize access or treat a locally stored UI state as enforcement. Domain services must validate grants at operation/session boundaries and report authoritative active-use state.

The owner-facing dashboard, permission lifecycle, capability-specific grant semantics, revocation behavior, clipboard policy and access-history requirements are defined in [21 — Privacy Controls, Permissions and Security Transparency](21-privacy-controls-permissions-and-security-transparency.md). Existing application permissions remain default-deny; declarations and installation do not grant capabilities. App updates must not silently expand grants, and removal revokes all app grants.


## 17. Privacy dashboard and permission transparency integration

The Permission / Portal Broker remains the authority for application grants. The system shell and Settings UI MUST NOT independently authorize access or treat a locally stored UI state as enforcement. Domain services must validate grants at operation/session boundaries and report authoritative active-use state.

The owner-facing dashboard, permission lifecycle, capability-specific grant semantics, revocation behavior, clipboard policy and access-history requirements are defined in [21 — Privacy Controls, Permissions and Security Transparency](21-privacy-controls-permissions-and-security-transparency.md). Existing application permissions remain default-deny; declarations and installation do not grant capabilities. App updates must not silently expand grants, and removal revokes all app grants.


## Accessibility contract

Installable applications MUST expose semantic controls through supported toolkit/Linux accessibility interfaces and MUST NOT require privileged global accessibility access for ordinary operation. An application MUST NOT gain unrestricted cross-app screen observation or input injection by claiming accessibility functionality. TALKEN's accessibility requirements and validation model are defined in [22 — Accessibility, Assistive Technology and Inclusive Interaction](22-accessibility-assistive-technology-and-inclusive-interaction.md).


## Localization and input-method contract (Stage 23)

Applications MUST externalize user-visible strings, declare supported languages and fallback behavior, and use documented platform locale/formatting/input-method APIs. Applications MUST NOT modify global owner locale preferences. Locale-formatted strings are presentation, not canonical application data. IMEs are replaceable providers; composition and secure-field restrictions must be respected. The platform's normative requirements are in [23 — Internationalization, Localization and Regional Adaptation](23-internationalization-localization-and-regional-adaptation.md).
