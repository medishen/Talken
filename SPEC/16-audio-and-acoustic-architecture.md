# 16 — Audio and Acoustic Architecture

- Status: ARCHITECTURE BASELINE
- Last updated: 2026-12-30
- Scope: Product audio, acoustic hardware, Linux audio stack, telephony audio, routing policy, power, privacy, and validation.

## 1. Purpose

This document defines the audio and acoustic architecture for TALKEN as a real smartphone. It establishes how audio is captured, processed, routed, rendered, controlled, protected, and measured across voice calls, media, notifications, accessibility, and external accessories.

The architecture is deliberately hardware-agnostic. It does not select a codec, amplifier, microphone count, speaker, transducer, DSP, or acoustic enclosure before platform and industrial-design trade studies.

## 2. Design objectives

1. **Call quality first:** intelligible, stable two-way voice in quiet and noisy environments, with controlled echo, feedback, distortion, and latency.
2. **Simple product behavior:** users should not need to understand audio graphs, profiles, devices, or codec details.
3. **Low power:** inactive audio paths and hardware blocks should be powered down; always-on capture is not assumed.
4. **Predictable routing:** calls, media, notifications, alarms, accessibility, and Bluetooth accessories follow explicit priority and interruption rules.
5. **Privacy by default:** microphone capture is permission-controlled, visible, attributable, and revocable.
6. **Hardware portability:** ALSA/ASoC and device-specific drivers remain below stable TALKEN service contracts.
7. **Measurable quality:** acoustic and electrical performance is verified on representative prototypes and final enclosure hardware.
8. **Failure containment:** audio service or accessory failure must not silently corrupt telephony state or expose microphone streams.

## 3. Architecture decision summary

The following baseline is selected:

- Linux ALSA is the kernel/userspace sound interface.
- ALSA SoC (ASoC) is the preferred kernel framework for an embedded SoC + codec design, subject to candidate platform support.
- ASoC machine/card integration describes the selected SoC, codec, amplifiers, microphones, clocks, and board-level routes.
- DAPM is used where supported to coordinate audio widget power based on active paths.
- PipeWire is the userspace media graph and stream transport.
- WirePlumber is the session and device-policy manager, configured for TALKEN's embedded use.
- TALKEN Audio Policy Service owns product-level decisions: call priority, focus, interruption, route selection policy, mute state, and privacy indicators.
- TALKEN Telephony Service remains authoritative for call state and modem call control; it requests audio policy, but does not own the audio graph.
- BlueZ and PipeWire provide Bluetooth audio integration for profiles supported by the selected controller and stack.
- Device-specific acoustic tuning, DSP, echo cancellation, noise suppression, gain control, and beamforming are capabilities to validate, not guaranteed features.

PipeWire transports and processes graph streams; a session manager such as WirePlumber determines which devices and streams are linked and how policy is applied. These are distinct responsibilities. <https://docs.pipewire.org/page_overview.html> <https://docs.pipewire.org/page_session_manager.html>

## 4. Layered architecture

### 4.1 Hardware and acoustic layer

Possible elements, pending hardware selection:

- Earpiece / receiver.
- Loudspeaker(s), including optional stereo or secondary speaker.
- Main and auxiliary microphones.
- Analog or digital microphones (PDM, I2S/TDM, or codec-connected).
- Audio codec, DAC/ADC, headphone interface if present.
- Speaker amplifier and receiver amplifier.
- SoC audio interfaces and clocks.
- Optional DSP or hardware voice-processing accelerator.
- Mechanical acoustic chambers, ports, meshes, seals, gaskets, and isolation structures.

The acoustic design must consider enclosure volume, leakage, water/dust protection, structural vibration, microphone port placement, speaker port geometry, hand coverage, and mechanical tolerances.

### 4.2 Kernel layer

