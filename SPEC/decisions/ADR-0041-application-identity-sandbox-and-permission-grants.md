# ADR-0041 — Application Identity, Sandbox Confinement and Permission Grants

- **Status:** ACCEPTED
- **Date:** 2027-01-01
- **Decision owners:** Repository owner through delegated architecture decision; this ADR does not appoint a Product Owner, Architecture Decision Authority or G0 gate approver.

## Context

ADR-0006 selects Flatpak as the first-generation installable application deployment model. ADR-0039 defines purpose-scoped package and installation identities. ADR-0040 requires portal/backend caller authentication from actual D-Bus sender credentials and receiver-side authorization. TALKEN needs a concrete trust model that binds signed packages to live sandbox processes, isolates app-private data on an SELinux-enforcing embedded Linux platform, and defines grant persistence and revocation.

Flatpak applications normally run under the host user's account while using a user namespace to provide a different view of UID/GID inside the sandbox. Therefore a host Unix UID by itself cannot distinguish one application from another. MCS categories can add a per-installation process/data isolation dimension, but only when the selected SELinux policy actually constrains the relevant process and file types.

## Standards and design basis

- **Flatpak sandbox permissions:** restrictive default filesystem/network/device/process access, filtered session D-Bus and portals for controlled host access.
- **Bubblewrap:** creates a new mount namespace and can use user, IPC, PID and network namespaces. Namespace setup is not a substitute for SELinux or receiver-side authorization.
- **SELinux MCS:** categories are additional non-hierarchical compartments. MCS isolation applies only when the selected policy constrains the relevant types; merely writing an MCS range into a label does not prove isolation. TALKEN requires both Type Enforcement and MCS-constrained types for app processes and app-private data.
- **Flatpak repository signatures:** signed repository commits authenticate the configured repository trust key. If one key signs an aggregate curated remote, that proves the remote trust domain, not an independent cryptographic identity for every human publisher listed in metadata.
- **ADR-0034/0039/0040:** production device identity, purpose-scoped app identity and receiver-authoritative D-Bus sender checks remain separate domains.

## Constraints

- Preserve Flatpak as the accepted package/runtime model unless a new ADR replaces it.
- Preserve the org.talken.Platform runtime compatibility contract and signed TALKEN-controlled remote baseline.
- Preserve SELinux Enforcing as a production requirement. Generic unconfined application domains are prohibited.
- Preserve ADR-0039's random per-install ID, stable across ordinary updates and regenerated on uninstall/reinstall by default.
- Preserve ADR-0040's three independent privileged IPC controls: D-Bus routing policy, SELinux MAC and receiver-side operation authorization.
- Preserve per-domain data ownership and brokered portals. Applications never get direct owner database, Key Broker or privileged service access.
- Do not confuse package ID, publisher label, UID, PID, cgroup, D-Bus sender or MCS category with a complete app identity on its own.
- Do not invent final Unix UID/GID allocations, SELinux type names, category pool size, cgroup names or kernel-dependent launch APIs until the Yocto/kernel/Flatpak profile is pinned.
- Do not claim runtime or production app isolation until enforcing-policy and hostile-app tests pass on the target image.

## Options considered

### Option A — One host Unix UID per installed application

Rejected as the default. Flatpak's normal user installation runs in the user's account and uses namespaces; assigning unique host users adds account and ownership complexity but does not replace sandbox process identity, SELinux, portal policy or sender verification.

### Option B — One SELinux domain type generated per app package

Rejected as the baseline. Dynamically generating and maintaining one policy domain type per downloaded app makes policy generation, update/revocation and long-term policy maintenance brittle. It also does not by itself bind a D-Bus connection to a verified package installation.

### Option C — One generic unconfined app domain and UID-only caller checks

Rejected. It violates the accepted SELinux enforcing and least-privilege boundaries and lets apps sharing the same host user be confused with one another.

### Option D — Verified package trust + per-install identity + runtime binding + common confined SELinux domain with unique MCS pair

