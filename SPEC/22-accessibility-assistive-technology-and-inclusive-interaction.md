# 22 — Accessibility, Assistive Technology and Inclusive Interaction

> **Status:** Draft  
> **Architecture decision:** ADR-0019 — PROPOSED  
> **Implementation maturity:** Requirements and logical architecture only; no target-device integration or usability validation has been completed.

## 1. Purpose

This document defines accessibility as a cross-platform property of TALKEN. It covers semantic UI exposure, assistive technology, visual and auditory presentation, motor interaction, cognitive load, haptics, telephony, notifications, lock-screen behavior, and power-aware operation.

The objective is not to create a separate accessibility interface. The normal TALKEN experience and its system services must expose usable, equivalent interaction paths wherever technically possible.

## 2. Goals and non-goals

TALKEN MUST:
- Provide discoverable semantic roles, names, values, states and actions for system UI and supported applications.
- Support screen reading and configurable speech output without making speech the only accessible path.
- Allow users to adjust text scale, contrast, motion, color presentation and interaction timing.
- Provide alternatives to precision touch and complex gestures.
- Make important sound, call and notification events available through visual and/or haptic alternatives where appropriate.
- Preserve accessibility settings across reboot and ordinary updates.
- Keep assistive features responsive while respecting power, thermal, privacy and resource limits.

This document does not select a screen-reader engine, speech synthesizer, voice, language pack, display technology, input device, haptic actuator or accessibility vendor. It does not claim that every third-party application will be accessible merely because the platform exposes accessibility APIs.

## 3. Architectural principles

1. **Semantic before visual:** controls expose meaning and actions, not merely coordinates, pixels or decorative labels.
2. **Equivalent outcomes:** an essential action should not require one exclusive sensory or motor channel when a reasonable alternative can be provided.
3. **User control:** accessibility settings are owner-controlled, reversible and understandable.
4. **No forced mode:** assistive technology must coexist with ordinary interaction; avoid trapping the user in a special mode.
5. **Graceful degradation:** failure or absence of a speech engine, haptic device or external input must not make core telephony and device control inaccessible.
6. **Privacy:** speech output, spoken notifications and accessibility event streams must not disclose sensitive content in locked or public contexts.
7. **Power awareness without silent disablement:** resource-saving policy may offer reduced service or warn the owner, but MUST NOT silently disable an explicitly enabled critical assistive function.

## 4. Semantic accessibility architecture

### 4.1 UI semantics

The TALKEN shell and first-party applications MUST expose accessible names, roles, values, states, relationships, focus order and actionable operations through a platform-supported accessibility interface.

- Every interactive control MUST have a meaningful accessible name.
- Icon-only controls MUST expose an equivalent textual name.
- Dynamic changes such as incoming calls, validation errors, permission results and notification updates MUST be announced through appropriate accessibility events.
- Focus order MUST follow the logical task order and remain predictable.
- Focus MUST be visible and MUST NOT be represented by color alone.
- Decorative elements MUST be excluded from navigation unless they convey meaningful information.
- Controls MUST expose disabled, selected, expanded, checked, busy and error states when applicable.
- Custom-painted Qt Quick controls MUST implement equivalent semantics and actions; visual resemblance to a standard control is not sufficient.
- Applications MUST NOT use accessibility announcements as a channel for unsolicited advertising or unrelated content.

### 4.2 Platform interface

Qt Quick accessibility support is the initial integration path to evaluate because Qt 6 / Qt Quick is the selected UI baseline. The platform MUST validate how Qt's accessibility interfaces bridge to the Linux desktop accessibility stack and the selected assistive technology.

The exact AT-SPI, D-Bus, toolkit bridge, compositor and screen-reader composition remains OPEN pending a working Yocto prototype. No specific screen reader is selected by this document.

A versioned TALKEN accessibility service/API MAY coordinate global settings and privileged system announcements, but it MUST NOT replace standard toolkit accessibility semantics or become a proprietary requirement for ordinary applications to expose their controls.

## 5. Assistive technology

### 5.1 Screen reader and speech

TALKEN SHOULD provide an integrated, owner-controllable screen-reading experience with:
- Spoken labels, roles, values, state changes and navigation context.
- Predictable focus traversal and rotor/list-style navigation where useful.
- Adjustable speech rate, volume, verbosity and interruption behavior.
- Language and voice selection subject to installed engine and voice availability.
- A discoverable way to start, stop, pause and configure speech, including during setup and authentication.
- A non-speech fallback for critical information.

Speech synthesis and recognition components MUST be treated as replaceable providers behind stable interfaces. Network access MUST NOT be required for core local screen reading when a suitable local engine is installed and technically supported. Cloud speech services are not assumed or enabled by this architecture.

Speech recognition/voice control is optional and separate from screen reading. Microphone access must use the existing audio permission and privacy-indicator architecture.

### 5.2 Braille and external assistive devices

The platform SHOULD preserve a path to refreshable Braille displays and other assistive peripherals through maintained Linux interfaces and supported transports. Bluetooth, USB and other transports remain conditional on selected hardware and validated stack support.

