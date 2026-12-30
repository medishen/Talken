# 17 — Camera and Imaging Architecture

> **Status:** Draft  
> **Architecture direction:** Brokered camera capture with a conditional libcamera integration  
> **Implementation maturity:** Logical boundaries and verification requirements defined; sensor, optics, ISP, codecs, and target platform remain unselected

## 1. Purpose

This document defines the camera and imaging architecture for TALKEN: optical capture, sensor and ISP integration, Linux camera software, capture services, application access, image/video processing, privacy, power, thermal behavior, mechanical integration, and verification.

It is a requirements and architecture document. It does not select a sensor, lens, camera count, resolution, frame rate, ISP, SoC, encoder, stabilization mechanism, or supplier.

## 2. Design objectives

The camera subsystem MUST:
1. Deliver reliable still-image and video capture appropriate to the product's actual use cases.
2. Keep hardware-specific sensor/ISP complexity behind a maintained and testable software boundary.
3. Expose a stable product-level API to first-party and third-party applications.
4. Enforce explicit permissions, visible capture state, and prompt revocation.
5. Coordinate camera operation with power, thermal, memory, storage, display, and audio services.
6. Minimize idle power and avoid unnecessary background capture or polling.
7. Be mechanically integrated without compromising antenna, display, enclosure, or repairability requirements.
8. Be validated on physical hardware using repeatable image-quality and reliability tests.

Simplicity is a design constraint: additional cameras, lenses, sensors, processing stages, and always-on features require a demonstrated user benefit.

## 3. Scope and non-goals

### 3.1 In scope
- Image sensors, camera modules, lenses, focus actuators, and optional optical stabilization.
- Sensor interfaces, receiver, kernel media graph, ISP and image-processing algorithms.
- libcamera integration candidate and TALKEN Camera Service.
- Still capture, preview, video capture, encoding, metadata, and media handoff.
- Application permission, capture indication, privacy, and lock-state policy.
- Power, thermal, memory-bandwidth, mechanical, acoustic, and RF interactions.
- Image-quality, video, performance, security, and lifecycle verification.

### 3.2 Not selected or not assumed
- Camera count or front/rear arrangement.
- Sensor manufacturer, model, format, pixel size, resolution, or frame rate.
- Lens count, focal lengths, aperture, optical zoom, macro, or periscope arrangement.
- Dedicated ISP versus integrated ISP, ISP vendor, or proprietary tuning dependency.
- PDAF, laser/IR autofocus, OIS, EIS, HDR mode, computational photography, or depth sensing.
- JPEG/HEIF/RAW/DNG and video codec/container choices.
- Face recognition, biometric unlock, always-on detection, cloud image processing, or AI enhancement.
- A hardware privacy shutter or electrical camera disconnect.

Each remains OPEN until requirements, candidate-platform support, supply, power, mechanical trade studies, and prototype evidence justify a choice.

## 4. Imaging system model

A typical integrated camera path is:

1. Optical scene and lens.
2. Image sensor and sensor control interface.
3. Sensor data link and SoC camera receiver.
4. Kernel media graph and device drivers.
5. ISP and hardware-specific processing pipeline, where present.
6. Userspace camera framework and image-processing algorithms.
7. TALKEN Camera Service and authorized capture clients.
8. Image/video processing, encoding, metadata, and scoped storage handoff.
9. Media Library indexing and user-facing gallery/application surfaces.

The actual topology may differ. Some modules integrate processing; some platforms expose multiple ISP stages; some cameras may be USB/UVC. The selected platform's real media graph and supported driver model are authoritative.

The sensor, lens, ISP, firmware/algorithms, enclosure window, and mechanical alignment MUST be treated as one imaging system. A sensor specification or megapixel count alone is not evidence of image quality.

## 5. Sensor, module, and optical architecture

### 5.1 Sensor and module requirements

Candidate sensors MUST be evaluated for:
- Native output modes, effective pixel area, pixel architecture, dynamic range, read noise, full-well behavior, and low-light response.
- Rolling-shutter behavior, frame timing, exposure limits, flicker handling, and readout modes.
- Supported bit depths, Bayer formats, embedded metadata, and interface lane/rate requirements.
- Driver quality, upstream status, kernel compatibility, documentation, and long-term availability.
- Power rails, clocking, reset sequencing, standby current, thermal behavior, and startup time.
- Module calibration, traceability, supplier lifecycle, and replacement availability.

A module datasheet's headline resolution or sensitivity MUST NOT be used as a substitute for measured image quality.

### 5.2 Optics and cover window