Selected. This keeps policy types manageable while using MCS as an additional per-installation separation layer and retaining D-Bus/portal receiver authorization.

## Decision

TALKEN adopts **Option D**.

### 1. Three distinct identity layers

| Layer | Authority | Semantics |
|---|---|---|
| Package trust identity | Flatpak ref, app ID, configured remote identity, verified repository signing key/fingerprint and signed commit checksum | Identifies package trust source and exact deployed content. |
| Installation identity | Package Manager random OS-issued install ID (ADR-0039) | At least 128 bits; stable across ordinary updates; regenerated on uninstall/reinstall. |
| Runtime instance identity | Trusted Application Runtime Coordinator launch record | Random and short-lived for one process/sandbox instance; changes on every launch/restart. |
| OS confinement identity | Host UID/GID, user-namespace UID/GID map, SELinux type and MCS categories, cgroup v2 runtime scope | Host UID identifies the logged-in owner account, not an app. Namespace mapping and MCS label are runtime confinement attributes. Cgroup is lifecycle/resource accounting, not sole authorization. |
| IPC connection identity | Actual unique D-Bus sender and bus/kernel peer credentials (ADR-0040) | Connection-scoped; reconnect requires fresh binding and authorization. |

The full live authorization context binds package trust ID, install ID, runtime instance ID, exact Flatpak commit/ref, actual session-bus sender, peer UID/security label, sandbox process membership and allocated MCS pair. No caller-provided value can substitute for this binding.

### 2. Package and publisher trust

1. Production installation is allowed only from explicitly configured trusted TALKEN application remotes or separately approved sources under repository policy.
2. Package Manager verifies the configured remote's GPG signing trust and the signed repository commit/metadata before activating the package.
3. The immutable install record includes app ID, remote ID, signer key fingerprint, architecture, branch/ref, commit checksum, runtime requirement, declared capabilities and trust-policy generation.
4. The Flatpak app ID is a local package namespace; it is not proof of publisher identity by itself.
5. An app's developer_name, manifest field, desktop metadata, environment variable or UI label is not cryptographic publisher proof.
6. If one curated remote key signs all commits, the verified identity is the TALKEN remote trust domain. TALKEN MUST NOT claim that this is an independent publisher signature for every app. A publisher-specific trust assertion is recorded only when a separate signature/attestation is validated by configured trust policy.
7. Updates with the same app ID and trusted signer lineage may preserve installation identity and MCS pair. Signer changes, missing signatures, revoked keys, unexpected remote changes or invalid commit integrity block activation until an authenticated trust-rotation/review policy succeeds.
8. A newly requested capability during update is not silently granted. The owner reviews the new capability and its purpose before the new version may use it.

### 3. Per-installation identity and runtime binding

- Package Manager generates a random at-least-128-bit install ID during installation. It persists across updates and is regenerated on uninstall/reinstall by default.
- Application Runtime Coordinator is a logical trusted platform responsibility; this ADR does not require a new daemon. It launches the Flatpak sandbox, registers the immutable install record and creates a random runtime instance ID for that launch.
- The trusted launcher/runtime creates the process scope and records the selected Flatpak ref/commit, host UID, user-namespace mapping, cgroup v2 scope, SELinux label/MCS range and process-instance binding.
- A portal maps a live session-bus connection to the runtime record by checking the actual unique sender and bus/kernel peer credentials against the trusted launcher record and current process/sandbox membership. PID alone is insufficient because it can be reused; a process-instance-safe kernel/runtime reference (pidfd where available, otherwise an equally strong validated binding) is used.
- A connection absent from the runtime registry, a stale runtime instance, a mismatched PID/UID/security label, a cgroup/sandbox escape or an unresolvable package/signer binding fails closed.
- Cgroup v2 is used for runtime accounting, limits, lifecycle and group termination. Cgroup membership is not a cryptographic or standalone authorization identity.
- The host Unix UID is generally the owner's session UID shared by multiple Flatpak apps; it MUST NOT be treated as unique application identity. User-namespace UID/GID mappings are recorded and validated but do not replace per-install identity or MCS.

