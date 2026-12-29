# ADR-0002 — Linux-Based Embedded Software Platform

- **Status:** ACCEPTED
- **Date:** 2026-12-29
- **Decision owners:** TALKEN project

## Context

TALKEN is defined as a smart phone with priorities of simplicity, beautiful design, low power consumption, and strong control over hardware and software.

The software foundation must provide process isolation, virtual memory, networking, filesystems, device drivers, security, power management, and a path to a usable smart-phone application environment.

## Options considered

### Custom kernel

Offers maximum theoretical control, but requires the project to implement and maintain a large amount of operating-system functionality and device support.

**Rejected** as the primary product kernel for the initial product. No demonstrated product requirement justifies this cost.

### RTOS-only platform

Can be small and efficient, and may be useful for dedicated real-time or low-power controllers.

**Rejected** as the primary application platform because it does not provide the general-purpose smart-phone environment required by TALKEN without substantial additional development.

### Android-based platform

Provides a mature phone-oriented framework and broad application compatibility, but includes a large platform and compatibility surface and may constrain the desired system-level control.

**Not selected** for the initial baseline. Reconsider only if validated product requirements make Android compatibility or its telephony stack essential.

### Embedded Linux distribution

Provides a mature kernel, drivers, networking, process isolation, and a flexible userspace that can be tailored to the device.

**Selected.**

## Decision

TALKEN will use a Linux-based embedded operating system built with Yocto Project / OpenEmbedded.

The initial software baseline is:

- Linux LTS kernel.
- Yocto Project / OpenEmbedded.
- systemd.
- Wayland.
- Qt 6 / Qt Quick.
- D-Bus.
- NetworkManager.
- ModemManager as the initial modem integration point, behind a TALKEN telephony service.
- PipeWire as the preferred audio routing framework.
- RAUC as the preferred A/B update framework.
- Signed boot artifacts and verified system image strategy.

The first-generation baseline does not promise Android APK compatibility.

## Consequences

### Positive

- Reuses a mature kernel and device-driver ecosystem.
- Enables a project-owned, minimal operating-system image.
- Keeps the user experience and system integration under TALKEN control.
- Supports a staged path from simulator to development hardware and integrated device.
- Avoids spending the initial project effort on a custom general-purpose kernel.

### Negative and risks

- Linux phone support depends heavily on SoC vendor support and driver availability.
- Modem integration, especially voice and emergency calling, may be difficult or vendor-specific.
- Qt licensing obligations must be reviewed.
- A native Linux application ecosystem will be smaller than Android's unless the project invests in APIs and distribution.
- Power efficiency depends on real hardware drivers, suspend support, and vendor firmware; it cannot be guaranteed by the choice of Linux alone.

## Constraints

- Prefer maintained upstream kernel support.
- Minimize and document vendor kernel patches.
- Do not expose vendor-specific modem APIs directly to applications.
- Validate telephony end-to-end before accepting a modem.
- Do not promise Android application compatibility in the first generation.
- Validate update and recovery behavior on real hardware.
- Keep the system image purpose-built; do not ship a generic desktop distribution.

## Validation

The architecture must be validated on a candidate SoC and modem through boot, display, touch, storage, audio, networking, suspend/resume, telephony, update, recovery, and power measurements.

## References

- [03 — System Architecture](../03-system-architecture.md)
- [04 — Hardware Architecture](../04-hardware-architecture.md)
- [05 — Software Architecture](../05-software-architecture.md)