No Braille device, transport or driver is selected here. The platform must not promise compatibility before end-to-end testing.

## 6. Visual accessibility

The system MUST provide user-adjustable:
- Text and interface scaling with layout reflow rather than clipping.
- Contrast modes and clear focus/selection states.
- Color-independent status communication; color MUST NOT be the sole carrier of meaning.
- Reduced-motion behavior and controls to disable nonessential animation.
- Brightness and legibility settings that cooperate with display and power policy.
- Support for system font fallback and script shaping across supported locales.

Exact minimum contrast ratios, text-size ranges, scaling steps and conformance targets must be specified in the UX validation plan after the design system and target display are available. Text scaling must not hide critical controls or system warnings.

## 7. Motor and alternative input

All essential system actions SHOULD be reachable without precision multi-touch gestures. The shell MUST provide semantic alternatives for gestures used for navigation, task switching, dismissal and confirmation.

The architecture must support evaluation of:
- Switch-style single or multi-switch scanning.
- Keyboard and external pointing-device navigation.
- Larger touch targets and adjustable touch/hold timing.
- Reduced need for repeated or simultaneous gestures.
- Accidental-touch mitigation that does not make intended input unreliable.
- Voice control as an optional input modality, subject to explicit microphone access.

Physical control mapping remains open under the Display and Input Architecture. No particular button count, actuator or accessory is selected.

## 8. Audio, haptics and multimodal feedback

- Critical audible information SHOULD have an optional visual and/or haptic equivalent where meaningful.
- Haptic feedback MUST be configurable and MUST NOT be the only indication of a critical state.
- Audio focus and interruption rules remain owned by Audio Policy Service.
- Accessibility speech receives explicit priority policy, but MUST NOT unexpectedly mask emergency or active-call audio; detailed arbitration requires a dedicated UX and audio test matrix.
- Speech volume and routing must be independently configurable where the underlying platform supports it.
- Haptic requests must pass through the existing policy-controlled haptic interface and Power Manager constraints.
- Users MUST be able to disable nonessential haptics and sounds without losing essential visual state information.

## 9. Core phone workflows

Accessibility MUST be designed and tested for:
- First boot, setup, owner authentication and recovery.
- Lock screen, incoming call, answering/rejecting, active call and emergency-call flows.
- Dial pad, contacts, call history and messaging.
- Notifications, quick settings and system dialogs.
- Permission prompts, privacy indicators and Privacy Dashboard.
- Battery, charging, thermal and update/recovery warnings.
- App installation, launch, switching and termination.

Sensitive notification and spoken content MUST follow BFU/AFU and lock-screen privacy policy. A screen reader MUST NOT reveal redacted notification content before first unlock. While locked, the owner may configure whether selected categories can be spoken, but the default MUST preserve existing privacy restrictions.

Emergency calling MUST remain reachable through an accessible path and MUST NOT depend on a third-party app or optional cloud service. The exact emergency interaction and regional requirements remain governed by the telephony and regulatory specifications.

## 10. Accessibility settings and persistence

Accessibility settings are owner preferences stored through the existing trusted settings/configuration path. They MUST:
- Be available during first-run setup and recoverable after a reset.
- Persist across ordinary updates and reboot.
- Be applied consistently to system UI and exposed to applications through documented APIs where appropriate.
- Be protected from modification by ordinary applications.
- Support a safe reset/recovery path if a setting makes interaction difficult.
- Avoid exposing sensitive owner preferences to applications without a clear need.

A hardware-independent recovery gesture or alternate control path is desirable, but its implementation depends on the physical input design and must not be assumed.

## 11. Service boundaries and failure behavior

- Session Manager / system shell owns global presentation, focus coordination and user-facing accessibility controls.
- Toolkit/compositor accessibility interfaces expose UI semantics.
- Accessibility speech and external-device adapters are provider components, not owners of app data or permission policy.
- Audio Policy Service owns audio routing and priority.
- Input policy and compositor own focus/input dispatch.
- Power Manager coordinates resource and suspend policy.
- Authentication, Telephony, Notification and Permission services retain their existing domain authority.

Assistive providers MUST be restartable without corrupting application state. If a provider fails, the system SHOULD expose a clear status and recovery action through another available modality. A failed screen reader must not block touch, physical input or emergency calling. A failed speech engine must not silently change permission state or discard accessibility preferences.

## 12. Power, performance and thermal constraints

Accessibility features are first-class workloads and must be included in power/performance measurements.

- Event-driven semantic updates are preferred over continuous screen polling or image recognition.
- Speech engines SHOULD use efficient buffering and stop processing when not needed.
- Background speech/recognition MUST be explicit, bounded and permission-controlled.
- The system SHOULD expose battery impact where it can be measured reliably.
- Thermal safety overrides performance, but the owner must receive an accessible explanation if a feature is degraded.
- Suspend/resume MUST restore enabled accessibility services and input state reliably.
- No numeric CPU, memory, latency or battery target is selected without a working prototype and representative workload.

## 13. Security and privacy