### 4. SELinux trust-class and MCS isolation

The first-generation target is one dedicated **confined application process type** plus a distinct MCS category pair per installed app instance:

- The common process type is a policy-defined TALKEN Flatpak application domain (logical name talken_flatpak_app_t).
- App-private objects use a separate policy-defined data type (logical name talken_app_data_t).
- Both types MUST be included in the selected policy's MCS-constrained type set so category separation is enforced in addition to Type Enforcement and Unix DAC.
- Each installation receives a unique unordered pair of MCS categories at sensitivity s0 (illustrative label form s0:cA,cB). All processes belonging to that installation use the same pair; its private data is labeled with the same pair. Different active installations receive different pairs of equal cardinality so the category sets are not subset/superset aliases.
- The trusted launcher/Package Manager allocates and applies the categories. App manifests and processes MUST NOT select, widen or relabel their own MCS range.
- SELinux Type Enforcement separately denies app access to other app data, raw devices, privileged service files, protected keys, system configuration and unrelated process domains. MCS is an additional boundary, not a replacement for TE, D-Bus or receiver authorization.
- The selected policy must prove that talken_flatpak_app_t and talken_app_data_t are MCS-constrained and that cross-category reads/writes are denied. A label that merely contains categories without applicable constraints is not accepted as app isolation.
- The allocator tracks reserved categories, free pairs and data/handle references. If the validated category pool is exhausted, installation/activation of an additional app is denied. No fallback to s0, shared categories or an unconfined domain is allowed.
- MCS pair capacity and policy mechanics are validated against the actual Yocto SELinux policy. No fixed capacity claim is made in this ADR.
- Removal releases a pair only after app processes have exited, handles/IPC references are invalidated and app data is securely deleted or transferred to a quarantined retention state. Category reuse MUST NOT race with stale processes, file descriptors, mappings or retained app data.

The logical type names above are reserved architecture names, not a claim that the SELinux policy module or file-context rules have already been implemented.

### 5. Default Flatpak/bubblewrap sandbox profile

All installable apps start from deny-by-default. Exact manifest syntax and supported kernel features are validated against the pinned Flatpak/bubblewrap/kernel release, but these security outcomes are normative:

| Surface | First-generation default |
|---|---|
| Filesystem | Read-only app/runtime/base view; only that installation's private data/cache/state directories writable. No host home, arbitrary host path or other app data. |
| Namespaces | New mount, user, PID and IPC namespaces. Network namespace is isolated/disabled unless a separately approved network capability enables a controlled path. |
| Devices | No raw device nodes by default. Only explicitly approved graphics/input/audio interfaces required by the platform UI path are exposed. |
| Processes | No host process enumeration, ptrace or cross-app process control. |
| Syscalls | Flatpak/runtime seccomp baseline plus a reviewed TALKEN restriction set; no unnecessary syscall or namespace expansion. |
| Privileges | No-new-privileges; no ambient/file capabilities, setuid helpers or privilege escalation path. |
| Graphics | Wayland only; no X11 socket. Minimal render interface (such as approved DRM render-node access) is narrowly scoped and tested. |
| Audio | PipeWire/portal-mediated audio and microphone routing; no broad host audio daemon access. |
| D-Bus | Filtered session bus limited to the app's own name namespace and explicitly approved portal names. No unrestricted session bus and no direct system-bus access. |
| Network | Denied by default. An explicit network grant enables only the documented network capability; it does not imply Wi-Fi/Bluetooth raw scan, location, tethering or modem control. |
| Power/lifecycle | Bounded cgroup v2 CPU/memory/pids/io accounting and TALKEN app lifecycle policy; no unbounded wake/suspend inhibition. |
| Kernel MAC | SELinux Enforcing and the per-install MCS label are mandatory in production. |

A Flatpak finish-args/manifest permission is a request in package metadata, not an owner grant or runtime authorization. Package Manager and Permission/Portal Broker enforce the owner's grant and device policy independently.