- ALSA core exposes sound devices, controls, PCM interfaces, and routing controls.
- ASoC connects CPU DAI, codec DAI, platform components, and board-specific machine/card configuration.
- Device Tree or the platform's supported firmware description defines hardware topology where applicable.
- DAPM describes widgets and routes so unused codec/board paths can be powered down.
- Codec, amplifier, microphone, and SoC drivers must be maintained and suitable for the selected kernel LTS.

The Linux kernel documents ASoC codec, platform, and machine-driver responsibilities and DAPM's graph-based power management. <https://www.kernel.org/doc/html/latest/sound/soc/index.html> <https://www.kernel.org/doc/html/latest/sound/soc/dapm.html>

### 4.3 Userspace media layer

- PipeWire: stream graph, format negotiation, buffering, scheduling, and media transport.
- WirePlumber: device discovery, graph linking, endpoint/profile selection, client permissions, and session policy.
- PipeWire-compatible application APIs are used by system components and apps through the supported runtime.
- Direct raw ALSA access is restricted to trusted system components, diagnostics, and controlled hardware tests; ordinary apps use the approved media API.

PipeWire's permission mechanism is not by itself the complete TALKEN application security model. WirePlumber policy and TALKEN's app broker/permission system must agree on which clients can access capture and playback resources. <https://pipewire.pages.freedesktop.org/wireplumber/policies/client_access.html>

### 4.4 Product policy layer

TALKEN Audio Policy Service is the single product-level authority for:

- Audio focus and interruption rules.
- Call/media/notification/alarm priority.
- Input and output route selection.
- User-visible mute and microphone privacy state.
- Route changes during calls.
- Bluetooth headset connection and disconnection behavior.
- Speakerphone and earpiece mode.
- Safe handling of unavailable or failed routes.
- Audio behavior across lock, suspend, low-power, thermal, and emergency states.

It configures or requests changes in PipeWire/WirePlumber through a narrow trusted interface. It does not implement a second media graph, replace PipeWire, or directly own ALSA hardware from the UI process.

## 5. Logical audio domains and routing

### 5.1 Capture domains

- **Call uplink:** microphone input routed only to the active telephony call path and approved call-processing chain.
- **Application capture:** granted through the TALKEN permission/portal model; caller identity and grant scope must be enforced.
- **System capture:** alarms, voice interaction, diagnostics, or accessibility only when explicitly justified and authorized.
- **No implicit ambient capture:** no general always-on microphone listener is assumed in v1.

### 5.2 Playback domains

- **Call downlink:** modem/IMS call audio to earpiece, speakerphone, or selected supported headset.
- **Media:** music, video, games, and other application playback.
- **Notifications:** short system and application alerts.
- **Alarm / urgent alert:** explicit high-priority alert path with user-visible policy.
- **Accessibility:** screen-reader and assistive audio, with defined priority and mixing/ducking behavior.
- **System feedback:** key tones, haptics-linked cues, and other brief UI sounds.

### 5.3 Route model

Candidate endpoints include earpiece, loudspeaker, wired audio if hardware provides it, USB audio, Bluetooth headset/hands-free, and other explicitly supported accessories.

Route availability is capability-driven. The UI must not display an endpoint as usable until the route is available and validated.

The service must handle:
- Device connect/disconnect during playback or a call.
- Route changes while call audio is active.
- Invalid or disappearing devices.
- Bluetooth profile negotiation failure.
- Audio graph restart and device re-enumeration.
- Concurrent media and call state transitions.
- User mute, hardware mute (if any), and software mute consistently.

## 6. Call audio architecture

The call path is safety- and usability-critical.

### 6.1 Ownership and path

- Telephony Service owns modem call state and the call-control lifecycle.
- Audio Policy Service owns the product audio route and call-audio policy.
- PipeWire/WirePlumber manage the host-side audio graph where the modem/SoC integration exposes audio to Linux userspace.
- The selected modem may expose PCM/I2S/TDM, USB audio, ALSA PCM, vendor DSP, or another interface. The actual path remains OPEN until modem and SoC selection.
- A modem-internal voice path may bypass some host graph processing. This must be explicitly documented and still expose safe, testable route/mute controls.

