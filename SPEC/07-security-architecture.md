# 07 — Security Architecture

> **Status:** Draft  
> **Architecture decision:** Defense-in-depth Linux security baseline  
> **Implementation maturity:** Logical controls selected; hardware trust anchors and credential model OPEN

## 1. Purpose

This document defines the security boundaries, threat model, trust chain, access-control model, data protection requirements, update integrity, and operational security baseline for TALKEN.

Security is a system property. It covers the boot chain, kernel, services, applications, user data, connectivity, modem, debug interfaces, manufacturing, updates, and recovery.

This is an architecture baseline, not a claim that TALKEN is already secure or certified. Every control requires implementation and verification on selected hardware.

## 2. Security objectives

TALKEN MUST:

1. Boot only software authorized by the device/project trust chain.
2. Detect unauthorized modification of production boot and system software.
3. Prevent an ordinary application or service from freely accessing other services, device nodes, or user data.
4. Protect personal data at rest against an offline attacker when the device is powered off.
5. Authenticate software updates and prevent unauthorized installation.
6. Provide a trusted and recoverable path for security fixes.
7. Minimize privileged code, credentials, debug exposure, and network attack surface.
8. Preserve privacy through explicit access control for sensors, communications, and personal data.
9. Record enough security-relevant events to investigate failures without collecting unnecessary personal content.

## 3. Threat model

### 3.1 In-scope threats

The architecture considers:

- A remote attacker targeting exposed network services or network-facing parsers.
- A malicious or compromised application attempting to access another application's data or privileged system operations.
- A compromised unprivileged service attempting to move laterally across the system.
- A malicious, malformed, replayed, or unauthorized software update.
- An attacker who obtains a powered-off device or offline storage and attempts to read or alter its contents.
- Unauthorized physical access to production debug, bootloader, USB, recovery, or factory interfaces.
- Accidental corruption, interrupted updates, and component failures that could undermine integrity or availability.
- Compromised or vulnerable third-party components in the software supply chain.

### 3.2 Trust assumptions and limitations

The design assumes that the selected SoC's immutable boot ROM, hardware root of trust, production trust anchors, and the project's release-signing process are trustworthy. This assumption must be assessed for each candidate platform.

The cellular baseband/modem firmware is expected to remain vendor-controlled. It is treated as a separate, potentially opaque trust domain. The host must minimize the interface exposed to it and must not grant the modem arbitrary access to application memory or privileged Linux services.

The architecture does not claim complete protection against invasive semiconductor attacks, advanced fault injection, side-channel attacks, compromised manufacturing facilities, malicious silicon, or compromise of the kernel while it is running with access to decrypted user data.

A device that is already unlocked and compromised at kernel or root privilege cannot be assumed to keep its active plaintext data secret from that compromise.

### 3.3 Security boundaries

The following boundaries MUST be explicit:

1. Hardware root of trust → bootloader → kernel and boot artifacts.
2. Verified operating-system image → mutable system state and user data.
3. Kernel and privileged system services → ordinary processes.
4. One application/service security domain → another domain.
5. Application processor → cellular modem/baseband.
6. Trusted update and recovery path → downloaded or externally supplied update content.
7. Production device → factory, debug, and service interfaces.
8. User-authorized data → system services and applications receiving permission to access it.

## 4. Secure boot and system integrity

### 4.1 Chain of trust

**Decision:** Production TALKEN devices MUST use a hardware-rooted verified boot chain wherever supported by the selected SoC.

The intended chain is:

1. Immutable SoC boot ROM verifies the first mutable boot stage using a hardware-protected trust anchor.
2. Each boot stage verifies the next stage before transferring control.
3. Bootloader policy verifies the kernel, device tree, initramfs, and other boot-critical artifacts.
4. The verified boot configuration supplies an authenticated system-root integrity reference.
5. The kernel uses **dm-verity** to verify the read-only root filesystem as blocks are read.

The exact stages, image formats, key storage, and verification mechanism depend on the selected processor and boot ROM.

### 4.2 Read-only system image

The production operating-system root filesystem SHOULD be immutable and integrity-verified. dm-verity is selected as the preferred block-integrity mechanism for the read-only root filesystem, provided the selected boot chain can authenticate the expected root hash.

Mutable configuration, logs, caches, update metadata, and user data MUST be stored separately from the verified system image. Writable system changes MUST NOT silently bypass the integrity boundary.

A verification failure MUST lead to a documented fail-closed or recovery behavior. The user must not be silently placed into an unverified production system.

### 4.3 Boot state

Production devices MUST have a locked boot policy. Unlocking the bootloader, where supported, must be an explicit owner action, visibly change device integrity state, and protect or erase existing user data before allowing untrusted images.

Development devices MAY use development keys and an unlocked bootloader. Development trust anchors MUST NOT be accepted by production devices.

### 4.4 Rollback protection

Production software MUST have an anti-rollback strategy for security-critical boot and system components.

The preferred implementation is a monotonic version or security counter protected by SoC secure storage, RPMB, eFuse, TEE, or another hardware-backed mechanism supported by the selected platform.