Optical evaluation MUST include:
- Field of view, focal length, aperture, focus range, minimum focus distance, and distortion.
- Sharpness across the frame, chromatic aberration, vignetting, flare, ghosting, and field curvature.
- Lens shading and color behavior under representative lighting.
- Cover-glass transmission, coatings, reflections, contamination, scratch risk, and sealing.
- Tolerance stack, sensor-to-lens alignment, tilt, focus retention, and thermal/mechanical drift.

The enclosure camera window MUST be included in optical testing. Testing a bare module does not validate the final device.

### 5.3 Camera topology

A minimal camera topology SHOULD be preferred unless distinct use cases demonstrate the value of additional modules. Multi-camera fusion, ultra-wide, telephoto, macro, depth, and dedicated monochrome/IR cameras remain optional candidates, not v1 requirements.

If more than one camera is selected, the architecture MUST define module identity, concurrent-operation limits, switching behavior, calibration/fusion assumptions, and the impact on power, thermal load, internal volume, and repairability.

## 6. Kernel, ISP, and userspace pipeline

### 6.1 Linux media interfaces

The preferred kernel integration model is the Linux Media subsystem using V4L2, Media Controller, and V4L2 sub-device interfaces where the hardware requires a complex pipeline. Drivers MUST describe and control the actual sensor, receiver, ISP, and processing entities supported by the platform.

The device tree, clocks, regulators, reset lines, interrupts, endpoint links, lane mapping, and power sequencing MUST match the physical board design. A successful driver probe alone does not establish a working capture pipeline.

### 6.2 ISP and image processing

The ISP may provide functions such as demosaicing, black-level correction, lens-shading correction, defect-pixel correction, denoising, color correction, white balance, tone mapping, HDR combination, scaling, and statistics generation. The supported functions and algorithm ownership are platform-specific.

Image-processing algorithms MUST be versioned and traceable to the hardware/software build. Proprietary algorithm or firmware dependencies MUST be identified early, including licensing, security updates, binary compatibility, calibration tooling, and long-term supplier support.

The project SHOULD prefer maintainable, documented interfaces and upstreamable drivers. It MUST NOT assume that every ISP feature is accessible through a generic API.

### 6.3 libcamera

libcamera is the preferred userspace camera framework candidate. It provides a high-level camera model over Linux Media/V4L2 interfaces and device-specific pipeline handlers.

This is a conditional choice, not a guarantee of compatibility. Before platform commitment, TALKEN MUST demonstrate that the selected SoC/ISP has a maintained, usable libcamera pipeline handler, required sensor controls, image-processing algorithm support, and a viable Yocto integration path.

If a selected platform cannot support libcamera without an unmaintainable vendor fork or unacceptable proprietary dependency, the project MUST document the gap and evaluate alternatives through a new ADR. Applications MUST NOT bind directly to vendor-specific kernel nodes as a workaround.

### 6.4 Pipeline and buffer lifecycle

Capture requests, stream configuration, buffer allocation, synchronization, timestamps, and cancellation MUST have explicit lifecycle semantics. Buffer ownership and lifetime MUST be documented across Camera Service, framework, encoder, and client boundaries.

The implementation SHOULD use supported zero-copy or DMA-BUF paths where they materially reduce memory bandwidth and copies, but correctness, isolation, cache coherency, and lifetime safety take priority over a zero-copy claim.

## 7. TALKEN Camera Service

Camera Service is the authoritative product-level owner of camera enumeration, capture-session arbitration, active-use state, camera privacy state, and access authorization. It is a logical service; process boundaries are determined by trust, lifecycle, and resource isolation.

Responsibilities:
- Discover and describe available cameras and supported modes.
- Create, configure, start, stop, and revoke capture sessions.
- Validate caller identity, app trust, owner grants, lock state, and current device policy.
- Enforce exclusive ownership or explicitly supported sharing semantics.
- Publish privacy-safe camera-in-use state to system UI.
- Coordinate flash/torch, focus, exposure, and supported controls.
- Coordinate camera switching and resource conflicts.
- Handle service/framework/driver restart and device removal.
- Release buffers, clocks, power references, and hardware promptly after capture ends.

Camera Service MUST NOT become the authoritative owner of the user's photo/video library. Media Library owns the indexed media catalog and scoped media selection; storage remains governed by the owner-data and storage architecture. Capture control and persistent media ownership are separate responsibilities.

The public application API MUST be versioned and must not expose raw V4L2, Media Controller, ISP, or vendor control interfaces.

## 8. Application access, permissions, and privacy

### 8.1 Brokered access

Installable applications MUST request camera access through a TALKEN camera portal/API backed by Permission & Portal Broker and Camera Service. Applications MUST NOT receive unrestricted access to `/dev/video*`, `/dev/media*`, V4L2 subdevices, ISP nodes, or camera-related sysfs/debug interfaces.