### 6.2 Required call behaviors

- Incoming and outgoing call setup, answer, reject, hangup, hold, and call waiting.
- Earpiece, speakerphone, and supported Bluetooth hands-free routes.
- Uplink mute and downlink volume controls.
- Route change during active call without unintended disconnect.
- Call audio start/stop synchronization with modem state.
- Screen-off and suspend/resume continuity where platform hardware supports it.
- Modem reset, audio device loss, and graph restart recovery.
- Emergency call audio behavior and a fallback path that does not depend on optional app services.

### 6.3 Voice processing

Candidate processing includes:
- Acoustic echo cancellation (AEC).
- Noise suppression (NS).
- Automatic gain control (AGC).
- Microphone array processing / beamforming.
- Wind-noise reduction.
- Voice activity detection where required.

Processing must be selected based on measured benefit, latency, CPU/DSP cost, licensing, maintainability, and interoperability. Avoid stacking multiple independent AEC/NS/AGC stages without a controlled signal-flow design. If modem or remote network already performs a function, avoid duplicate processing that degrades speech.

## 7. Acoustic and transducer architecture

### 7.1 Microphones

The microphone study must consider:
- Count and placement.
- Primary voice pickup and optional secondary noise-reference channels.
- Port geometry, mesh, gasket, water resistance, wind exposure, and contamination.
- Sensitivity, self-noise, SNR, frequency response, clipping, overload, and distortion.
- Mechanical coupling from speaker, haptics, chassis, and user grip.
- Digital microphone clocking and interface compatibility.
- Calibration and manufacturing tolerances.

No microphone count or array topology is selected in this document.

### 7.2 Earpiece and loudspeaker

The transducer study must consider:
- Speech intelligibility and frequency response.
- Maximum clean output and distortion.
- Receiver/loudspeaker leakage into microphones.
- Acoustic feedback and echo behavior.
- Mechanical chamber and port design.
- Amplifier efficiency, thermal limits, protection, and current peaks.
- Water/dust sealing and mesh attenuation.
- Orientation and hand occlusion.

A single loudspeaker is a valid baseline candidate. Stereo speakers or additional transducers require a measurable product benefit that justifies extra volume, power, cost, and tuning complexity.

### 7.3 Haptics coordination

Audio and haptic feedback are coordinated at the product-policy level so that vibration does not unintentionally mask speech or create acoustic/mechanical artifacts. Haptics architecture remains owned by the relevant hardware and UX documents.

## 8. Bluetooth, wired, and external audio

- BlueZ remains the Bluetooth host stack.
- PipeWire provides supported Bluetooth audio endpoints and codec integration.
- HFP/HSP are candidates for call audio; A2DP for media playback; LE Audio/BAP is optional and depends on controller, firmware, kernel, BlueZ, PipeWire, and interoperability validation.
- Do not assume every profile, codec, or role is supported merely because a component advertises the standard.
- Bluetooth call route and media route are separate policy states.
- Accessory microphone permission and route status must be clear to the user.
- USB audio may be supported if the selected USB-C/host/device architecture and power budget permit it.
- Analog headphone output is not assumed; it depends on selected codec/connector design.

BlueZ documents its stack and the split in which PipeWire provides audio endpoints and codecs for supported Bluetooth profiles. <https://bluez.github.io/>

## 9. Audio focus, interruption, and priority

The policy model must define deterministic behavior for:
- Active call vs media playback.
- Incoming call vs media and notification.
- Alarm vs media and call.
- Navigation/assistive prompts vs media.
- Microphone capture conflicts.
- Multiple application playback streams.
- Audio route removal and restoration.
- User-requested mute and privacy control.