The exact storage mechanism and recovery exceptions remain OPEN. A design that merely stores the newest version in an ordinary writable filesystem is not sufficient against an attacker able to roll back that filesystem.

## 5. Update and recovery security

RAUC remains the selected update framework from the software architecture.

- Every production update bundle MUST be cryptographically signed.
- The device MUST verify the bundle against an explicitly provisioned release trust store before installation.
- Update transport security (for example TLS) is supplemental; it MUST NOT replace signature verification.
- Signing private keys MUST NOT be stored in the repository, ordinary build artifacts, or on target devices.
- Release signing SHOULD be performed using an HSM or PKCS#11-capable protected key service.
- Development, test, and production signing authorities MUST be separate.
- Update manifests MUST identify compatible device/hardware variants and the intended component versions.
- Installation MUST target the inactive system slot when using the selected A/B scheme.
- The boot-success and automatic-recovery policy MUST prevent an interrupted or failed update from silently becoming the trusted system.
- Bootloader, recovery image, modem firmware, and other separately updated firmware MUST have an authenticated update path.
- Recovery mode MUST verify the authenticity and compatibility of software it installs.

Key rotation, revocation, compromise response, offline update authorization, and anti-rollback integration MUST be designed before production release.

RAUC signature verification and dm-verity serve different purposes: the former authenticates update bundles before installation; the latter checks read-only system blocks at runtime against an authenticated root hash.

## 6. Mandatory access control and process isolation

### 6.1 SELinux

**Decision:** SELinux is selected as TALKEN's Linux Mandatory Access Control (MAC) framework.

Production builds MUST run SELinux in **Enforcing** mode with a project-maintained policy. Each privileged service MUST have a dedicated security domain and only the permissions required for its function.

A production image MUST NOT ship with SELinux disabled or globally permissive. Permissive mode MAY be used temporarily during development and policy creation, but release acceptance requires enforcing mode and tests that demonstrate expected denials.

The selected kernel and BSP MUST support SELinux. If a candidate platform cannot maintain SELinux support, it requires a documented exception and a new architecture decision; silently substituting weaker defaults is not allowed.

### 6.2 Linux identities and service privileges

- Services SHOULD run under dedicated unprivileged Unix identities.
- Root execution MUST be limited to operations that require it.
- Linux capabilities MUST be minimized and explicitly assigned.
- Services MUST NOT share writable state or credentials without a documented need.
- Privileged operations MUST be exposed through narrow, authenticated service APIs rather than general-purpose shell commands.
- File ownership, POSIX permissions, ACLs, and SELinux policy MUST be used together.

### 6.3 systemd sandboxing

systemd service hardening is selected as an additional defense layer. Each service SHOULD enable the applicable restrictions, such as:

- **NoNewPrivileges=**
- **ProtectSystem=**
- **ProtectHome=**
- **PrivateTmp=**
- **PrivateDevices=**
- **CapabilityBoundingSet=**
- **RestrictAddressFamilies=**
- **SystemCallFilter=**
- **DevicePolicy= / DeviceAllow=**

The exact settings MUST be validated per service. A hardening directive that disables a required protection or is unavailable on the target kernel must be visible in build/test evidence, not assumed effective.

systemd sandboxing does not replace SELinux, kernel hardening, or service-level authorization.

### 6.5 D-Bus sender authorization

The common sender-identity and service-access baseline is [ADR-0040](decisions/ADR-0040-dbus-sender-authorization-and-service-access-control.md), with its [machine-readable policy](../interfaces/dbus/authorization-baseline.json) and [human-readable contract](../interfaces/dbus/authorization-baseline.md).

Every privileged service uses three independent enforcement layers: D-Bus routing policy, SELinux mandatory access control and receiver-side method authorization. The destination service remains authoritative for its own methods. It derives callers from the actual unique D-Bus sender and bus/kernel-provided Unix UID and SELinux security label; PID is supplementary only. Caller-supplied UID/PID/service/app/owner/session/authenticated fields are never identity proof.

D-Bus policy restricts destination/interface/member and well-known-name ownership. SELinux independently constrains process-domain communication and resource access. The receiver applies a per-method caller-class allowlist, current operation/data scope and authoritative owner/session state, then re-checks before a protected side effect or commit. Unknown, stale or unavailable identity/context fails closed.

Installable apps use portal frontends. The portal resolves package/publisher identity from the trusted Package Manager and the sandbox/runtime binding to the actual live caller; it does not trust app-supplied IDs. The privileged backend separately authenticates the portal's own system-bus sender. Signals, PropertiesChanged and readable properties are protected data paths and follow the same subscriber/data-class policy as methods.

### 6.6 Installable application confinement

Installable applications use the Flatpak baseline plus a common confined SELinux application type and a per-install MCS category pair as selected in [ADR-0041](decisions/ADR-0041-application-identity-sandbox-and-permission-grants.md). App-private data has a separate data type with the same per-install MCS pair. Both types must participate in MCS constraints; Type Enforcement and Unix DAC remain separate controls. A category label without active MCS constraints is not accepted as isolation.

