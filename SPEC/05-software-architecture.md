# 05 — Software Architecture

> **Status:** Draft  
> **Architecture decision:** Linux-based embedded smart-phone platform  
> **Implementation baseline:** Selected software stack below; hardware compatibility validation remains OPEN

## 1. Purpose

This document defines the software architecture and the initial platform decisions for TALKEN.

The goal is to deliver a maintainable smart-phone software platform with a distinctive TALKEN user experience, low idle and background power consumption, strong security boundaries, and a high degree of project control.

## 2. Accepted architecture

TALKEN will use:

- The **Linux kernel** as its operating-system kernel.
- A **custom embedded Linux distribution built with Yocto Project / OpenEmbedded**.
- **systemd** for system and service lifecycle management.
- **Wayland** as the display-server protocol and compositor architecture.
- **Qt 6 / Qt Quick (QML)** as the initial native UI technology.
- **D-Bus** for system-service IPC and API boundaries.
- **PipeWire** as the preferred multimedia/audio routing framework, subject to modem and audio integration validation.
- **NetworkManager** for network connection management.
- **ModemManager** as the initial cellular modem management integration point, with a TALKEN telephony service above it.
- **RAUC** as the preferred A/B system update framework, subject to bootloader and storage compatibility.
- A signed boot chain and verified system image design, with platform-specific implementation.

These are architecture-level choices, not a declaration that all selected components already work together on the final hardware. Hardware bring-up and integration spikes must validate them.

## 3. Why Linux

A smart phone requires process isolation, virtual memory, mature networking, filesystems, drivers, power management, security mechanisms, and a substantial ecosystem of existing software.

Linux provides a mature foundation for these requirements and supports a project-owned distribution and user experience.

The project will focus its original engineering effort on the device integration, system services, power policy, UI, application model, hardware interfaces, and product behavior rather than creating a new general-purpose kernel.

### Rejected as the primary platform

- **Custom kernel:** rejected for the initial product because it would multiply driver, security, networking, memory-management, and application-runtime work without a demonstrated product benefit.
- **RTOS-only system:** rejected as the primary application platform because the intended smart-phone workload requires a richer general-purpose OS environment. A microcontroller running an RTOS MAY be used for a dedicated low-power controller if requirements justify it.
- **Android as the initial base:** not selected. Android offers a mature phone stack and app ecosystem, but introduces a large platform, compatibility and update surface, and may constrain the desired system-level control. Reconsider only if application compatibility or telephony requirements demonstrate that a Linux-native platform is not viable.
- **A desktop Linux distribution:** not selected as the product base. TALKEN needs a purpose-built embedded image, not a general desktop installation.

## 4. Distribution and build system

### 4.1 Yocto Project / OpenEmbedded

Yocto is selected to build a reproducible, hardware-targeted operating-system image.

The project SHOULD maintain:

- A TALKEN distribution layer.
- A machine/BSP layer for each supported hardware platform.
- Product image and package definitions.
- Pinned source revisions and documented layer dependencies.
- Reproducible build configuration and release metadata.
- Separate development, factory, recovery, and production image policies where needed.

Buildroot is not selected as the primary product build system because TALKEN is expected to need a long-lived, layered platform with multiple hardware and product configurations. It remains suitable for small standalone experiments or auxiliary firmware.

### 4.2 Kernel strategy

Use a maintained Linux Long-Term Support (LTS) kernel line supported by the selected SoC and required drivers.

Preference order:

1. Mainline kernel support.
2. A maintained vendor-supported LTS branch with a documented path toward mainline.
3. A vendor-only kernel fork only when required hardware functionality has no practical alternative.

Vendor patches MUST be tracked, reviewed, and minimized. The project SHOULD avoid an indefinitely diverging kernel fork.

The exact kernel version is OPEN until a processor platform is selected.

## 5. Init and service management

systemd is selected for:

- Boot-time service ordering.
- Service supervision and restart policy.
- Device and mount management.
- Logging integration.
- Poweroff and reboot coordination.
- System target and recovery-mode definitions.