The broker MUST bind grants to the authenticated application identity and publisher/package identity. A permission prompt is not itself enforcement; the backend MUST independently validate every request and active session.

### 8.2 Grant and revocation behavior

The permission model MUST distinguish foreground/while-in-use access from any explicitly supported background use. Persistent background camera access MUST be denied by default and require a narrowly defined product use case and explicit owner authorization.

Revocation, app termination, lock-policy transition, or loss of authorization MUST stop the relevant capture session and invalidate or revoke client access to active streams/buffers. The implementation MUST define behavior for already exported file descriptors and in-flight frames; revocation cannot rely only on hiding the preview.

### 8.3 Capture indicator and lock state

The system MUST provide an unambiguous, system-owned indication whenever a camera is actively capturing or streaming. An application MUST NOT be able to forge, suppress, or control that indicator.

Camera access MUST be denied while the device is in BFU state. In AFU, the exact behavior while the screen is locked remains policy-controlled; background capture is not implicitly authorized by a previous foreground grant.

A physical shutter or electrical disconnect MAY be evaluated, but is not assumed. If selected, its state MUST be detectable or fail-safe enough that software does not falsely report a protected camera state.

Face recognition, biometric unlock, always-on face detection, and cloud-based processing are outside the baseline and require separate product, security, and privacy decisions.

## 9. Still image and video capture

### 9.1 Still images

Still capture MUST define supported output formats, image dimensions, color space, orientation, metadata, timestamp semantics, and failure behavior. JPEG is a likely compatibility candidate, not a final format selection. HEIF/HEIC and RAW/DNG remain OPEN and require demonstrated value, licensing review, hardware/software support, and interoperability testing.

Metadata MUST be minimized to what is needed for product functionality. Location metadata MUST be added only under an explicit, understandable owner setting and permission policy. Sensitive metadata MUST be handled consistently during sharing, export, backup, and deletion.

### 9.2 Video

Video capture MUST define supported resolution/frame-rate combinations, encoding formats, bitrate control, audio association, timestamps, rotation/orientation, and interrupted-recording recovery. Codec and container choices remain OPEN pending hardware encoder support, licensing, interoperability, and power/thermal measurements.

The camera pipeline MUST coordinate with the audio architecture for synchronized audio/video capture. Timestamp domains, drift, route changes, suspend behavior, and encoder backpressure MUST be tested.

### 9.3 Stabilization, focus, and computational features

Autofocus, OIS, EIS, HDR, night modes, multi-frame processing, and computational photography are capabilities to evaluate, not automatic requirements. Their benefit MUST be compared against latency, power, memory bandwidth, thermal load, reliability, and software maintenance.

If EIS is used, crop/FOV loss, gyro synchronization, rolling-shutter interaction, and low-light behavior MUST be measured. If OIS is used, actuator control, calibration, power, mechanical shock, and module repairability MUST be assessed.

## 10. Power, thermal, and performance

Camera sensors, receiver, ISP, actuators, flash, memory, and encoders MUST use supported runtime power-management mechanisms. Idle camera hardware MUST be powered down when no authorized session needs it.

Camera Service MUST acquire and release power/performance constraints around capture sessions rather than keeping the ISP or memory path permanently active. The policy MUST account for preview, still capture, video, flash, stabilization, concurrent processing, and background transitions.

Thermal policy MUST override image-quality and frame-rate preferences when necessary to protect the device. Any user-visible reduction in frame rate, resolution, stabilization, or recording duration SHOULD be surfaced clearly. The system MUST avoid silently corrupting or losing recorded media when throttling or thermal shutdown occurs.

Measurements MUST include idle leakage, startup, preview, still capture, sustained video, flash, stabilization, encoder load, concurrent workloads, suspend/resume, and thermal soak. Software-only estimates are not proof of target-device energy performance.

## 11. Mechanical, RF, and acoustic integration

Camera module placement and orientation MUST be coordinated with:
- Display/enclosure geometry, hand grip, button placement, and expected use posture.
- Antenna keep-out regions, RF performance, shielding, and coexistence.
- Thermal spreaders, battery clearance, structural load paths, and repair access.
- Speaker/microphone openings and acoustic feedback during video recording.
- Camera window sealing, condensation, dust ingress, scratches, and service replacement.
- Flash glare, reflections, skin/scene illumination, and thermal limits.

The final enclosure, adhesive stack, window, and module tolerances MUST be included in image-quality validation. A camera module validated outside the enclosure is not a validated product camera.