### 6. Permission grant model

Permission & Portal Broker is the logical grant authority. Domain services remain authoritative for their own data and operations.

Every grant is bound to app ID and verified signer reference, per-install ID and installation generation, named capability and purpose, resource scope, access mode, duration/lifecycle class and permission-policy generation. Grant lifecycle values are DENIED, PROMPT_REQUIRED, GRANTED, REVOKED, EXPIRED and BLOCKED_BY_POLICY. A grant_id is an opaque record identifier, never a bearer credential. A caller-supplied grant ID or allowed=true field is not authority.

Grant durations:
- **One-shot:** one selected resource or operation; default for document/contact/device selection.
- **While-in-use:** active foreground session/stream; ends when owner policy or authoritative service says the app is no longer in use.
- **Time-bounded:** explicit expiry for a specific capability and resource scope.
- **Persistent:** only for an explicitly reviewed capability where persistent access is necessary and the owner intentionally consents. It is not the default for highly sensitive data such as camera, microphone, location, contacts or telephony control.

Updates:
- Same verified app ID and signer lineage preserve only existing scoped grants.
- Newly declared capabilities remain PROMPT_REQUIRED; the new app version cannot use them before review.
- Signer/remote trust change blocks update activation until authenticated trust rotation and owner review; old grants do not automatically transfer to a different publisher.
- App installation ID changes on reinstall; grants are not restored by app data retention.

### 7. Revocation and uninstall semantics

Revocation is a brokered multi-step operation:
1. Increment grant/policy generation and deny new operations.
2. Notify the owning domain service and invalidate broker handles/portal request tokens.
3. Terminate active service-owned streams/sessions (camera, microphone, location, telephony and similar) where the service owns the stream.
4. Close/revoke service-owned descriptors and subscriptions where supported.
5. For an ordinary file descriptor already transferred to an app, Linux cannot universally revoke it. The descriptor may remain usable until close/process termination. High-risk data paths therefore use broker-owned/revocable handles or terminate the app process when required. The system MUST NOT claim universal instant revocation for arbitrary raw FDs.
6. Record bounded local owner-visible audit state without logging resource contents or stable device identifiers.

Uninstall MUST stop app processes and revoke grants, portal handles, bus names and runtime registration. Default behavior deletes app-private data and the install ID. If the owner explicitly elects data retention under ADR-0038, the data is quarantined under its old MCS pair and is not exposed to any app until a later reinstall is verified as the same app ID and trusted signer lineage; a trusted data-migration/relabel operation assigns the new install ID/MCS pair. Old grants are never restored. App-authored identifiers inside retained data remain separate from the OS-issued installation ID under ADR-0039.

### 8. Failure and recovery behavior

- If signature/remote trust, commit integrity, runtime compatibility, app identity, sandbox setup, SELinux label or MCS allocation fails, activation is denied.
- If SELinux is Disabled/Permissive, the required type/range is missing, MCS enforcement cannot be proven or a category pair is exhausted, the app remains not launchable in production.
- If portal caller binding is missing or stale, the portal denies the request; no caller-supplied app identity fallback is allowed.
- If the grant store or Permission Broker is unavailable/unknown, sensitive capabilities remain denied. Previously granted operations are not silently authorized by a stale cache.
- If revocation status is uncertain, new operations are denied. Existing high-risk streams are stopped through the owning service; lower-risk in-flight descriptor limitations are disclosed by their documented lifetime contract.
- If app data is retained on uninstall, it remains quarantined until verified reinstall/migration; retention does not preserve permission grants or runtime identity.

## Consequences

### Positive
- Package trust, app installation, live process instance and OS confinement are independently identifiable and auditable.
- Shared host UID does not collapse app identity; MCS adds per-installation data separation to Type Enforcement and namespace sandboxing.
- The system does not depend on one host UID or dynamically generated SELinux type per downloaded app.
- Permissions are explicit, scoped, lifecycle-bound and receiver-checked.
- Reinstall rotates OS app identity and MCS category pair; old grants are not revived.
- Failed MCS, package or portal attribution denies production activation rather than weakening the boundary.