The host UID identifies the owner session and is not a per-app security principal. The trusted launcher/runtime binds the app's verified package/signer, install ID, runtime instance, actual D-Bus sender, peer credentials, process membership and MCS pair. cgroups are lifecycle/resource controls, not sole authorization identity.

If the target policy cannot enforce the per-install MCS boundary, SELinux is not Enforcing, the category allocator is exhausted or the caller binding is stale, the app is not launchable/authorized in production. No common-s0 or unconfined fallback is permitted.

### 6.4 Kernel attack-surface reduction

Production kernel configuration SHOULD disable unused protocols, filesystems, drivers, debug facilities, and interfaces. Kernel self-protection features supported by the selected LTS kernel SHOULD be enabled and validated.

Out-of-tree kernel modules MUST be minimized. Production module loading SHOULD be restricted to trusted, authenticated modules where the platform supports module signature enforcement.

## 7. Application security

The application packaging, sandbox, portal, permission, and lifecycle baseline is defined in [09 — Application Architecture](09-application-architecture.md). The service ownership, system-bus boundaries, and privileged backend contracts are defined in [10 — System Services Architecture](10-system-services-architecture.md).

The selected installable-app baseline is Flatpak with restrictive defaults, layered with production SELinux enforcement. Applications MUST NOT receive unrestricted host filesystem, device-node, process, system-bus, or network access by default.

Applications MUST receive owner data and hardware capabilities through authorized portals and TALKEN-specific brokers. The broker MUST validate application identity, publisher trust, capability declarations, owner grants, device/lock state, and SELinux policy.

Production installation of arbitrary unsigned native binaries remains prohibited. Third-party app distribution MUST remain disabled until sandbox, permission, lifecycle, and SELinux integration pass the validation gates in the application architecture.

## 8. Data-at-rest protection and key management

### 8.1 Encryption requirement

**Decision:** All personal user data and sensitive persistent device data MUST be encrypted at rest in production builds.

Encryption MUST cover user documents, messages, contacts, credentials, application-private data, and other sensitive content. Temporary plaintext copies, crash dumps, backups, logs, and caches MUST be included in the data-protection review.

The encryption mechanism MUST use maintained Linux/filesystem/cryptographic components. TALKEN MUST NOT implement its own cryptographic algorithms or key-derivation schemes.

### 8.2 Locked-device behavior

The device must distinguish data required for essential system functions before user unlock from personal data that requires successful user authentication.

**OPEN:** The exact Device-Encrypted (DE) and Credential-Encrypted (CE) filesystem layout and key lifecycle remain platform-dependent. The product-level BFU/AFU model, DE allowlist, owner authentication, and pre-unlock privacy behavior are defined in [08 — Data and Identity Architecture](08-data-and-identity-architecture.md).

fscrypt is the preferred candidate for per-directory/per-user credential-encrypted data where the selected filesystem supports it. Its metadata confidentiality limits and online-attack limitations must be considered. Block-level encryption MAY be needed for additional metadata or partition protection.

### 8.3 Key management

- Device-unique secrets MUST be provisioned per device; factory-wide shared secrets are prohibited.
- Root, boot, update, device-identity, and user-data encryption keys MUST have distinct roles and access policies.
- Long-term private keys MUST NOT be embedded as plaintext in a firmware image or source repository.
- Hardware-backed key storage or derivation through a TEE, secure element, RPMB, or SoC key service SHOULD be used when supported.
- User-data encryption keys MUST be separated from ordinary filesystem permissions and service credentials.
- Key export, recovery, replacement, revocation, and device reset behavior MUST be documented.
- Cryptographic algorithm selection and key sizes MUST follow maintained, reviewed cryptographic standards and the platform's supported implementation; custom cryptography is prohibited.

## 9. Network and communication security

- Production devices MUST expose no unnecessary listening network services.
- Unsolicited inbound traffic MUST be denied by default unless a specific product requirement authorizes it.
- SSH, developer shells, remote debugging, and diagnostic services MUST be absent or disabled in production unless explicitly authorized through a controlled service process.
- Network-facing services MUST run with least privilege and use authenticated, encrypted protocols.
- TLS certificate validation MUST NOT be disabled to work around connectivity problems.
- Secrets and access tokens MUST NOT be logged.
- The modem/baseband interface MUST be isolated behind a narrowly scoped service boundary.
- Modem-originated messages and data MUST be treated as untrusted input.
- Debug and host communication interfaces MUST be tested for unauthorized access and protocol abuse.

## 10. Privacy and sensitive capabilities

The system MUST enforce explicit permission checks for access to sensitive user data and device capabilities.

At minimum, the permission model must address contacts, messages, call history, location, camera, microphone, files, and network access.

The system UI SHOULD provide clear indicators when camera or microphone access is active and a way to review/revoke application permissions.

The project SHOULD minimize telemetry and collect no personal content by default. Diagnostic reports MUST avoid sensitive payloads and provide a clear user-controlled export path.

Whether physical camera/microphone disconnect controls, hardware privacy indicators, biometric authentication, and cloud backup are product requirements remains OPEN.

## 11. Debug, factory, and production lifecycle

Development, factory, service, and production builds MUST have distinct security policies.

Production devices MUST:

- Have no shared default passwords or universal service credentials.
- Restrict or disable JTAG, UART consoles, USB boot, bootloader shell, and debug unlock paths as supported by hardware.
- Use authenticated, logged service authorization for any retained repair interface.
- Avoid exposing signing keys or provisioning credentials to normal factory workstations.
- Receive unique device identity and key material through a controlled provisioning process.
- Erase or cryptographically invalidate user data before reassignment, refurbishment, or ownership transfer.
- Keep production boot trust anchors separate from development trust anchors.

The exact production provisioning process and service/recovery authorization model remain OPEN. Owner profile creation, account reset, export, and ownership-transfer behavior are specified in [08 — Data and Identity Architecture](08-data-and-identity-architecture.md).

## 12. Secure development and software supply chain

The build and release process MUST:

- Pin source revisions and record all external layers and dependencies.
- Produce a machine-readable Software Bill of Materials (SBOM) for each production release.
- Track known vulnerabilities affecting included components.
- Define a security patch and release policy.
- Scan and review third-party components and build inputs.
- Keep release signing credentials outside normal source control and build artifacts.
- Sign release artifacts and preserve verifiable build provenance.
- Review kernel/BSP patches and minimize vendor-only code.
- Record security-relevant configuration changes and test evidence.

The SBOM format, vulnerability severity policy, disclosure process, and supported security-maintenance lifetime remain OPEN and require dedicated decisions.

## 13. Security logging and incident response

Security-relevant events SHOULD include:

- Boot integrity and verification failures.
- Update signature rejection and slot rollback.
- SELinux access denials and policy violations.
- Authentication and permission changes.
- Debug-interface access and service-mode entry.
- Unexpected privilege or service failures.
- Key provisioning and revocation events, without logging secret material.

Logs MUST be bounded, access-controlled, and designed to avoid storing personal content or secrets. The device MUST define how security diagnostics can be exported by the owner or authorized service process.

A documented vulnerability-reporting contact, triage process, severity policy, patch delivery path, and end-of-support policy are required before public release.

## 14. Security requirements

- **SEC-001:** Production devices MUST use a hardware-rooted verified boot chain where supported by the selected platform.
- **SEC-002:** Boot-critical artifacts MUST be authenticated before execution.
- **SEC-003:** The production read-only system root SHOULD use dm-verity or an equivalent authenticated integrity mechanism.
- **SEC-004:** Production boot policy MUST be locked; development trust anchors MUST NOT be accepted by production devices.
- **SEC-005:** Security-critical boot and system components MUST have an anti-rollback strategy.
- **SEC-006:** Production update bundles MUST be cryptographically authenticated before installation.
- **SEC-007:** Release signing keys MUST be isolated from source control, ordinary build artifacts, and target devices.
- **SEC-008:** A/B update and recovery behavior MUST preserve a trusted boot path after interruption or failure.
- **SEC-009:** SELinux MUST be enabled and enforcing in production.
- **SEC-010:** Privileged services MUST run with least privilege and dedicated security domains.
- **SEC-011:** systemd sandboxing SHOULD be applied per service as defense in depth.
- **SEC-012:** Production builds MUST minimize unused kernel features, modules, debug paths, and exposed services.
- **SEC-013:** Personal user data and sensitive persistent device data MUST be encrypted at rest.
- **SEC-014:** Device identity and cryptographic secrets MUST be unique per device and protected from ordinary applications.
- **SEC-015:** Applications MUST use explicit permission-mediated APIs for sensitive resources.
- **SEC-016:** Production network exposure MUST be deny-by-default.
- **SEC-017:** Modem/baseband communications MUST remain isolated behind a narrow, validated host interface.
- **SEC-018:** Debug and factory access MUST be restricted by a documented production policy.
- **SEC-019:** Production releases MUST include an SBOM and vulnerability review evidence.
- **SEC-020:** Security diagnostics MUST avoid exposing secrets or personal content.
- **SEC-021:** TALKEN MUST NOT implement custom cryptographic algorithms or security protocols.
- **SEC-022:** Security-sensitive functions MUST have documented threat assumptions and verification tests.
- **SEC-023:** Camera capture MUST be permission-mediated, denied in BFU, indicated by system-owned active-use UI, and promptly terminated when authorization is revoked.
- **SEC-024:** Location and sensitive/high-rate sensor access MUST be permission-mediated, attributable to authenticated application identity, denied to ordinary apps in BFU, revocable, and privacy-preserving in logs and diagnostics.
- **SEC-040:** Every privileged D-Bus method MUST have an explicit caller-class/method allowlist and receiver-side authorization rule before implementation or exposure.
- **SEC-041:** Privileged D-Bus caller identity MUST be derived from the actual unique sender and bus/kernel-provided UID and SELinux label; PID is supplementary and caller-supplied identity fields MUST NOT be trusted.
- **SEC-042:** D-Bus routing policy, SELinux MAC and receiver-side authorization MUST remain independent enforcement layers; none replaces the others.
- **SEC-043:** Installable app identity used by portals MUST be bound to the live sandbox caller and verified Package Manager publisher metadata, never to a caller-supplied app ID or publisher claim.
- **SEC-044:** D-Bus signals, properties and ObjectManager enumeration exposing protected data MUST have explicit authorized publisher/subscriber rules and MUST NOT bypass method authorization.
- **SEC-045:** Installable application processes and app-private data MUST be confined by Type Enforcement and a per-install MCS category pair in SELinux Enforcing mode.
- **SEC-046:** MCS process/data types MUST be members of the selected policy's MCS-constrained type set; category labels without active constraints MUST NOT be treated as isolation.
- **SEC-047:** Host UID MUST NOT be treated as a unique application identity; package/signer/install/runtime and live sender binding are separate required attributes.
- **SEC-048:** MCS pool exhaustion, missing policy constraints, SELinux Permissive/Disabled mode or stale runtime mapping MUST deny production application activation.
- **SEC-049:** Application package updates MUST preserve trust lineage and must not silently expand grants; signer changes require authenticated review.
- **SEC-050:** App uninstall/reinstall and retained-data migration MUST revoke old grants and rotate install/MCS identity; retained data remains quarantined until verified migration.