Services SHOULD be split by responsibility and privilege. Avoid creating a separate daemon for trivial functionality when a library or existing service is sufficient.

## 6. Display and user interface

### 6.1 Graphics architecture

Wayland is selected as the display architecture. The compositor owns display composition and input routing; applications do not directly control display hardware.

Qt 6 / Qt Quick is selected as the initial system UI framework because it supports a custom, animated, touch-oriented interface and can combine declarative UI with native code.

The first implementation SHOULD use a small and controlled set of system UI processes. The final compositor arrangement (custom Qt Wayland compositor versus another maintained compositor) remains subject to prototype evaluation.

### 6.2 UI rules

- The TALKEN shell, launcher, settings, and core system UI MUST share a consistent design system.
- Hardware-specific display and touch behavior MUST remain below the UI layer.
- Animations MUST be bounded by measurable frame-time and power budgets.
- The UI MUST handle process/service failure without taking down the entire system.
- Accessibility, text scaling, contrast, input feedback, and localization SHOULD be considered in the design system.

### 6.3 Licensing

Qt modules and deployment mode MUST be reviewed for license compatibility before product distribution. The project must decide whether to comply with applicable LGPL/GPL obligations or obtain a commercial license where required. No assumption of unrestricted proprietary use is permitted.

## 7. System services and IPC

D-Bus is selected as the primary local IPC mechanism for system services.

Service APIs SHOULD:

- Be versioned or have an explicit compatibility policy.
- Use well-defined types and error semantics.
- Enforce authorization at service boundaries.
- Avoid exposing privileged hardware operations directly to untrusted applications.
- Support service restart and client reconnection.

Potential service domains include:

- Device and power management.
- Connectivity and cellular telephony.
- Audio routing.
- Contacts and messaging.
- Notifications.
- Storage and media.
- Sensors and location.
- Update and recovery.
- User settings and permissions.

The service inventory, D-Bus contracts, data ownership, and portal boundary are defined in [10 — System Services Architecture](10-system-services-architecture.md). The owner profile, authentication/key-release boundary, and application data-access model are defined in [08 — Data and Identity Architecture](08-data-and-identity-architecture.md).

## 8. Cellular and connectivity software

The complete radio and RF architecture, including SIM/eSIM, Wi-Fi, Bluetooth, GNSS, NFC, baseband isolation, regional bands, coexistence, and compliance, is defined in [15 — Connectivity, Radio and RF Architecture](15-connectivity-radio-and-rf-architecture.md).

### 8.1 Network management

NetworkManager is selected as the initial network connection manager for supported network interfaces.

ModemManager is selected as the initial host-side modem management integration point. A TALKEN Telephony Service MUST sit above modem-specific APIs and provide a stable product-facing interface for SIM state, registration, signal, data connection, calls, SMS, and modem errors as supported by the chosen modem.

### 8.2 Telephony integration risk

ModemManager alone does not guarantee a complete phone implementation. Voice-call control, emergency calling, audio routing, supplementary services, SIM/eSIM provisioning, and operator-specific behavior depend on modem firmware, protocol support, and target networks.

A dedicated integration spike MUST validate the complete call path before the modem platform is accepted.

The architecture MUST NOT expose raw AT commands as the permanent application API. Vendor-specific modem behavior should be encapsulated in the modem integration layer.

### 8.3 Radio firmware boundary

Baseband firmware is expected to remain vendor-controlled unless a feasible, legally usable alternative is demonstrated. Its version, update process, security assumptions, support lifetime, and failure behavior MUST be documented.

## 9. Audio and multimedia

PipeWire is the selected audio and multimedia transport framework. WirePlumber is selected as its preferred session and policy manager. A TALKEN Audio Policy Service owns phone-level call/media/notification routing decisions and coordinates them through PipeWire/WirePlumber; it does not reimplement the media graph. See [10 — System Services Architecture](10-system-services-architecture.md).

The integration must validate:

- Microphone and speaker paths.
- Call audio and modem interfaces.
- Echo cancellation and noise processing requirements.
- Audio focus and routing policy.
- Low-latency interaction feedback.
- Suspend/resume and power behavior.
- Codec and hardware acceleration availability.

If PipeWire proves unsuitable for the selected modem or audio hardware, an ADR is required before replacing it.

## 10. Application model

The product uses the split deployment model defined in [09 — Application Architecture](09-application-architecture.md).

- Core platform components, privileged system services, drivers, and firmware remain in the Yocto image or their appropriate firmware lifecycle.
- Installable first-party and third-party user applications use Flatpak with the versioned TALKEN application runtime.
- The initial native UI stack is Qt 6 / Qt Quick.
- Host files, devices, owner data, and privileged capabilities are accessed through XDG portals or TALKEN-specific brokers.
- Application sandboxing is layered with SELinux enforcement; apps receive no unrestricted system-bus access.
- Production images trust a TALKEN-controlled application remote by default. Unrestricted unsigned native binary installation is prohibited.
- Third-party distribution is gated on successful Yocto, SELinux, permission-broker, lifecycle, and security validation.

**Decision:** Android APK compatibility is not a first-generation requirement. No Android runtime or compatibility layer will be included in the initial baseline.

The package/runtime model is accepted; the storefront UI, publisher onboarding, permission prompt details, SDK ABI policy, and whether a first public release exposes a graphical app catalog remain OPEN.
 
## 11. Security architecture

The normative threat model and security controls are defined in [07 — Security Architecture](07-security-architecture.md).

The software platform MUST support the accepted baseline: hardware-rooted verified boot where available, authenticated boot artifacts, an immutable dm-verity-protected root filesystem where supported, production SELinux enforcing mode, least-privilege services, per-service systemd sandboxing, encrypted personal data, signed RAUC updates, and restricted production debug interfaces.

The software implementation MUST expose the required kernel configuration, filesystem, cryptographic, audit, and recovery capabilities. Platform-dependent details and user/application policy are tracked as open decisions in the security specification and GitHub Issues.

## 12. System updates and recovery

RAUC is selected as the preferred update framework for an A/B system image design.

The intended behavior is:

- A signed update is downloaded or supplied locally.
- The inactive system slot is written and verified.
- Boot metadata selects the new slot.
- A health check confirms successful startup.
- A failed update returns to the previous known-good slot.
- User data is preserved across normal system updates.
- Recovery mode provides a documented repair path.

The exact partition layout, bootloader integration, update transport, key management, and user-data migration policy remain OPEN until hardware is selected.

## 13. Power management

The power-management architecture is defined normatively in [06 — Power Architecture](06-power-architecture.md).

The selected software platform MUST provide the kernel mechanisms and userspace integration required by that specification, including Runtime PM, system suspend/resume, supported CPU/device scaling, wakeup-source handling, thermal management, and battery/charger telemetry.

A dedicated TALKEN Power Manager service owns product-level policy and exposes its trusted API over D-Bus. systemd coordinates system service lifecycle and system sleep transitions; it does not replace the TALKEN policy service or kernel power-management drivers.

Power policy MUST be event-driven, minimize unnecessary polling and wakeups, and respect hardware thermal and electrical limits.

## 14. Development and testing

The software platform SHOULD support:

- Host-side unit tests for portable logic.
- Hardware-independent service tests.
- QEMU or equivalent virtual-machine boot tests where platform support permits.
- Hardware-in-the-loop tests for power, display, touch, audio, modem, and suspend/resume.
- Reproducible release builds.
- Signed development and production artifacts.
- Crash, boot, and service diagnostics.

A simulator is not evidence that real modem, RF, battery, thermal, or suspend behavior works.

## 15. Software requirements

