# ADR-0006 — Flatpak Application Deployment and Sandbox Baseline

- **Status:** ACCEPTED
- **Date:** 2026-12-30
- **Decision owners:** TALKEN project

## Context

TALKEN uses an embedded Linux operating system built with Yocto. It needs a native application model that can be updated independently from the base OS while keeping third-party applications isolated from owner data, privileged services, and hardware.

The product already accepts SELinux as its mandatory access-control framework, a local-first owner model, D-Bus for system services, Wayland for graphics, and Qt 6 / Qt Quick for the initial system UI.

## Options considered

### Install applications as ordinary Yocto packages

This is straightforward for built-in applications and tightly integrates with the immutable OS image. However, it couples application updates to system-image releases and is not an adequate isolation or distribution model for third-party user applications by itself.

**Selected only for core platform components and system services**, not as the user-installable app deployment mechanism.

### Unrestricted native binary installation

This provides maximum compatibility and developer flexibility but offers no dependable default boundary around host files, devices, other processes, or privileged services.

**Rejected** for production.

### OCI containers as the user application model

OCI containers provide useful deployment and process-isolation mechanisms, but a generic container model is not a complete mobile app model. It does not by itself provide the app identity, permission UX, host capability portals, native app lifecycle, or phone-specific resource brokers TALKEN needs.

**Not selected** as the application package/runtime baseline.

### Flatpak

Flatpak combines app/runtime packaging, sandboxing, repository deployment, and a portal mechanism for brokered host access. It is not designed specifically as a mobile operating system application framework and its Yocto/SELinux/mobile integration must be proven.

**Selected as the initial baseline for installable user applications**, conditional on the integration and validation gates in the application architecture.

## Decision

TALKEN adopts a split application deployment model:

1. Core platform components, privileged system services, drivers, and firmware remain in the signed Yocto image or their appropriate firmware lifecycle.
2. First-party user applications and third-party user applications use the Flatpak deployment baseline and the versioned TALKEN application runtime.
3. TALKEN maintains an org.talken.Platform runtime containing the supported Qt 6 / Qt Quick ABI and approved common libraries.
4. Production images trust a TALKEN-controlled application remote by default; no third-party global remote is enabled by default.
5. Applications run with restrictive sandbox defaults and SELinux enforcement.
6. Host files, devices, system services, and sensitive owner data are accessed through XDG portals or TALKEN-specific permission brokers.
7. Applications do not receive unrestricted system D-Bus access.
8. Arbitrary unsigned native binaries and unrestricted sideloading are prohibited in production.
9. Application lifecycle and background work are managed by TALKEN and coordinated with the Power Manager.
10. Android APK compatibility is not part of the initial application platform.

## Rationale

Flatpak provides a practical starting point for native Linux application deployment and sandboxing without coupling every application update to the base OS image. Its default isolation and portal design align with the project’s least-privilege approach.

A product-specific architecture is still required: existing desktop portals do not provide the full phone capability model, and desktop application lifecycle assumptions are not sufficient for a low-power mobile device. TALKEN will define those interfaces and integrate them with its identity, security, and power services.

## Consequences

### Positive

- User applications can be updated independently from the Yocto system image.
- Shared runtimes reduce duplicated libraries and establish an API baseline.
- Application access to host resources is explicit and reviewable.
- Core system services remain under the OS build and release process.
- The project can curate trusted application sources and publisher identities.

### Negative and risks

- Flatpak integration on Yocto requires maintenance and may not be turnkey.
- Per-application SELinux integration requires dedicated engineering and tests.
- Existing XDG portals are desktop-oriented; phone-specific brokers and UX must be implemented.
- Flatpak's storage/runtime footprint and background lifecycle behavior must be measured on target hardware.
- The first-party app ecosystem must be built and maintained by TALKEN.

## Explicitly OPEN

This ADR does not finalize the app-store UI, publisher onboarding model, exact permission prompts, permission grant duration, final Flatpak runtime contents, language bindings, API compatibility duration, mobile portal backend implementation, or app lifecycle service details.

## Validation

A prototype must build and install a signed Flatpak application on the Yocto image; verify sandbox defaults; run with SELinux enforcing; use a TALKEN portal for at least one sensitive capability; demonstrate app updates independent of OS updates; and verify lifecycle/resource management on target hardware.

If Flatpak cannot satisfy these conditions without excessive complexity or weakening the accepted security boundary, a replacement proposal must be recorded as a new ADR.

## References

- [05 — Software Architecture](../05-software-architecture.md)
- [06 — Power Architecture](../06-power-architecture.md)
- [07 — Security Architecture](../07-security-architecture.md)
- [08 — Data and Identity Architecture](../08-data-and-identity-architecture.md)
- [09 — Application Architecture](../09-application-architecture.md)
- [ADR-0002 — Linux-Based Embedded Software Platform](ADR-0002-linux-platform.md)
- [ADR-0004 — Defense-in-Depth Security Baseline](ADR-0004-security-baseline.md)
- [ADR-0005 — Local-First Single-Owner Identity and Data Model](ADR-0005-data-identity.md)