The exact priority table and UX behavior are tracked for validation. A priority policy must not silently unmute a microphone, silently move private call audio to a loudspeaker, or expose a capture stream to another application.

## 10. Privacy and security

- Microphone capture is a protected capability.
- App capture requests flow through TALKEN Permission/Portal Broker and Audio Policy Service.
- Capture permission is scoped to the requesting application and use case.
- A system-owned microphone-use indicator is shown whenever an app or system component captures live microphone data, except narrowly defined hardware/boot cases that must be documented.
- User mute must be authoritative and observable; whether a physical electrical mute is feasible is hardware-dependent and OPEN.
- Apps cannot directly change privileged mixer controls, DSP firmware, codec registers, or call routing.
- Audio buffers and call streams are not written to persistent storage by default.
- Diagnostics must not record voice content. Any user-initiated audio recording requires explicit user intent, visible state, and an appropriate permission.
- Debug loopback and raw capture interfaces are disabled or tightly controlled in production.
- SELinux and service identities constrain access to audio devices and IPC.

## 11. Power and thermal behavior

- DAPM and runtime PM should disable unused codec paths and amplifiers.
- PipeWire/WirePlumber should avoid persistent idle streams and unnecessary graph wakeups.
- Audio clocks, DSPs, amplifiers, and microphones are enabled only for active routes or justified low-power use cases.
- Call continuity takes precedence over ordinary media power saving.
- Low battery and thermal policies may reduce nonessential media effects, background capture, and optional processing; they must not silently degrade an active emergency call path.
- Volume limits, amplifier protection, and thermal shutdown remain enforced by the appropriate hardware/driver layer.
- Measure idle, playback, capture, speakerphone, Bluetooth, and call workloads separately.

DAPM is specifically designed to power down unused parts of portable audio subsystems based on active audio routes. <https://www.kernel.org/doc/html/latest/sound/soc/dapm.html>

## 12. Failure handling and degraded modes

| Failure | Required behavior |
|---|---|
| PipeWire restart | Recover streams and routes; call state remains owned by Telephony Service |
| WirePlumber failure | Prevent unsafe automatic routing; recover policy manager and re-establish approved routes |
| Audio device unavailable | Report unavailable route; use a validated fallback if safe |
| Bluetooth disconnect | Move call to a safe local route with explicit UX feedback; do not drop call solely due to headset loss |
| Microphone permission revoked | Stop app capture promptly; do not affect unrelated call capture |
| DSP/codec fault | Mute or disable affected path safely; report diagnostics without leaking audio |
| Thermal/overcurrent protection | Hardware protection wins; inform user and preserve critical call behavior where physically possible |
| Modem audio path loss | Keep call control state coherent; attempt recovery or terminate with explicit failure |

## 13. Observability and diagnostics

Trusted diagnostics should capture:
- Active endpoint and route transitions.
- Audio graph state and stream errors.
- Sample rate, format, channel count, and negotiated profile.
- XRuns, underruns, overruns, latency estimates, and restart counts.
- Codec/amplifier fault and thermal events.
- Call route and modem-audio synchronization state.
- Power state and active audio widgets.

Diagnostics must exclude raw voice data, call content, and unnecessary personal metadata. Production log level and retention are bounded.

## 14. Verification and acoustic validation

Validation occurs at several stages:

### 14.1 Electrical and platform tests

- PCM/DAI clocking, sample formats, channel mapping, and synchronization.
- Codec controls, mixer routes, DAPM transitions, pop/click behavior.
- Amplifier gain, clipping, overcurrent, thermal and shutdown protection.
- Suspend/resume, runtime PM, and idle power.
- XRun, underrun, overrun, buffer, and latency tests.

### 14.2 Acoustic tests