## 15. Open decisions and required validation

1. SoC hardware root of trust, boot ROM behavior, secure boot key storage, and attestation capability.
2. Anti-rollback storage and authenticated recovery exceptions.
3. User unlock model and DE/CE data split.
4. Filesystem, fscrypt/dm-crypt use, key derivation, and hardware-backed key integration.
5. Application sandbox/runtime, permissions, and third-party distribution policy.
6. Per-service SELinux policy and production enforcement validation.
7. Device identity provisioning and factory key-management workflow.
8. Debug, repair, and recovery authorization model.
9. SBOM format, vulnerability triage, disclosure process, and patch SLA.
10. Privacy indicators, hardware privacy controls, and biometric authentication scope.
11. Modem/baseband threat review and host interface fuzzing strategy.
12. Security maintenance lifetime and end-of-support handling.

## 16. Exit criteria

The security architecture can be promoted to an implementation baseline when:

- A candidate SoC demonstrates verified boot and a viable anti-rollback mechanism.
- Boot, kernel, system image, update, and recovery trust chains are documented and tested.
- SELinux runs in enforcing mode with service-specific policy.
- Service hardening and privilege boundaries are tested.
- Data-at-rest encryption and key management are demonstrated on target hardware.
- Application isolation and permissions are implemented before third-party installation is enabled.
- Production debug and factory interfaces are locked or authenticated.
- SBOM generation, vulnerability triage, and security update delivery are operational.
- Security tests cover malformed updates, downgrade attempts, permission violations, service compromise, storage extraction, and recovery abuse.

## 17. References

