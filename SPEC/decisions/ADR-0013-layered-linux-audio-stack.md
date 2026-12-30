# ADR-0013 — Layered Linux Audio Stack and Brokered Product Audio Policy

- Status: ACCEPTED
- Date: 2026-12-30
- Decision owners: TALKEN maintainers

## Context

TALKEN needs a predictable, low-power audio architecture for telephony, media, notifications, accessibility, and external accessories. The product must preserve clear ownership between modem call control, kernel hardware integration, media transport, session/device policy, and user-facing audio behavior.

The existing software baseline already includes Linux, ALSA/ASoC-compatible hardware support, PipeWire, WirePlumber, BlueZ, and a dedicated TALKEN Audio Policy Service concept. This ADR formalizes their roles and prevents competing policy authorities or direct app access to privileged audio controls.

## Constraints

- Hardware and modem audio interfaces are not selected.
- The system must support real-time two-way telephony with predictable routing.
- Microphone access is sensitive and must use the existing permission/portal and SELinux model.
- Audio hardware must be power-gated when unused where supported.
- The userspace stack must fit an embedded Yocto image and be validated on the selected platform.
- No always-on voice assistant or ambient capture is assumed for v1.
- Hardware-specific DSP, AEC, NS, AGC, and beamforming availability is not guaranteed.

## Options considered

### Option A — Direct ALSA control from applications and system UI

Advantages:
- Minimal userspace components.
- Direct access to hardware controls.

Disadvantages:
- Duplicated routing and device policy across applications.
- Poor isolation and difficult microphone permission enforcement.
- Applications become coupled to codec and board details.
- Hard to coordinate calls, media, and Bluetooth devices consistently.

### Option B — PulseAudio-centered userspace

Advantages:
- Established desktop audio APIs and broad compatibility.

Disadvantages:
- Does not align with the already selected PipeWire baseline.
- Would add a competing media architecture and migration cost.
- Does not remove the need for TALKEN product-specific policy.

### Option C — PipeWire + WirePlumber + TALKEN Audio Policy Service

Advantages:
- Graph-based stream transport and processing.
- Separate session/device management and product-level phone policy.
- Supports ALSA and Bluetooth endpoints through maintained integration.
- Allows hardware details to remain behind kernel drivers and stable service APIs.
- Can enforce client-level graph permissions alongside TALKEN permission and SELinux controls.

Disadvantages:
- Additional userspace components and integration complexity.
- Embedded resource use, startup behavior, and power must be measured.
- TALKEN must maintain phone-specific policy and test it across updates.

## Decision

**Option C is ACCEPTED.**

1. ALSA is the kernel/userspace sound interface.
2. ASoC is the preferred embedded kernel integration model when supported by the selected SoC/codec platform.
3. DAPM and runtime PM are used to minimize unused audio hardware power.
4. PipeWire is the userspace media graph and stream transport.
5. WirePlumber manages device/session policy and graph permissions with TALKEN-specific configuration.
6. TALKEN Audio Policy Service is the sole product-level authority for focus, interruption, route policy, call audio behavior, and microphone privacy state.
7. Telephony Service remains authoritative for modem call control and call state. It coordinates with Audio Policy Service through a versioned service contract.
8. Ordinary applications access approved audio APIs and permission brokers; they do not receive unrestricted raw ALSA or privileged mixer access.
9. Always-on microphone capture is not part of the v1 baseline.

## Consequences

Positive:
- Clear separation of hardware, media transport, session policy, and phone-level behavior.
- A consistent place to enforce call priority, route safety, and microphone privacy.
- Hardware changes can be isolated behind ALSA/ASoC drivers and board integration.
- DAPM and runtime PM provide a path to low-power audio states.
- Bluetooth audio can integrate with the same userspace routing architecture.

Negative:
- PipeWire/WirePlumber and custom TALKEN policy must be integrated and maintained on Yocto.
- The actual modem audio path may require vendor-specific components.
- Acoustic quality and power targets cannot be proven without physical hardware.
- Service contracts and route transitions require end-to-end tests.

Neutral:
- Codec, amplifier, transducers, microphone topology, DSP, and acoustic geometry remain open.
- ASoC is a preferred architecture, not a guarantee that every candidate platform has complete upstream support.

## Validation

1. Build ALSA/ASoC support for a candidate board and verify all capture/playback routes.
2. Demonstrate PipeWire/WirePlumber startup, device discovery, stream routing, and recovery on Yocto.
3. Implement a versioned Audio Policy Service contract and integrate it with Telephony Service.
4. Test app microphone permission, capture indicators, revocation, and SELinux isolation.
5. Demonstrate call routing through earpiece, speakerphone, and supported Bluetooth hands-free endpoints.
6. Measure idle and active audio power, DAPM transitions, and suspend/resume behavior.
7. Run electrical and acoustic validation on representative enclosure hardware.
8. Verify graph restart, device removal, Bluetooth disconnect, and modem reset without corrupting call state.

## References

- [16 — Audio and Acoustic Architecture](../16-audio-and-acoustic-architecture.md)
- [10 — System Services Architecture](../10-system-services-architecture.md)
- [06 — Power Architecture](../06-power-architecture.md)
- [07 — Security Architecture](../07-security-architecture.md)
- Linux ASoC: https://www.kernel.org/doc/html/latest/sound/soc/index.html
- Linux DAPM: https://www.kernel.org/doc/html/latest/sound/soc/dapm.html
- PipeWire: https://docs.pipewire.org/
- WirePlumber: https://pipewire.pages.freedesktop.org/wireplumber/
- BlueZ: https://bluez.github.io/