- Frequency response and sensitivity for each transducer.
- Microphone sensitivity, SNR, self-noise, distortion, and clipping.
- Earpiece and speaker loudness, distortion, and intelligibility.
- Acoustic echo and feedback under representative call levels.
- Noise suppression and voice pickup across realistic environments.
- Wind, hand coverage, grip, orientation, case/accessory, and enclosure tolerance tests.
- Mechanical vibration and haptic interference.
- Hearing-safety and maximum-output compliance for the applicable markets and standards.

### 14.3 End-to-end tests

- Two-way calls through target operator/modem paths.
- Calls in quiet, street, vehicle, and other representative acoustic conditions.
- Speakerphone and Bluetooth hands-free.
- Route switching during active calls.
- Concurrent notification/media interruption behavior.
- Call continuity across screen-off and suspend.
- Emergency call audio path feasibility and fallback.
- Long-duration call thermal and power behavior.

No acoustic performance, hearing-safety compliance, or operator call-quality claim is accepted based on simulation alone. Final validation requires representative enclosure hardware and controlled measurements.

## 15. Requirements

- **AUD-001:** TALKEN MUST provide a single product-level Audio Policy Service for system audio focus, routing, interruption, and privacy state.
- **AUD-002:** Telephony Service MUST remain authoritative for call state; Audio Policy Service MUST own host audio routing policy.
- **AUD-003:** The selected Linux platform MUST expose maintained ALSA support for its audio hardware.
- **AUD-004:** ASoC SHOULD be used for embedded SoC/codec integration where the selected platform supports it.
- **AUD-005:** PipeWire MUST be the baseline userspace audio graph and stream transport.
- **AUD-006:** WirePlumber MUST provide session/device policy, configured with TALKEN-specific rules and access controls.
- **AUD-007:** Ordinary applications MUST NOT receive unrestricted raw ALSA, mixer, codec-register, or privileged audio-device access.
- **AUD-008:** Application microphone capture MUST be permission-mediated and attributable to an application identity.
- **AUD-009:** Live microphone capture MUST have a system-owned user-visible indicator.
- **AUD-010:** User mute and microphone privacy state MUST be consistent across app and system capture paths.
- **AUD-011:** Audio routing MUST define call, media, notification, alarm, and accessibility behavior.
- **AUD-012:** A route failure or Bluetooth disconnect MUST NOT silently terminate an otherwise active call when a validated local fallback exists.
- **AUD-013:** The call path MUST support earpiece, loudspeaker, and validated Bluetooth hands-free routes where those endpoints exist.
- **AUD-014:** Call route changes MUST be possible without unintended call teardown.
- **AUD-015:** Voice processing MUST avoid uncontrolled duplicate AEC, NS, or AGC stages.
- **AUD-016:** Audio graph and hardware failures MUST be recoverable without corrupting telephony call state.
- **AUD-017:** Unused audio hardware paths MUST be power-gated through supported DAPM/runtime-PM mechanisms.
- **AUD-018:** Audio idle streams, clocks, and background processing MUST be minimized and measured.
- **AUD-019:** Audio diagnostics MUST NOT persist voice content by default.
- **AUD-020:** Production debug capture and loopback interfaces MUST be disabled or tightly controlled.
- **AUD-021:** Acoustic performance MUST be measured on representative enclosure hardware.
- **AUD-022:** Speaker, earpiece, microphone, amplifier, and DSP selections MUST be justified by measurable product requirements.
- **AUD-023:** The audio subsystem MUST define safe amplifier, thermal, and output-level behavior for selected hardware.
- **AUD-024:** Bluetooth profile and codec support MUST be verified on the selected controller/firmware/software combination.
- **AUD-025:** Emergency-call audio feasibility and fallback MUST be included in end-to-end validation.
- **AUD-026:** Accessibility audio MUST be included in focus, interruption, routing, and power-policy tests.

## 16. Open decisions and required validation