## 12. Failure handling and diagnostics

The system MUST define behavior for sensor timeout, receiver/ISP error, malformed frame, buffer exhaustion, encoder failure, camera removal, service crash, thermal limit, storage exhaustion, and permission revocation.

Failures MUST release resources and MUST NOT leave the camera indicator, torch, sensor, or ISP powered indefinitely. Camera failure MUST NOT take down telephony, audio, authentication, the shell, or system recovery.

Diagnostics SHOULD include bounded error codes, pipeline state, relevant driver/framework versions, and non-sensitive timing data. Captured image content, preview frames, location metadata, and personal media MUST NOT be included in ordinary logs or crash reports.

## 13. Verification and image-quality validation

### 13.1 Software and integration tests
- Sensor enumeration, mode negotiation, stream configuration, and control validation.
- Driver probe/remove, power sequencing, suspend/resume, and error recovery.
- Buffer lifetime, DMA-BUF/cache coherency, frame drops, timestamp monotonicity, and memory pressure.
- Capture start/stop latency, camera switching, session arbitration, concurrent clients, and service restart.
- Permission denial, grant scoping, revocation, BFU/lock behavior, and system indicator integrity.
- Encoder failure, storage exhaustion, interrupted recording, audio/video synchronization, and media handoff.
- Thermal throttling, runtime PM, idle leakage, and power regression.

### 13.2 Optical and image-quality tests
Use controlled lighting and calibrated targets where possible. Measure:
- Resolution/sharpness across center and corners, distortion, vignetting, chromatic aberration, flare, and ghosting.
- Color accuracy, white balance, exposure consistency, dynamic range, clipping, noise, and banding.
- Autofocus acquisition, tracking, hunting, repeatability, and low-light focus.
- Rolling shutter, motion blur, frame timing, flicker, HDR artifacts, and stabilization crop/artifacts.
- Low-light still/video quality, skin tones, mixed lighting, backlight, and scene transitions.
- Camera window reflections, contamination sensitivity, and unit-to-unit calibration variation.

### 13.3 Physical-device validation

Final acceptance requires tests on the selected physical sensor/module, target ISP/SoC, production-intent optics, and representative enclosure. A simulator, development board, or bare camera module may validate limited software interfaces but cannot establish final image quality, acoustics, thermal performance, RF coexistence, or mechanical robustness.

Test evidence MUST identify hardware revision, module/lens, firmware, kernel, libcamera/pipeline version, algorithm tuning revision, environment, test chart/setup, and measured results.

## 14. Camera and imaging requirements

- **CAM-001:** The camera architecture MUST separate sensor/ISP hardware control from stable product-level application APIs.
- **CAM-002:** Sensor, lens, ISP, algorithms, enclosure window, and mechanical alignment MUST be evaluated as one imaging system.
- **CAM-003:** Candidate sensors MUST have maintained kernel-driver support and documented operating modes, controls, power, and lifecycle.
- **CAM-004:** The selected pipeline MUST expose required controls and streams through maintained Linux interfaces.
- **CAM-005:** libcamera SHOULD be used when the selected SoC/ISP has a maintained and supportable pipeline handler; exceptions require an ADR.
- **CAM-006:** Applications MUST NOT directly access raw camera, media-controller, ISP, or vendor device interfaces.
- **CAM-007:** Camera Service MUST own capture-session authorization, arbitration, lifecycle, and active-use state.
- **CAM-008:** Media Library MUST remain the logical owner of the indexed media catalog; capture control MUST NOT create a competing media database.
- **CAM-009:** Camera access MUST be mediated by authenticated application identity and explicit owner permission.
- **CAM-010:** Revocation or loss of authorization MUST terminate active capture and revoke access to ongoing streams.
- **CAM-011:** The system MUST provide a system-owned, non-forgeable indication of active camera capture.
- **CAM-012:** Camera access MUST be denied in BFU state; lock-screen behavior in AFU MUST follow explicit policy.
- **CAM-013:** Background camera access MUST be denied by default and narrowly authorized if ever supported.
- **CAM-014:** Image metadata, especially location, MUST follow explicit owner privacy settings and data-export policy.
- **CAM-015:** Still and video capture MUST define format, color, orientation, timestamp, metadata, and failure semantics.
- **CAM-016:** Video capture MUST coordinate timestamps and audio with the TALKEN audio architecture.
- **CAM-017:** Camera hardware MUST use runtime power management and release active power constraints after sessions.
- **CAM-018:** Thermal safety MUST override camera quality/performance preferences and recording failure behavior MUST be defined.
- **CAM-019:** Camera failures MUST be isolated from unrelated critical platform services.
- **CAM-020:** Final image-quality claims MUST be backed by repeatable tests on physical hardware and production-intent optics/enclosure.
- **CAM-021:** Camera diagnostics MUST NOT collect image content or unnecessary personal metadata.
- **CAM-022:** Additional camera modules and computational features MUST demonstrate user benefit against power, cost, complexity, and maintenance.
- **CAM-023:** Proprietary ISP firmware, algorithms, tuning tools, and update dependencies MUST be identified and reviewed before platform commitment.
- **CAM-024:** Capture-session and buffer ownership/lifetime semantics MUST be explicit and tested across framework, broker, client, and encoder boundaries.

