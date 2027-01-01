# TALKEN Application Identity, Sandbox and Permission Policy

- **Status:** ACCEPTED architecture baseline under [ADR-0041](decisions/ADR-0041-application-identity-sandbox-and-permission-grants.md).
- **Canonical machine-readable policy:** [application-identity-sandbox-permission-policy.json](application-identity-sandbox-permission-policy.json).
- **Package model:** [ADR-0006 — Flatpak baseline](decisions/ADR-0006-flatpak-app-model.md).
- **Caller authorization:** [ADR-0040 — D-Bus sender authorization](decisions/ADR-0040-dbus-sender-authorization-and-service-access-control.md).
- **Privacy identity:** [ADR-0039 — Purpose-scoped identifiers](decisions/ADR-0039-purpose-scoped-device-and-application-identifiers.md).
- **Evidence boundary:** static architecture only; no target Flatpak, MCS or portal runtime qualification is claimed. G0 remains BLOCKED; ADR-0031 remains PROPOSED; P0 remains NOT_STARTED.

## 1. Application identity tuple

No single field identifies or authorizes an app. A live authorization context binds:

| Layer | Authority | Meaning |
|---|---|---|
| Package trust | Package Manager + configured Flatpak remote | App ID, remote ID, verified signing key, arch/ref and signed commit checksum. |
| Installation identity | Package Manager | Random OS-issued ID with at least 128 bits; stable across ordinary updates; new on uninstall/reinstall. |
| Runtime instance | Trusted Application Runtime Coordinator | Random short-lived ID for one sandbox launch/process group. |
| OS confinement | Linux UID/user namespace, SELinux type/MCS range and cgroup v2 scope | Host UID identifies the owner account, not a unique app. MCS labels separate per-install data. Cgroup accounts for and terminates the process group; it is not authorization by itself. |
| IPC connection | Actual unique D-Bus sender + kernel/bus credentials | Live sender, Unix UID and SELinux label; reconnect requires fresh binding. |

A portal derives the app principal from the actual live D-Bus connection and trusted runtime/package-manager record. PID alone, an app-supplied ID, environment variable, manifest metadata or publisher string is not proof.

## 2. Package trust and updates

Production packages come from the configured TALKEN-controlled remote or another explicitly approved remote. Package Manager verifies the remote signing trust and signed repository commit before activation.

The install record stores app ID, remote ID, signer key fingerprint, architecture, branch/ref, signed commit checksum, runtime requirement and declared capabilities. The app ID and desktop developer name are not publisher proof. If one curated remote key signs many apps, the identity proven is the remote trust domain, not an independently verified human publisher for every app.

A same-app, same-signer update may preserve installation identity and existing scoped grants. New permissions require owner approval. Signer/remote changes, revoked keys or invalid commits block activation pending authenticated trust rotation/review.

## 3. SELinux and MCS per-install separation

The first-generation model uses a common confined application process type and a unique MCS category pair per installed app instance:

- Logical process type: talken_flatpak_app_t.
- Logical app-private data type: talken_app_data_t.
- Both types must be placed in the selected policy's MCS-constrained type set.
- Each install receives one unique unordered category pair at s0; its sandbox processes and private data use the same pair. Two different installs receive distinct pairs of equal cardinality.
- The trusted launcher/package manager allocates categories. Apps cannot select, widen or relabel them.
- Type Enforcement separately denies access to other apps, privileged files, device nodes and protected services. MCS is an additional boundary, not a replacement for TE, DAC, D-Bus or receiver authorization.
- Category pool exhaustion denies new activation. No shared-category, s0 or unconfined fallback is permitted.
- Category reuse occurs only after processes, descriptors, handles, mappings and retained data references are gone or the retained data is quarantined.

The logical type names are not implemented policy rules. The exact SELinux policy and category pool are target-specific and must be validated in Enforcing mode. Merely attaching an MCS range to a process or directory is not proof that policy constraints are active.

## 4. Default Flatpak/bubblewrap profile

| Surface | Default |
|---|---|
| Filesystem | Read-only app/runtime/base; only app-private writable state. No host home, arbitrary host paths or other app data. |
| Namespaces | New mount, user, PID and IPC namespaces. Network isolated/disabled unless a separate approved network capability enables it. |
| Devices | No raw device nodes; only narrow platform graphics/input/audio interfaces required by the UI. |
| Processes | No host process enumeration, ptrace or cross-app process control. |
| Syscalls | Flatpak/runtime seccomp baseline plus reviewed TALKEN restrictions. |
| Privileges | no-new-privileges; no ambient/file capabilities, setuid helpers or privilege escalation path. |
| Graphics/audio | Wayland only, no X11; narrow render access; PipeWire/portal-mediated audio. |
| D-Bus | Filtered session bus for the app's own name namespace and approved portals only. No unrestricted session bus or direct system bus. |
| Network | Denied by default; network permission does not imply radio scans, location, tethering or modem control. |
| Resources | cgroup v2 accounting/limits for CPU, memory, pids and I/O. |
| MAC | SELinux Enforcing plus the per-install MCS label. |

A Flatpak manifest or finish-args permission is only a package request, not an owner grant.

## 5. Permission grant model

Permission & Portal Broker owns the grant record; each domain service remains authoritative for its operations and data. A grant is bound to app ID, verified signer trust, per-install ID/generation, capability, purpose, resource, access mode, duration and policy generation.

Grant states are DENIED, PROMPT_REQUIRED, GRANTED, REVOKED, EXPIRED and BLOCKED_BY_POLICY. A grant ID is a record reference, never a bearer token.

Duration classes:
- **One-shot:** one selected resource or operation; default for document/contact/device selection.
- **While-in-use:** foreground session/stream only.
- **Time-bounded:** explicit expiry and resource scope.
- **Persistent:** only for an explicitly reviewed capability where necessary and owner-chosen; not default for camera, microphone, location, contacts or telephony control.

Updates preserve only existing scoped grants for the same verified app and signer. Newly requested capabilities require approval. Signer changes block until trust review. Reinstall creates a new install identity and does not restore grants.

## 6. Revocation, uninstall and retained data

Revocation increments the policy generation, denies new operations, notifies the owning service, invalidates broker handles and stops service-owned streams. An ordinary file descriptor already transferred to an app cannot universally be revoked by Linux; it may remain usable until close/process termination. High-risk access therefore uses broker-owned handles or app termination. The system must not claim universal instant FD revocation.

Uninstall stops processes and revokes grants, portal handles, bus names and runtime registration. App data is deleted by default. If the owner explicitly retains data under ADR-0038, it remains quarantined under its old MCS pair until verified reinstall of the same app ID and signer lineage and a trusted migration/relabel to the new install ID/MCS pair. Grants are never restored.

## 7. Runtime qualification

The JSON registry records TC-APPID-001..012 as planned, not executed. They cover signature/commit trust, runtime binding, update signer changes, UID impersonation, MCS cross-app isolation, host/device/D-Bus access, scoped grants, revocation, uninstall/retention, MCS exhaustion, update rollback and SELinux non-Enforcing/missing constraints.

Tests must use the exact Yocto image, kernel, Flatpak/bubblewrap versions, SELinux policy and portal/runtime implementation. Static tests do not prove runtime isolation or enforcing-mode behavior.