- **SW-001:** TALKEN MUST use the Linux kernel as its primary operating-system kernel.
- **SW-002:** The product OS MUST be built as a purpose-specific embedded distribution.
- **SW-003:** Yocto Project / OpenEmbedded MUST be the baseline product image build system.
- **SW-004:** The kernel SHOULD track a maintained LTS line and minimize vendor divergence.
- **SW-005:** systemd MUST manage system service lifecycle.
- **SW-006:** Wayland MUST be the display-server architecture.
- **SW-007:** Qt 6 / Qt Quick MUST be the initial native system UI framework, subject to licensing review.
- **SW-008:** D-Bus MUST be the default IPC mechanism for privileged system services.
- **SW-009:** NetworkManager MUST be the initial network connection manager, subject to hardware integration.
- **SW-010:** ModemManager MUST be evaluated as the initial modem management layer; complete telephony support requires an end-to-end integration test.
- **SW-011:** PipeWire SHOULD be used for audio routing, subject to modem/audio integration validation.
- **SW-012:** The first-generation application baseline MUST NOT promise Android APK compatibility.
- **SW-013:** Applications MUST be isolated from privileged hardware and system operations.
- **SW-014:** The system MUST implement signed update artifacts and a recoverable update path.
- **SW-015:** The production boot chain MUST verify trusted boot artifacts where the hardware platform supports a root of trust.
- **SW-016:** User data MUST be protected at rest according to the final hardware-backed key capabilities.
- **SW-017:** Background execution and wakeup behavior MUST be controlled to meet power budgets.
- **SW-018:** Release images MUST be reproducible from documented source revisions and build configuration.

## 16. Open decisions and required validation

The following are deliberately not fixed in this document:

1. SoC, board support package, kernel baseline, and hardware acceleration.
2. Whether the selected modem fully supports Linux telephony integration and target operator requirements.
3. The final compositor implementation.
4. The stable third-party application model and distribution policy.
5. Qt module licensing and distribution obligations.
6. Secure boot chain, hardware root of trust, key provisioning, and recovery protection.
7. A/B partition layout and user-data migration strategy.
8. Exact power-management framework and suspend behavior for the selected platform.
9. Target memory and storage budgets.
10. Camera, GNSS, sensor, and multimedia software stack.
11. Localization, accessibility, and input method requirements.
12. Update support lifetime and security maintenance policy.

## 17. Exit criteria

The software architecture can be promoted to an implementation baseline when:

- A candidate SoC can boot the chosen Linux strategy with maintained drivers.
- Display, touch, audio, storage, and modem interfaces have working prototypes.
- Cellular registration, data, voice, SMS, and emergency-call feasibility are validated for the target region.
- The UI stack meets initial responsiveness and idle-power budgets.
- The update and recovery path is demonstrated on real hardware.
- The security architecture is reviewed against the selected boot chain and storage.
- Licensing obligations are documented.


## 18. Build, CI/CD and release engineering (Stage 25)

Yocto/OpenEmbedded remains the product image build system. The implementation must use a complete, immutable input manifest for layers, source revisions, patches, distro/machine/image configuration, external blobs and toolchain environment. A release must not be identified solely by a moving branch name or by the build host that happened to create it.

The intended pipeline separates:
1. Pull-request and change validation.
2. Trusted branch and scheduled build/test.
3. Integration and emulator validation.
4. Hardware-in-the-loop validation.
5. SBOM, license, vulnerability and build-provenance evidence.
6. Independent reproducibility comparison.
7. Release authorization.
8. Isolated production signing and immutable artifact promotion.

GitHub Actions is a candidate orchestration plane, not a commitment to execute every large Yocto build on a hosted runner. Build worker provider, container environment, manifest tool, source mirror and cache topology remain OPEN. Untrusted PR code must never access production signing or factory credentials, and untrusted build caches must remain isolated from release builders.

A release candidate must be built from exact layer/source/toolchain revisions and carry a machine-readable manifest and cryptographic digest inventory. The same defined inputs must be independently rebuilt in clean workspaces to establish reproducibility. Cache-assisted rebuild success alone is insufficient evidence.

Every production image and SDK must receive a generated SBOM, license evidence and recorded vulnerability review. Build provenance SHOULD bind the artifact digest to its source commit, resolved dependencies, build definition and builder identity. Provenance, reproducibility and the target device's RAUC/update signature are separate guarantees.