### Negative and residual risks
- The selected Flatpak/Yocto runtime must be integrated with a trusted MCS category allocator/launcher and SELinux enforcing policy; stock Flatpak alone does not establish TALKEN-specific MCS binding.
- Host UID sharing means process/package binding requires robust runtime registration and receiver-side verification.
- Persistent grants and revocable service handles require domain service work and carefully defined revocation semantics.
- Retained-data migration/relabel adds lifecycle complexity and must be tested before retention is offered in production.
- MCS category range size and available pair capacity depend on the selected SELinux policy; production install quotas must be evidence-based.

## Validation and evidence boundary

The following are **planned, not executed**:
- TC-APPID-001: repository signature/commit verification and rejection of untrusted signer, modified commit and unauthorized remote.
- TC-APPID-002: package ID, publisher/signer reference, architecture, branch, commit checksum and runtime compatibility binding.
- TC-APPID-003: same-signer update preserves install ID/MCS; added capability remains ungranted; signer change blocks activation pending review.
- TC-APPID-004: UID sharing does not allow app A to impersonate app B; runtime registry binds the actual D-Bus sender to the right install/instance.
- TC-APPID-005: two apps use distinct MCS pairs; cross-app data reads/writes and relabel attempts are denied while SELinux is Enforcing.
- TC-APPID-006: app cannot access host files, other app data, raw device nodes, host process state, system D-Bus or ungranted network/device resources.
- TC-APPID-007: app permission grants are default-deny, exact-scope and bound to app install/signer; caller-supplied grant/app IDs do not authorize.
- TC-APPID-008: revocation denies new operations, stops service-owned streams and invalidates handles; raw-FD limitations match the documented contract.
- TC-APPID-009: uninstall deletes app data by default; retained data stays quarantined and is re-bound only after verified reinstall; grants are not restored.
- TC-APPID-010: MCS allocator exhaustion denies activation; no fallback to common s0, unconfined or shared labels.
- TC-APPID-011: app update rollback/failed install leaves prior trusted installation and grants unchanged.
- TC-APPID-012: SELinux Disabled/Permissive, wrong type, missing MCS constraint or label mismatch prevents production app activation.

Evidence requires the exact Yocto image, kernel config/version, Flatpak/bubblewrap/runtime commits, SELinux policy build, remote signer records and test fixture identities. Emulator/static policy tests do not prove target hardware enforcement. No signed Flatpak installation, MCS cross-app denial, SELinux Enforcing result or runtime revocation result is claimed by this ADR.

## References

- [ADR-0004 — Security Baseline](ADR-0004-security-baseline.md)
- [ADR-0006 — Flatpak Application Deployment and Sandbox Baseline](ADR-0006-flatpak-app-model.md)
- [ADR-0038 — Backup, Restore, Reset and Erasure](ADR-0038-portable-backup-restore-and-erasure.md)
- [ADR-0039 — Purpose-Scoped Device and Application Identifiers](ADR-0039-purpose-scoped-device-and-application-identifiers.md)
- [ADR-0040 — D-Bus Sender Authorization and Service Access Control](ADR-0040-dbus-sender-authorization-and-service-access-control.md)
- [Flatpak Sandbox Permissions](https://docs.flatpak.org/en/latest/sandbox-permissions.html)
- [Flatpak Basic Concepts](https://docs.flatpak.org/en/latest/basic-concepts.html)
- [Flatpak Builder Repository Signing](https://docs.flatpak.org/en/latest/flatpak-builder.html)
- [bubblewrap README](https://github.com/containers/bubblewrap)
- [SELinux Project — MLS/MCS](https://github.com/SELinuxProject/selinux-notebook/blob/main/src/mls_mcs.md)
- [container-selinux MCS-constrained type documentation](https://github.com/containers/container-selinux)
- [Red Hat — Using MCS for Data Confidentiality](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/html/using_selinux/using-multi-category-security-mcs-for-data-confidentiality)
