# ADR-0014 — Brokered Camera Capture and Conditional libcamera Baseline

- Status: ACCEPTED
- Date: 2026-12-30
- Decision owners: TALKEN maintainers

## Context

A smartphone camera is a coordinated sensor, optical, receiver, ISP, kernel-driver, userspace-processing, application, privacy, and power subsystem. Exposing vendor-specific device nodes directly to applications would create unstable interfaces and undermine permission enforcement. The project needs a maintainable product-level capture boundary without prematurely selecting camera hardware.

## Constraints

- TALKEN uses a Linux-based embedded platform built with Yocto/OpenEmbedded.
- Installable applications use Flatpak and must access sensitive hardware through authorized portals/brokers.
- SELinux Enforcing is the production security baseline.
- Logical service boundaries do not require one process per service.
- Hardware, ISP, sensor, optics, codec, and target market are not yet selected.
- libcamera support depends on the selected SoC/ISP, kernel drivers, pipeline handler, and image-processing algorithms.

## Options considered

### Option A — Applications access V4L2/vendor nodes directly

Rejected. This leaks hardware-specific details, fragments APIs, expands application privilege, and makes centralized capture arbitration and revocation difficult.

### Option B — Camera Service directly implements every hardware pipeline

Rejected as a baseline. It would duplicate device-specific pipeline handling and risk a large, bespoke camera stack.

### Option C — Brokered Camera Service over a maintained camera framework

Selected. Camera Service owns product policy and authorization; a supported framework/provider owns hardware pipeline configuration and capture mechanisms.

## Decision

1. TALKEN MUST provide a logical **Camera Service** as the authoritative product-level owner of camera enumeration, capture sessions, authorization, arbitration, privacy state, and lifecycle.
2. Installable applications MUST access camera capabilities through a versioned TALKEN portal/API. They MUST NOT receive unrestricted camera, media-controller, ISP, or vendor device-node access.
3. **libcamera is the preferred userspace camera framework candidate**, conditional on a maintained and supportable pipeline handler for the selected SoC/ISP and a viable Yocto integration path.
4. The Linux Media subsystem (V4L2, Media Controller, and sub-device APIs) is the preferred kernel-facing model where required by the selected complex camera pipeline.
5. Camera Service owns live capture control; Media Library remains the logical owner of the indexed media catalog. These responsibilities MUST NOT be merged into competing stores.
6. Permission revocation, loss of app authorization, and applicable lock-state transitions MUST terminate active capture and revoke client stream access.
7. A system-owned active-capture indicator is required. Hardware shutter/disconnect is not selected by this ADR.
8. No sensor, lens, camera count, ISP, resolution, codec, stabilization feature, or proprietary algorithm is selected by this ADR.

## Consequences

### Positive
- Applications use stable product APIs rather than hardware-specific interfaces.
- Authorization, capture arbitration, privacy indication, and revocation have one logical authority.
- Hardware pipeline complexity can be isolated behind libcamera where platform support is viable.
- Camera and media-catalog ownership remain distinct.

### Negative and risks
- A suitable libcamera pipeline handler may not exist for a candidate SoC/ISP.
- Vendor ISP firmware and image-processing algorithms may remain proprietary and affect maintenance.
- Camera Service and portal implementation add integration work.
- A generic framework does not guarantee image quality; optics, tuning, calibration, enclosure, and validation remain substantial work.

## Validation

Before hardware/platform commitment:
- Demonstrate the selected sensor/ISP pipeline through maintained kernel drivers and libcamera.
- Verify sensor controls, stream modes, buffer lifecycle, suspend/resume, error recovery, and Yocto integration.
- Review vendor firmware, IPA/algorithm binaries, licensing, update and security dependencies.
- Test portal caller identity, permission grants, active-stream revocation, BFU denial, and indicator integrity.
- Measure real-device image quality, latency, memory bandwidth, power, thermal behavior, and audio/video synchronization.
- If libcamera cannot meet maintainability or functional requirements, prepare a replacement ADR with concrete evidence.

## References

- [17 — Camera and Imaging Architecture](../17-camera-and-imaging-architecture.md)
- [libcamera documentation](https://docs.libcamera.org/master/)
- [libcamera architecture](https://docs.libcamera.org/master/libcamera_architecture.html)
- [Linux Media subsystem](https://docs.kernel.org/userspace-api/media/index.html)
- [09 — Application Architecture](../09-application-architecture.md)
- [10 — System Services Architecture](../10-system-services-architecture.md)
- [07 — Security Architecture](../07-security-architecture.md)
- [06 — Power Architecture](../06-power-architecture.md)