Production signing is a protected operation after required release gates. Production private keys must not be present in source control, ordinary CI workers, pull-request environments or downloadable build artifacts. The approved RAUC bundle must be signed by the production authority, independently verified against the intended trust keyring and promoted without changing its content digest.

The exact Yocto release, build orchestration/container tools, CI worker provider, SBOM/VEX format, provenance assurance level, HSM/PKCS#11 provider, release registry and rollout channels remain OPEN. No product build or CI pipeline is claimed to exist until implementation and evidence are recorded.

Normative detail: [25 — Build System, CI/CD, Reproducible Builds and Release Engineering](25-build-system-ci-cd-reproducible-builds-and-release-engineering.md); ADR-0022 (PROPOSED).


## 19. Testing and quality assurance integration (Stage 26)

Testing must be requirement-driven and distinguish host/unit, component, service-contract, integration, image/boot, end-to-end, QEMU, hardware-in-the-loop and qualification evidence. A successful build or emulator boot does not prove physical phone behavior.

The test architecture in [26 — Testing Strategy, Quality Assurance and Verification Engineering](26-testing-strategy-quality-assurance-and-verification-engineering.md) defines traceability, test case/result metadata, test ownership, failure/flakiness policy, release gates and evidence retention. It evaluates KUnit/kselftest, Yocto ptest/testimage/testsdk, QEMU and HIL orchestration without prematurely selecting one universal test framework.

Every critical workflow and subsystem must cover normal operation, invalid/denied requests, boundary conditions, provider absence, service restart, interruption and recovery. Hardware-dependent requirements require evidence on the relevant board revision and fixtures. No numeric performance, power or latency target is introduced without product/hardware evidence.

Stage 25 CI/CD is the orchestration and artifact/provenance layer; Stage 26 defines which tests run, what they prove, how results are classified and what blocks release. See ADR-0023 (PROPOSED).


## 20. Observability and diagnostics integration (Stage 27)

TALKEN uses local, bounded and privacy-preserving observability. systemd-journald is the initial system log integration point, subject to target Yocto validation. Critical system services expose versioned health/readiness contracts and compact metrics; readiness is distinct from process-running state.

Operational logs, security events, owner-facing privacy history, metrics, traces, profiles, crash records and diagnostic bundles remain separate data classes with distinct owners, access and retention. Cross-service tracing and deep profiling are optional, sampled or explicitly enabled. OpenTelemetry semantic conventions may be adopted for interoperability, but a permanent on-device Collector/agent is not required.

Production crash handling records bounded metadata and safe stack information. Raw core dumps are not persisted by default; sensitive services should disable raw core generation unless a narrow exception is approved. A Diagnostics Coordinator logically prepares owner-authorized, minimized bundles without owning security or domain data.

All signals must remain useful offline, obey BFU/AFU and app/service security boundaries, and have bounded CPU, RAM, storage, wakeup and retention cost. See [27 — Observability, Diagnostics, Logging and Crash Reporting](27-observability-diagnostics-logging-and-crash-reporting.md), ADR-0024 (PROPOSED).


## Reliability, persistence and prototype integration

The accepted Linux/Yocto software direction is extended by the recovery model in [28 — System Reliability](28-system-reliability-fault-tolerance-and-recovery-engineering.md), the workload/resource budget model in [29 — Performance and Resource Budgets](29-performance-responsiveness-and-resource-budget-architecture.md), and per-domain durability contracts in [30 — Storage and Data Integrity](30-storage-persistence-and-data-integrity-architecture.md).

The final platform/BSP and driver feasibility must pass [31 — Hardware/Software Platform Integration Readiness](31-hardware-software-platform-integration-readiness.md). Cross-domain ownership and dependency consistency are reviewed by [33 — Architecture Integration](33-architecture-integration-and-consistency-review.md). Implementation milestones and proof boundaries are defined in [34 — Prototype Readiness](34-prototype-readiness-and-architecture-baseline.md). Host/emulator integration must not be presented as hardware qualification.