- [Linux Kernel Self-Protection](https://docs.kernel.org/security/self-protection.html)
- [SELinux Architecture — Red Hat Documentation](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/html/using_selinux/getting-started-with-selinux)
- [ADR-0040 — D-Bus Sender Authorization and Service Access Control](decisions/ADR-0040-dbus-sender-authorization-and-service-access-control.md)
- [ADR-0041 — Application Identity, Sandbox Confinement and Permission Grants](decisions/ADR-0041-application-identity-sandbox-and-permission-grants.md)
- [Linux dm-verity](https://docs.kernel.org/admin-guide/device-mapper/verity.html)
- [Linux fscrypt](https://docs.kernel.org/filesystems/fscrypt.html)
- [Linux Kernel Key Retention Service](https://docs.kernel.org/security/keys/core.html)
- [systemd Service Sandboxing](https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html)
- [RAUC — Creating and Verifying Signed Bundles](https://rauc.readthedocs.io/en/latest/using.html)
- [RAUC — Update Integration](https://rauc.readthedocs.io/en/latest/integration.html)
- [Verified Boot and Rollback Protection — Android Open Source Project](https://source.android.com/docs/security/features/verifiedboot)


## 18. Trusted hardware and key management

The detailed trust-boundary, key hierarchy, Key Broker, TEE, Secure Element, biometric, attestation, provisioning and validation architecture is defined in [19 — Trusted Hardware and Key Management Architecture](19-trusted-hardware-and-key-management-architecture.md), with proposed [ADR-0016](decisions/ADR-0016-trusted-hardware-and-key-management.md).

- **SEC-025:** Device identity keys MUST be unique per device and hardware-protected/non-exportable where supported and verified.
- **SEC-026:** Long-lived private keys and root secrets MUST NOT be stored in source control, ordinary build artifacts, application packages or logs.
- **SEC-027:** Key operations MUST be mediated by an authenticated Key Broker or equivalent trusted boundary.
- **SEC-028:** Hardware-backed and software-only protection MUST be distinguishable; sensitive operations MUST NOT silently downgrade.
- **SEC-029:** Production provisioning MUST NOT use fleet-wide private device keys or universal factory credentials.
- **SEC-030:** TEE, SE, biometric and attestation claims MUST be limited to capabilities demonstrated on the exact hardware/firmware.
- **SEC-031:** Key metadata and lifecycle events MUST be protected and auditable without exposing key material.
- **SEC-032:** Trusted input/display or biometric capture claims MUST require complete-path protection and validation.


## 19. Connectivity and network security

The detailed host firewall, app network access, DNS, VPN, Wi-Fi trust, hotspot, credential and network privacy architecture is defined in [20 — Connectivity and Network Security Architecture](20-connectivity-and-network-security-architecture.md) and proposed [ADR-0017](decisions/ADR-0017-connectivity-network-security.md).

- **SEC-033:** Production networking MUST deny unsolicited inbound traffic by default for IPv4 and IPv6.
- **SEC-034:** Network policy MUST prevent privileged service and debug exposure on untrusted interfaces by default.
- **SEC-035:** VPN kill-switch and strict encrypted-DNS modes MUST NOT silently fall back to unprotected traffic.
- **SEC-036:** Network credentials and private keys MUST be protected from ordinary applications and excluded from logs/diagnostics.
- **SEC-037:** Hotspot/tethering MUST isolate clients from host control planes and unrelated interfaces by default.
- **SEC-038:** Network diagnostics MUST minimize metadata and require explicit time-bounded owner action for packet capture.
- **SEC-039:** Connectivity transitions MUST preserve firewall/VPN policy across IPv4, IPv6, handover, suspend/resume and modem reset.


## 20. Privacy controls and security transparency

Stage 21 defines the owner-facing privacy layer over the existing security architecture. The Privacy Dashboard and shell are presentation/control clients, not enforcement authorities. Permission / Portal Broker remains authoritative for application grants; domain services remain authoritative for actual resource use. Privacy access history, security events, diagnostics and analytics MUST remain separated and metadata-minimized.

BFU/AFU behavior and the DE/CE boundary are unchanged. See [21 — Privacy Controls, Permissions and Security Transparency](21-privacy-controls-permissions-and-security-transparency.md), ADR-0018 (PROPOSED), and requirements PRV-001..PRV-012, PER-001..PER-007, IND-001..IND-005, CLIP-001..CLIP-004 and SEV-001..SEV-005.


## 20. Privacy controls and security transparency

Stage 21 defines the owner-facing privacy layer over the existing security architecture. The Privacy Dashboard and shell are presentation/control clients, not enforcement authorities. Permission / Portal Broker remains authoritative for application grants; domain services remain authoritative for actual resource use. Privacy access history, security events, diagnostics and analytics MUST remain separated and metadata-minimized.

BFU/AFU behavior and the DE/CE boundary are unchanged. See [21 — Privacy Controls, Permissions and Security Transparency](21-privacy-controls-permissions-and-security-transparency.md), ADR-0018 (PROPOSED), and requirements PRV-001..PRV-012, PER-001..PER-007, IND-001..IND-005, CLIP-001..CLIP-004 and SEV-001..SEV-005.


## 21. Device setup, reset and ownership lifecycle (Stage 24)

Device manufacturing provisioning and human owner enrollment MUST remain separate trust ceremonies. Production provisioning establishes unique device identity and authenticated trust state; it MUST NOT place release-signing secrets or universal factory credentials on target devices.

First-run owner setup MUST verify boot integrity and provisioning state, remain usable offline, initialize the protected owner-data path through Authentication Service and Key Broker, and commit owner enrollment atomically. Interrupted setup and reset operations require idempotent, fail-safe recovery.

Owner-data reset, factory reset, OS recovery, bootloader unlock, ownership transfer and retirement MUST be distinct operations with explicit authorization and data/key consequences. Following a committed reset, loss of power or process failure MUST NOT restore access to prior owner data. Recovery MUST authenticate installed artifacts and MUST NOT bypass BFU/AFU or provide a universal owner-data unlock path.

Secure erase claims MUST be bounded by evidence for the chosen storage, filesystem, encryption and key-provider design. Software MUST NOT claim that file/partition overwrites sanitize every physical flash cell without supporting device-specific evidence. Service mode MUST NOT grant technicians implicit access to owner data.

See [24 — Device Setup, Provisioning and Lifecycle](24-device-setup-provisioning-and-lifecycle.md), [19 — Trusted Hardware and Key Management](19-trusted-hardware-and-key-management-architecture.md), ADR-0021 (PROPOSED), and Issues #30, #31, #34 and #39.


## 22. Build and release supply-chain security (Stage 25)

The build/release pipeline is part of TALKEN's trusted computing and software supply chain. It MUST pin and record source/layer/toolchain inputs, validate external source checksums, isolate untrusted builds, generate SBOM/license/vulnerability evidence, and preserve verifiable build provenance.

Untrusted pull-request code and ordinary CI workers MUST NOT access production signing keys, factory credentials, device identity provisioning or production release environments. Workflow permissions must be least-privilege; third-party Actions/workflows and build environments must be immutably pinned or locked. Build workers and caches must be isolated across trust domains.

Production signing MUST be separated from compilation and testing. Device update bundles must be signed under the production trust policy and independently verified before publication. SBOM, provenance attestation, reproducibility comparison and RAUC signature are different controls and MUST NOT be treated as interchangeable.

See [25 — Build System, CI/CD, Reproducible Builds and Release Engineering](25-build-system-ci-cd-reproducible-builds-and-release-engineering.md), ADR-0022 (PROPOSED), and Issues #32, #34, #139..#142.


## 23. Security verification and test integrity (Stage 26)

Security claims must be verified with positive and negative tests at the layer that enforces the control. Required classes include boot/update/recovery trust, SELinux and service identity isolation, app sandbox/portal denial, BFU/AFU data protection, key authorization/provider failure, network IPv4/IPv6 exposure, permission revocation, privacy indicator accuracy, secret minimization and lifecycle interruption.

Test code, test images, emulators, HIL controllers and test credentials are part of the trusted engineering environment. Untrusted changes MUST NOT gain production signer or provisioning access; test-only permissive policies and debug instrumentation MUST NOT leak into production images. Test findings and evidence must be tied to exact artifact and hardware identities.

The shared test and release-gate policy is defined in [26 — Testing Strategy, Quality Assurance and Verification Engineering](26-testing-strategy-quality-assurance-and-verification-engineering.md), coordinated with Stage 25 and Issues #34 and #120. ADR-0023 remains PROPOSED.


## 24. Observability, crash and diagnostic-data security (Stage 27)

Operational logs, security events, privacy access history, metrics, traces, profiles, crash records and diagnostic bundles MUST remain purpose- and access-separated. Sensitive data MUST be excluded at the source; post-collection redaction is only defense in depth.

Secrets, credentials, keys, owner content, precise location, biometric material, subscriber identifiers and raw memory MUST NOT enter default diagnostic signals. Ordinary apps cannot read system/kernel logs, other apps' logs, crash records or diagnostic bundles. BFU/AFU and DE/CE protections apply to diagnostic collection and display.

Raw production core dumps are not persisted by default. Diagnostics exports are owner-initiated, previewed, authorized and protected; automatic cloud upload or hidden support access is not introduced. Persistent diagnostic storage, symbols, crash metadata and export bundles require access control, minimization, bounded retention and integrity protection.

See [27 — Observability, Diagnostics, Logging and Crash Reporting](27-observability-diagnostics-logging-and-crash-reporting.md), ADR-0024 (PROPOSED), OBS-007..OBS-020 and OBS-028..OBS-040.


## Recovery, storage and regulatory integration

Recovery behavior must preserve the trust boundaries in this document. [28 — System Reliability](28-system-reliability-fault-tolerance-and-recovery-engineering.md) separates restart, rollback, repair and destructive reset; [30 — Storage and Data Integrity](30-storage-persistence-and-data-integrity-architecture.md) defines key-unavailable, corruption and erase semantics without automatic data reinitialization. [32 — Product Safety and Regulatory Readiness](32-product-safety-regulatory-and-compliance-readiness.md) adds date-aware cybersecurity and product-safety obligations, while [34 — Prototype Readiness](34-prototype-readiness-and-architecture-baseline.md) confines test keys and permissive debug policies to development.


## 25. System-wide security threat model and trust-boundary register

The companion [System-wide Security Threat Model](system-security-threat-model.md) converts the security baseline into an asset inventory, 13 trust boundaries, a STRIDE-oriented threat register, qualitative impact prioritization, control references, residual-risk notes and planned verification scenarios. It spans boot, updates, keys, kernel, privileged services, applications, modem/baseband, networks, storage, supply chain, factory/debug, privacy and recovery.

The register does not create a second set of normative security requirements and does not promote any proposed architecture choice to ACCEPTED. SPEC/07 remains normative. Threat severity is qualitative and must be reassessed when a target SoC, modem, build/release environment and production exposure are known. Documented controls are not verified controls: runtime, target-hardware and independent assessment evidence remain separate assurance levels.

The current register is an architecture artifact only. No penetration test, runtime enforcement, candidate-hardware validation or independent security audit is claimed. Threat-specific owners must be assigned by the formally identified architecture/security authority; no individual owner is inferred here. G0 remains BLOCKED, ADR-0031 remains PROPOSED and P0 remains NOT STARTED.


## 26. System data-flow and attack-surface mapping

The companion [System Data-Flow and Attack-Surface Map](system-data-flow-and-attack-surface-map.md) maps 37 logical data/control flows and 30 attack-surface entries across boot, build/release, provisioning, identity, applications, IPC, telephony, networking, media, sensors, input, USB, power, storage, updates, recovery and diagnostics. It records data sensitivity classes, trust-boundary crossings, authorization authority, ingress validation, persistence, logging/export, failure behavior and feature applicability.

This map supplements rather than replaces SPEC/07, SPEC/08, SPEC/09, SPEC/10 and the domain specifications. The paths are architecture-level, not observed implementation call graphs or traffic captures. Candidate physical transports are not selected interfaces. Optional radios, camera, NFC, location, sensor and USB capabilities remain conditional on product scope and hardware validation.

Static consistency is checked by `tests/test_system_data_flow_map.py` and mapped through `TC-FLOW-001` to SEC-022. The 24 `TC-FLOW-RT-001..024` scenarios remain planned, not implemented or executed. No runtime flow observation, hardware probe, fuzzing, penetration test or independent review is claimed. G0 remains BLOCKED, ADR-0031 PROPOSED and P0 NOT STARTED.


## 27. Security control allocation and verification matrix

The companion [Security Control Allocation and Verification Matrix](security-control-allocation-and-verification-matrix.md) allocates 24 logical controls across all 20 threat scenarios, 37 data/control flows and 30 attack-surface entries. Each allocation identifies the logical enforcing owner, receiver-side enforcement point, existing requirement references, linked planned verification scenarios, dependencies and evidence needed for acceptance.

The matrix does not duplicate or replace SEC/TRUST/KEY/domain requirements. It does not promote a documented control to an implemented or verified state. All 24 controls remain `NOT_IMPLEMENTED` and `NOT_RUN`; approval remains `AWAITING_FORMAL_REVIEW`. Its static consistency test is `tests/test_security_control_allocation.py`, mapped as `TC-CTRL-001` to SEC-022/TST-035/TST-040. Planned runtime tests remain sourced from the threat model and flow map; they are not executed by this stage.

GATE-SEC-01 allocation is documented but formal approval remains blocked by G0. GATE-SEC-02..05 have not started. G0 remains BLOCKED, ADR-0031 remains PROPOSED and P0 remains NOT STARTED.


## 28. Security implementation roadmap and gate-controlled execution

The companion [Security Implementation Roadmap](security-implementation-roadmap.md) decomposes the 24 allocated security controls into 17 work packages with canonical issue links, dependency order, entry gates, activities, Definition of Done and evidence requirements. It distinguishes G0 preparation, P0 host/QEMU, P1 candidate-board, P2 integrated-handset and P3 production-intent work.

The roadmap is planning only. G0 remains BLOCKED pending #164/#165; ADR-0031 remains PROPOSED and P0 remains NOT STARTED. Before G0, only documentation, architecture review, dependency preparation and static consistency work are permitted. Product builds, runnable product images and P0 qualification must not start. Work-package owners remain role-level and UNASSIGNED until actual maintainers and authorities are recorded.

Its static consistency test is `tests/test_security_implementation_roadmap.py`, mapped as `TC-ROADMAP-001` to SEC-022 and TST-032/TST-033/TST-035/TST-040. This verifies the planning graph and traceability; it does not implement or verify security controls.


## 29. H1 requirement review and explicit control crosswalk

The companion [H1 Security Requirement Review and Control Crosswalk](h1-security-review-and-gap-review.md), tracked in [#170](https://github.com/medishen/Talken/issues/170), evaluates the current 570 H1 triage rows against explicit requirement IDs/ranges in the Security Control Allocation Matrix. It finds 341 rows with an explicit logical control reference and 229 without one. The row-level CSV links explicit matches to their existing threat, planned verification, data-flow and attack-surface references; it does not infer links from keyword similarity. The 229 unmatched rows require domain-owner/QA disposition, not automatic control assignment.

This is a documentation and static-consistency artifact only. The 24 controls remain NOT_IMPLEMENTED, NOT_RUN and AWAITING_FORMAL_REVIEW; the linked runtime scenarios remain PLANNED_NOT_EXECUTED. H1 is a heuristic review tier, not an approved risk rating. G0 remains BLOCKED, ADR-0031 PROPOSED and P0 NOT STARTED.


## 30. Corrected H1 crosswalk and hardware-domain assurance routing

The H1 triage input boundary was corrected to exclude domain labels and to separate safety, security, data, connectivity and power/performance signals. The rebuilt [H1 Security Requirement Review and Control Crosswalk](h1-security-review-and-gap-review.md) now covers 414 H1 rows: 268 have explicit requirement references in the control matrix and 146 do not. The crosswalk is a planning reference, not a security coverage rate.

The [Hardware-Domain H1 Gap Review and Assurance Routing](hardware-h1-subsystem-review-and-assurance-routing.md) identifies 48 hardware-domain H1 rows without an explicit SCA reference and routes them to 15 security-control candidate reviews, 23 safety/regulatory/physical reviews, 8 functional/platform integration reviews and 2 power/performance reviews. Candidate SCA references are not applied automatically. All control and gate evidence boundaries remain unchanged; G0 BLOCKED, ADR-0031 PROPOSED and P0 NOT STARTED.


## 30. Corrected H1 crosswalk and hardware-domain assurance routing

The H1 triage input boundary was corrected to exclude domain labels and to separate safety, security, data, connectivity and power/performance signals. The rebuilt [H1 Security Requirement Review and Control Crosswalk](h1-security-review-and-gap-review.md) now covers 414 H1 rows: 268 have explicit requirement references in the control matrix and 146 do not. The crosswalk is a planning reference, not a security coverage rate.

The [Hardware-Domain H1 Gap Review and Assurance Routing](hardware-h1-subsystem-review-and-assurance-routing.md), tracked in [#171](https://github.com/medishen/Talken/issues/171), identifies 48 hardware-domain H1 rows without an explicit SCA reference and routes them to 15 security-control candidate reviews, 23 safety/regulatory/physical reviews, 8 functional/platform integration reviews and 2 power/performance reviews. Candidate SCA references are not applied automatically. All control and gate evidence boundaries remain unchanged; G0 BLOCKED, ADR-0031 PROPOSED and P0 NOT STARTED.