1. Candidate SoC, codec, audio interfaces, and maintained ASoC driver support.
2. Modem audio transport and whether voice processing occurs in modem, SoC DSP, or host userspace.
3. Microphone count, type, placement, and optional array/beamforming design.
4. Earpiece and loudspeaker count, size, enclosure volume, amplifier, and acoustic chamber.
5. Whether a dedicated audio DSP is justified by measured power/quality benefit.
6. Required Bluetooth profiles, roles, codecs, and LE Audio support.
7. USB audio and analog headphone support.
8. Hardware microphone mute feasibility.
9. Exact audio focus/ducking/priority policy and accessibility interaction.
10. Acoustic acceptance targets, measurement standards, and hearing-safety obligations for target markets.
11. Audio calibration method and production-line test fixtures.
12. PipeWire/WirePlumber version, configuration, embedded resource footprint, and Yocto integration.
13. Whether any always-on low-power voice feature is required; default is deferred and not assumed.

## 17. Exit criteria

This architecture can be promoted to an implementation baseline when:
- A candidate platform demonstrates stable ALSA/ASoC capture and playback.
- PipeWire/WirePlumber run reliably within the embedded RAM/CPU/idle-power budget.
- Audio Policy Service provides deterministic call/media/notification routing.
- Two-way calls operate through a candidate modem path with validated local routes.
- Microphone permission and indicator behavior pass security tests.
- Acoustic measurements demonstrate the accepted call and media targets on representative enclosure hardware.
- Runtime power management and audio idle power are measured.
- Recovery tests cover device loss, service restart, Bluetooth disconnect, and modem reset.
- Applicable hearing-safety and product standards are identified and tested.

## 18. References

- Linux ALSA / ASoC documentation: https://www.kernel.org/doc/html/latest/sound/index.html
- Linux ASoC overview: https://www.kernel.org/doc/html/latest/sound/soc/index.html
- Linux ASoC DAPM: https://www.kernel.org/doc/html/latest/sound/soc/dapm.html
- PipeWire documentation: https://docs.pipewire.org/
- PipeWire overview: https://docs.pipewire.org/page_overview.html
- PipeWire session manager: https://docs.pipewire.org/page_session_manager.html
- WirePlumber documentation: https://pipewire.pages.freedesktop.org/wireplumber/
- WirePlumber client access control: https://pipewire.pages.freedesktop.org/wireplumber/policies/client_access.html
- BlueZ: https://bluez.github.io/
- BlueZ HFP protocol trace documentation: https://github.com/bluez/bluez/blob/master/doc/btmon-hfp.rst
- [06 — Power Architecture](06-power-architecture.md)
- [07 — Security Architecture](07-security-architecture.md)
- [09 — Application Architecture](09-application-architecture.md)
- [10 — System Services Architecture](10-system-services-architecture.md)
- [15 — Connectivity, Radio and RF Architecture](15-connectivity-radio-and-rf-architecture.md)


## 19. Privacy Dashboard and microphone indicator integration

Audio Policy Service remains authoritative for product-level capture policy and MUST provide trustworthy, attributable microphone capture state to the system indicator/dashboard path. PipeWire/WirePlumber and the selected audio backend must be integrated so an app cannot suppress the indicator by bypassing the normal client policy. The indicator represents live capture, not merely a granted microphone permission.

User mute, hardware electrical mute (if later supported), capture suspension and backend unavailability must be represented as distinct states where the platform can verify them. Revocation must stop the app capture path and invalidate active stream access without disrupting unrelated trusted telephony paths.

See [21 — Privacy Controls, Permissions and Security Transparency](21-privacy-controls-permissions-and-security-transparency.md). No hardware mute switch is selected.


## Accessibility speech and multimodal feedback

Speech output for assistive technology is a first-class audio workload. Audio Policy Service MUST coordinate speech routing and interruption with calls, alarms and notifications under an explicit policy; exact priority details require validation. Haptics and sounds MUST NOT be the only indication of critical state. Spoken content remains subject to BFU/AFU and lock-screen privacy restrictions. See Stage 22 for requirements and test cases.