## 15. Open decisions and required validation

1. First-generation camera use cases and whether front/rear cameras are required.
2. Camera count, sensor format, pixel size, resolution, frame-rate and readout requirements.
3. Candidate SoC/ISP platforms and maintained libcamera pipeline-handler support.
4. Sensor/module and lens candidates, supplier lifecycle, calibration and replacement path.
5. Optical stack, cover window, coatings, sealing, alignment and enclosure tolerances.
6. ISP algorithm availability, tuning ownership, binary firmware, licensing and long-term maintenance.
7. Autofocus method, OIS/EIS, HDR, RAW/DNG and computational photography scope.
8. Still/video formats, codec/container licensing, encoder support and interoperability.
9. Camera permission grant duration, background policy, lock-screen behavior and indicator design.
10. Hardware privacy shutter/disconnect and whether any biometric/IR/ToF function is justified.
11. Camera power budget, sustained recording thermal envelope and user-visible degradation policy.
12. Camera module placement, antenna coexistence, acoustic interaction and serviceability.

## 16. Exit criteria

The architecture can progress to platform implementation when:
- A target platform demonstrates a maintainable sensor-to-userspace capture path.
- libcamera compatibility or a documented exception is established.
- Candidate optical modules are evaluated against product use cases and mechanical constraints.
- Camera Service and portal contracts are versioned and authorization-tested.
- Privacy indication, BFU/lock policy, and active-session revocation are demonstrated.
- Still/video pipeline, encoder, metadata, audio synchronization, and failure behavior are tested.
- Power and thermal behavior are measured under representative workloads.
- Image-quality evidence exists for the production-intent module and enclosure.

## 17. References

- [libcamera documentation — Introduction](https://docs.libcamera.org/master/)
- [libcamera architecture](https://docs.libcamera.org/master/libcamera_architecture.html)
- [libcamera pipeline handler guide](https://docs.libcamera.org/master/guides/pipeline-handler.html)
- [libcamera sensor driver requirements](https://docs.libcamera.org/master/sensor_driver_requirements.html)
- [Linux Media subsystem documentation](https://docs.kernel.org/userspace-api/media/index.html)
- [Linux V4L2 documentation](https://docs.kernel.org/userspace-api/media/v4l/v4l2.html)
- [Linux Media Controller documentation](https://docs.kernel.org/userspace-api/media/mediactl/media-controller.html)
- [Linux V4L2 sub-device API](https://docs.kernel.org/userspace-api/media/v4l/dev-subdev.html)
- [Yocto Project documentation](https://docs.yoctoproject.org/)
- [TALKEN Audio and Acoustic Architecture](16-audio-and-acoustic-architecture.md)
- [TALKEN Application Architecture](09-application-architecture.md)
- [TALKEN System Services Architecture](10-system-services-architecture.md)


## 18. Privacy Dashboard and indicator integration

Camera Service remains authoritative for actual camera session state. It MUST expose attributable start/stop and failure/revocation state to the trusted system indicator/dashboard path. The indicator represents active capture, not a standing permission or merely an open camera handle. Service restart, app crash, stream teardown and revocation require reconciliation so the shell does not display stale inactive state.

See [21 — Privacy Controls, Permissions and Security Transparency](21-privacy-controls-permissions-and-security-transparency.md), especially the source-of-truth and indicator semantics. This integration does not imply a hardware shutter or guarantee against a compromised kernel/firmware.


## 18. Privacy Dashboard and indicator integration

Camera Service remains authoritative for actual camera session state. It MUST expose attributable start/stop and failure/revocation state to the trusted system indicator/dashboard path. The indicator represents active capture, not a standing permission or merely an open camera handle. Service restart, app crash, stream teardown and revocation require reconciliation so the shell does not display stale inactive state.

See [21 — Privacy Controls, Permissions and Security Transparency](21-privacy-controls-permissions-and-security-transparency.md), especially the source-of-truth and indicator semantics. This integration does not imply a hardware shutter or guarantee against a compromised kernel/firmware.