Accessibility interfaces can expose on-screen content and trigger actions. Therefore:
- Accessibility event streams and control APIs MUST be restricted to trusted system components and explicitly authorized assistive providers.
- Ordinary apps MUST NOT obtain global screen contents, cross-app focus data or arbitrary input injection through accessibility APIs.
- Enabling a privileged assistive provider MUST require an explicit owner action and clear explanation of its capabilities.
- Accessibility permissions MUST be independently reviewable and revocable where revocation does not strand the owner; a safe alternative input path must be preserved.
- Spoken output MUST respect lock-screen privacy and sensitive-content redaction.
- Accessibility logs MUST NOT store screen contents, typed text, speech transcripts or other personal content by default.
- Remote accessibility/control services are not assumed and MUST NOT be enabled by default.

## 14. Requirements

### Semantic and platform

- **A11Y-001:** System UI MUST expose accessible names, roles, values, states and actions.
- **A11Y-002:** Focus order MUST be logical, stable and visibly represented.
- **A11Y-003:** Custom Qt Quick controls MUST expose equivalent accessibility semantics.
- **A11Y-004:** Dynamic critical state changes MUST generate appropriate accessibility events.
- **A11Y-005:** Platform accessibility integration MUST be validated on the Yocto target image.

### Assistive technology

- **A11Y-006:** TALKEN SHOULD provide configurable screen reading and speech output.
- **A11Y-007:** Core screen-reading operation SHOULD be available without network access when local providers are installed.
- **A11Y-008:** Speech and external assistive providers MUST be replaceable without changing core service contracts.
- **A11Y-009:** External Braille and assistive-device support SHOULD be evaluated against maintained Linux interfaces.

### Visual and motor

- **A11Y-010:** Text scaling MUST preserve content and control reachability.
- **A11Y-011:** Color MUST NOT be the sole carrier of critical information.
- **A11Y-012:** Reduced-motion and contrast controls MUST be available.
- **A11Y-013:** Essential navigation MUST have alternatives to precision gestures.
- **A11Y-014:** Keyboard and alternative input navigation SHOULD be supported.

### Phone workflows and privacy

- **A11Y-015:** Setup, authentication, telephony, emergency, notification and permission workflows MUST be accessibility-tested.
- **A11Y-016:** Speech output MUST respect BFU/AFU and lock-screen redaction.
- **A11Y-017:** Privileged accessibility providers MUST require explicit owner authorization.
- **A11Y-018:** Accessibility event streams MUST NOT grant ordinary apps unrestricted cross-app observation or input injection.
- **A11Y-019:** Accessibility preferences MUST persist across reboot and normal system updates.
- **A11Y-020:** Provider failure MUST NOT disable unrelated input paths or emergency calling.

### Power and validation

- **A11Y-021:** Accessibility workloads MUST be included in power, thermal and responsiveness validation.
- **A11Y-022:** Suspend/resume MUST restore configured accessibility state.
- **A11Y-023:** The project MUST maintain a workflow-based accessibility test matrix with representative assistive technologies and users.
- **A11Y-024:** No accessibility capability may be described as supported until its integration and relevant workflows have verification evidence.

## 15. Validation plan

Validation must include:
1. Semantic inspection of every first-party shell surface and custom control.
2. Keyboard-only and switch-style navigation through core workflows.
3. Screen-reader operation during setup, unlock, calls, notifications and settings.
4. Text scaling, contrast, reduced motion and localization/layout stress tests.
5. Lock-screen/BFU spoken-content privacy tests.
6. Provider crash, restart, missing-device and suspend/resume tests.
7. Power and thermal measurements with representative assistive workloads.
8. Usability sessions with people who use relevant assistive technologies; automated checks alone are insufficient.

No validation is claimed by this document.

## 16. Open decisions

- Screen-reader and speech provider selection.
- Linux accessibility bridge and AT-SPI integration details.
- Local TTS language/voice availability and packaging.
- Braille and switch-device transport/driver support.
- Exact visual conformance targets and text-scale ranges.
- Speech/audio arbitration details for calls, alarms and notifications.
- Physical controls and recovery path.
- Accessibility event retention and diagnostics policy.
- Target hardware performance and energy budgets.

## 17. Related specifications

- [11 — User Experience Architecture](11-user-experience-architecture.md)
- [12 — Display and Input Architecture](12-display-and-input-architecture.md)
- [09 — Application Architecture](09-application-architecture.md)
- [10 — System Services Architecture](10-system-services-architecture.md)
- [16 — Audio and Acoustic Architecture](16-audio-and-acoustic-architecture.md)
- [06 — Power Architecture](06-power-architecture.md)
- [07 — Security Architecture](07-security-architecture.md)
- [ADR-0019 — Accessibility and Inclusive Interaction](decisions/ADR-0019-accessibility-and-inclusive-interaction.md)


## Localization and accessibility integration (Stage 23)

Accessible names, roles, announcements, focus order and error messages MUST follow the active UI language and preserve correct bidirectional rendering. Locale changes MUST NOT break semantic relationships or focus. Screen-reader language/voice selection SHOULD follow the relevant content language where the provider supports it, without assuming one voice is available for every locale. See Stage 23 for normative requirements.
