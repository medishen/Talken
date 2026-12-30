# 12 — Display and Input Architecture

> **Status:** Draft  
> **Architecture maturity:** Logical display and input paths proposed; physical technologies, dimensions, interfaces, and component selections remain OPEN  
> **Related decision:** [ADR-0009 — Compositor-Centered Display and Input Pipeline](decisions/ADR-0009-display-input-pipeline.md)

## 1. Purpose

This document translates TALKEN's user-experience and system architecture into requirements for visual output, touch input, physical controls, and tactile feedback.

It defines responsibility boundaries, hardware/software interfaces, power behavior, security constraints, and validation criteria. It is an architecture and requirements document, not a component selection or industrial-design specification.

The display and touch subsystem requirements already present in [04 — Hardware Architecture](04-hardware-architecture.md) remain valid. Enclosure packaging, structural support, sealing, thermal integration, and serviceability are coordinated by [13 — Mechanical and Industrial Design Architecture](13-mechanical-and-industrial-design-architecture.md). This document elaborates them and adds the software, interaction, and verification contracts.

## 2. Scope and non-goals

In scope:

- Display panel, display link, display controller/driver, composition, brightness, and panel power states.
- Touch sensor/controller, Linux input reporting, input routing, coordinate transformation, and wake behavior.
- Physical buttons and switches as possible user-input paths.
- Haptic feedback and its policy boundary.
- Accessibility, latency, responsiveness, energy, privacy, and subsystem failure behavior.

Not selected by this document:

- LCD, OLED, microLED, or another panel technology.
- Panel size, aspect ratio, resolution, pixel density, refresh rate, brightness values, or color target.
- Display connector/link, controller, bridge, touch technology, touch-controller vendor, or bus.
- Number, location, shape, travel, and force of physical keys.
- Haptic actuator type, construction, or vendor.
- SoC, GPU, PMIC, board layout, or mechanical enclosure.

Those choices remain OPEN until they can be compared against product requirements, datasheets, prototypes, measured workload, supply availability, and mechanical integration.

## 3. Inherited architecture constraints

The design MUST preserve the decisions and boundaries in:

- [03 — System Architecture](03-system-architecture.md)
- [04 — Hardware Architecture](04-hardware-architecture.md)
- [05 — Software Architecture](05-software-architecture.md)
- [06 — Power Architecture](06-power-architecture.md)
- [07 — Security Architecture](07-security-architecture.md)
- [09 — Application Architecture](09-application-architecture.md)
- [10 — System Services Architecture](10-system-services-architecture.md)
- [11 — User Experience Architecture](11-user-experience-architecture.md)

In particular:

- Linux is the kernel baseline; Wayland and Qt 6 / Qt Quick are the selected graphical software baseline.
- The TALKEN shell is trusted platform software delivered in the signed platform image.
- Installable applications use the application sandbox and receive protected capabilities through portals or narrow TALKEN brokers.
- The Power Manager owns product-level power policy. The UI may request a state change but is not the policy authority.
- System services and the kernel enforce access to hardware; hiding a UI control is not a security boundary.
- Semantic actions such as Home, Back, App Switcher, Confirm, and Cancel are defined by the UX architecture. Their physical or gesture mappings remain OPEN.

## 4. Logical subsystem model

The display and input architecture has four cooperating paths:

1. Visual output: panel and display hardware to the compositor and rendered surfaces.
2. Touch input: touch sensor and controller to the Linux input subsystem, compositor, and focused surface.
3. Physical input: hardware keys and switches to the Linux input subsystem and system policy.
4. Tactile feedback: an authorized system or application request through a policy-controlled interface to a haptic actuator.

A logical block diagram:

    Display panel / drive electronics
        -> display link / bridge
        -> Linux DRM/KMS driver
        -> Wayland compositor
        -> TALKEN shell or focused application

    Touch sensor / controller
        -> controller bus and interrupt
        -> Linux input driver and input core
        -> evdev
        -> Wayland compositor input seat
        -> TALKEN shell or focused application

    Physical keys / switches
        -> GPIO, key controller, or platform input driver
        -> Linux input core
        -> system input policy / compositor
        -> semantic system action

    Shell or authorized application
        -> haptic request API / system policy
        -> haptic driver
        -> actuator

These are logical paths. Several blocks may share a chip, kernel driver, process, or service. Physical integration MUST NOT collapse the security, ownership, or power-policy boundaries.

## 5. Display architecture

### 5.1 Responsibilities

The display subsystem is responsible for:

- Presenting the trusted shell and application surfaces.
- Reporting supported display modes and relevant hardware capabilities.
- Applying brightness and display power requests.
- Supporting rotation and coordinate transforms where required.
- Entering low-power and off states without unnecessary CPU/GPU activity.
- Recovering from panel, link, or display-controller errors where possible.

The panel, display controller, kernel driver, compositor, shell, and applications have distinct responsibilities. Application code MUST NOT become responsible for programming panel registers, display links, or display-controller hardware.

### 5.2 Rendering and presentation path

The preferred software integration is a Linux DRM/KMS display driver managed by the Wayland compositor.

- The kernel driver owns hardware-specific display-controller, connector, bridge, panel, and plane details.
- DRM/KMS exposes display modes and presentation capabilities to the compositor.
- The compositor owns composition, surface visibility, presentation scheduling, and routing between the system shell and application surfaces.
- Qt Quick renders shell and application content through the selected graphics backend.
- Applications submit normal Wayland surfaces; they MUST NOT access DRM device nodes or take over display hardware directly.
- A legacy framebuffer path MUST NOT be the production presentation architecture. It MAY be used temporarily for bring-up or diagnosis if documented.

Atomic KMS operations SHOULD be used when the selected driver supports them correctly. The exact KMS features, planes, formats, modifiers, synchronization, hardware composition, and damage-tracking behavior MUST be verified on the target platform. A nominal DRM/KMS interface does not prove that a SoC has a complete or performant driver.

### 5.3 Panel and interface requirements

The panel and its electrical interface MUST be evaluated as an integrated stack, including:

- Panel, cover glass, touch layer, optical bonding, and any protective layers.
- Display link, bridge, lane count, timing, bandwidth, and connector.
- Power rails, sequencing, reset, enable, and shutdown timing.
- Brightness control and its supported operating range.
- Thermal behavior and sustained brightness capability.
- Mechanical tolerances, flex routing, assembly, and repair implications.
- Driver and firmware availability, maintenance status, and recovery behavior.

MIPI DSI is a plausible mobile-display interface, not a TALKEN selection. Other technically suitable interfaces MAY be considered if they meet the product, software, power, sourcing, and mechanical requirements.

### 5.4 Optical and visual quality

Display candidates MUST be compared using measured behavior, not resolution or peak brightness alone.

The evaluation MUST include:

- Indoor, outdoor, and direct-sunlight readability.
- Minimum comfortable brightness in dark environments.
- Viewing angle, contrast, reflection, glare, and uniformity.
- Color reproduction and white-point consistency.
- Text clarity at the intended viewing distance and UI scale.
- Refresh behavior, motion clarity, and visible latency.
- Flicker or modulation behavior at representative brightness settings, including any PWM-based dimming.
- Cover-glass durability and expected touch-stack effects.

Target values are OPEN. They must be defined after representative use cases and candidate modules have been compared.

### 5.5 Resolution, scaling, and layout independence

The shell and applications MUST NOT treat physical pixels as their design units.

- UI layout SHOULD use Qt's device-independent coordinate model.
- The platform MUST provide a consistent scale factor derived from the selected panel's physical dimensions and pixel density.
- Text scaling and accessibility settings MUST remain independent of native pixel resolution.
- Assets MUST support the selected scale factors without requiring application-specific knowledge of the panel's native resolution.
- Layouts MUST be tested at the actual physical size, not only in a desktop simulator.
- Safe areas, rounded corners, cutouts, and any non-rectangular usable regions MUST be represented through platform-provided geometry rather than hard-coded assumptions in each app.

Orientation policy and allowed rotation modes remain OPEN. The coordinate transform between panel orientation, touch coordinates, and compositor surfaces MUST be consistent.

### 5.6 Brightness and display control ownership

The Power Manager owns global product policy. The display driver exposes supported hardware controls. The compositor applies presentation-related changes. The Settings UI requests changes and reports confirmed state.

- Brightness MUST be controllable independently of application content.
- Where applicable, the Linux backlight framework SHOULD be used rather than a private application-specific hardware interface. For emissive panels or panels with different control models, the appropriate maintained kernel interface MUST be selected.
- The platform MUST distinguish requested brightness from actual hardware brightness when the driver reports a difference.
- Automatic brightness MAY be provided if an ambient-light sensor is selected and its power, privacy, calibration, and failure behavior are justified.
- Applications MUST NOT set global display brightness directly. Any future scoped app capability requires an explicit product and security decision.
- Brightness changes MUST be rate-limited or smoothed where needed to prevent distracting oscillation, without making the control feel unresponsive.

## 6. Display power states

The software and hardware design MUST support explicit display states coordinated with the Power Manager.

| State | Required behavior |
|---|---|
| Active | Panel is presenting the current display mode and accepts normal input. |
| Dimmed | Visual output remains available at reduced brightness; policy controls whether touch remains active. |
| Off | Panel emission/backlight is disabled and the display pipeline enters its lowest practical inactive state. |
| Doze / low-refresh | Optional state for a demonstrated product need; refresh and active display circuitry are reduced where supported. |
| Recovery | Minimum display capability needed for trusted update, diagnostics, or recovery UI. |

Doze, always-on display, partial refresh, and self-refresh are candidate capabilities, not v1 requirements. They MUST NOT be added merely because a panel advertises them; their user value, power cost, burn-in behavior, reliability, and software support must be measured.

Screen-off MUST NOT be interpreted as system suspend. CPU, modem, audio, notification, and background-service behavior remains governed by the power and service architectures.

## 7. Touch input architecture

### 7.1 Controller and kernel boundary

The touch controller MUST be represented through a maintained Linux input driver wherever practical.

- The driver reports contacts, coordinates, contact lifecycle, and supported attributes through the Linux input subsystem.
- The kernel input core and evdev provide the userspace event interface.
- The Wayland compositor owns the input seat, focus, routing, and delivery of touch events to the appropriate surface.
- Qt Quick receives normal toolkit-level touch and pointer events.
- Application code MUST NOT depend on controller registers, bus transactions, vendor-specific raw packets, or hard-coded sensor coordinates.

The touch controller may use I2C, SPI, or another supported interface. The bus and interrupt design remain OPEN until candidate hardware is known.

### 7.2 Multi-touch reporting

Where multi-touch is required, the controller and driver SHOULD use the Linux Type B multi-touch protocol with stable contact tracking and correct slot lifecycle reporting.

The required contact count is OPEN. It must be derived from the interaction model and validated against pinch/zoom, rotation, accessibility, accidental-contact rejection, and any supported stylus or other input modes.

The driver MUST correctly report contact creation, movement, release, synchronization, and cancellation behavior. Unsupported attributes such as pressure, orientation, or tool type MUST NOT be fabricated.

### 7.3 Coordinate, calibration, and edge behavior

- Touch coordinates MUST map correctly to the active display orientation and usable surface.
- Calibration data, if required, MUST be owned by the platform and applied consistently.
- Edge and corner accuracy MUST be tested at the physical boundaries.
- The driver and compositor MUST agree on scaling, rotation, and any excluded safe areas.
- Touch input MUST remain stable across reboot, display mode changes, suspend/resume, and controller reset.
- Touch firmware and configuration updates MUST follow the platform's authenticated update policy.

### 7.4 Touch quality and rejection

Evaluation MUST include:

- End-to-end touch-to-visible-response latency.
- Coordinate accuracy and repeatability across the panel.
- Jitter, dropped events, and contact tracking stability.
- Edge and corner behavior.
- Multi-touch separation and tracking.
- Palm and accidental-contact rejection.
- Performance during charging and under electrical noise.
- Performance with supported screen protectors, moisture, and gloves.
- Temperature variation and long-session stability.
- Controller power consumption and wake behavior.

Water, glove, stylus, and wet-touch support are product capabilities to evaluate, not assumed properties.

## 8. Input routing, gestures, and applications

### 8.1 Compositor as the routing authority

The Wayland compositor is the trusted routing point for pointer and touch input.

- The compositor MUST route events according to the active seat, focus, surface ownership, and system policy.
- Ordinary applications MUST NOT receive unrestricted access to raw input device nodes.
- An application receives input intended for its surface, not a global copy of all touch, key, or switch activity.
- System-reserved navigation and security actions MUST be handled by the trusted shell or system input policy.
- The compositor and shell MUST define deterministic behavior when a system gesture competes with an application gesture.

### 8.2 Gesture conflict rules

The UX architecture defines semantic actions; this document defines their input constraints.

- The shell MUST reserve any physical regions or gesture sequences needed for global navigation and trusted system actions.
- Applications MUST be informed of the usable interaction area and MUST NOT assume they own reserved global gesture regions.
- App workflows MUST have accessible alternatives to gesture-only operations.
- A gesture MUST have a clear start condition, completion condition, cancellation behavior, and conflict-resolution rule.
- Touch cancellation, focus loss, application suspension, and system overlays MUST cancel or transfer active gestures safely.
- System gestures MUST NOT be the only way to reach emergency or other critical system functions.

Exact edges, thresholds, gesture sequences, and visual indicators remain OPEN and belong to Issue #56 and the UX prototype work.

### 8.3 Input reliability

The system MUST handle dropped, duplicated, delayed, or cancelled events without leaving a control permanently pressed, a gesture stuck, or a call action unintentionally triggered.

Input timestamps and synchronization SHOULD be preserved through the driver and compositor path as supported by the platform.

## 9. Physical controls

Physical controls provide direct interaction when the touchscreen is unavailable, when the display is off, or when touch-only interaction is inaccessible.

A dedicated power/lock control and independent volume controls are the leading product candidates. This is a recommendation for evaluation, not an accepted key count or placement.

The design MUST evaluate:

- A reliable non-touch method to wake or lock the device.
- A non-touch method to adjust audio volume.
- Reachability and accidental-press risk during one-handed use.
- Tactile identification and operation without looking at the screen.
- Debounce, key repeat, long-press behavior, and event timing.
- Behavior during suspend, reboot, recovery, calls, and a failed touch subsystem.
- Key placement relative to antenna, battery, display, enclosure seams, and internal board routing.

The exact controls, their number, geometry, placement, mappings, and long-press actions remain OPEN. Emergency-call or SOS behavior MUST be defined with the telephony, safety, and UX architecture; it MUST NOT be inferred from a generic key gesture.

Physical controls SHOULD be exposed as standard Linux input events. A private userspace hardware interface is acceptable only when the platform requires it and the reason and security model are documented.

## 10. Haptic feedback

Haptics provide tactile confirmation and alerts. They are an output capability and MUST be governed as a shared system resource.

- The kernel driver owns actuator-specific hardware control.
- A system-owned haptic policy component or service controls global availability, intensity limits, usage categories, and power constraints.
- Applications MAY request scoped feedback through an approved API or portal; they MUST NOT access actuator device nodes directly.
- System-critical feedback has a defined priority over ordinary app feedback.
- The user MUST be able to configure or disable non-essential haptics.
- Haptic patterns SHOULD be short, distinguishable, restrained, and consistent with the design system.
- Repeated or continuous vibration MUST have explicit justification and bounded duration.
- Haptic operation MUST respect silent/do-not-disturb policy where appropriate, accessibility settings, thermal constraints, and low-battery policy.
- Haptic feedback MUST NOT be the sole signal for a critical status or safety event.

The actuator class (for example ERM, LRA, or another technology), waveform capability, mounting, acoustic noise, and current profile remain OPEN. No actuator technology is selected by this specification.

## 11. Accessibility and interaction continuity

Display and input decisions MUST support the requirements in [11 — User Experience Architecture].

At minimum:

- Essential operations MUST have a non-gesture or assistive alternative.
- Text scaling, display contrast, and reduced-motion preferences MUST be respected by the shell.
- Touch targets MUST be evaluated at the real physical size and with representative users.
- System status MUST not be communicated through color alone.
- Physical controls and supported assistive input devices MUST be usable without relying on precise touchscreen gestures.
- Haptic feedback MUST complement, not replace, visual and auditory communication.
- Localization and RTL layout MUST NOT invalidate hit areas, control ordering, or touch coordinate transforms.
- Display rotation or scale changes MUST preserve focus and avoid redirecting an in-progress action to a different control.

## 12. Security and privacy

- Only trusted platform components and authorized drivers/services may control display modes, global brightness, raw input, or haptic hardware.
- Sandboxed applications MUST NOT open DRM, input, backlight, or haptic device nodes directly.
- The compositor MUST prevent one application from receiving another application's input stream or private surface content.
- The lock screen and trusted system surfaces MUST remain visually and operationally distinct from application content.
- Debugging and input injection facilities MUST be restricted to development or explicitly authorized test environments.
- Raw touch traces and input logs MUST NOT be retained in ordinary diagnostics unless explicitly enabled for a controlled test; captured traces may reveal sensitive behavior.
- Calibration, firmware, and display configuration changes MUST be authenticated and included in the platform's update and integrity model.

## 13. Power, thermal, and failure behavior

### 13.1 Power ownership

The Power Manager owns the state policy. The display driver, compositor, input driver, and haptic policy component implement it.

The implementation SHOULD be event-driven and MUST avoid polling when interrupt or state-notification mechanisms are available and reliable.

### 13.2 Wake behavior

Touch-as-wake is a capability to evaluate, not a hard dependency.

- If supported, touch wake SHOULD use an interrupt-driven low-power controller mode rather than continuous application-processor polling.
- The set of allowed wake sources MUST be explicitly documented.
- A wake event MUST be checked against the current lock, proximity, pocket, and system policy where those signals are available.
- The system MUST avoid repeated spurious wakeups caused by noise or controller faults.
- Physical wake controls MUST be evaluated independently from touch wake.

### 13.3 Thermal and energy policy

- Thermal policy MUST be able to reduce brightness, refresh rate, graphics workload, and non-essential haptic activity.
- Critical telephony, security, and recovery interactions MUST remain available subject to hardware and safety limits.
- A reduced-power mode MUST not leave the UI in an inconsistent state or lose an in-progress critical operation.
- Display and touch power MUST be measured separately where the hardware permits.
- The contribution of the display, touch scanning, graphics pipeline, and haptics MUST be included in the battery-life workload model.

### 13.4 Failure modes

| Failure | Required behavior |
|---|---|
| Touch controller unavailable | Report degraded input; preserve available physical controls and recovery path. |
| Touch controller reset | Reinitialize cleanly; cancel stale contacts and gestures. |
| Display link or panel failure | Report failure; retain independent services and provide a diagnosable recovery path where possible. |
| Compositor failure | Restart or recover the trusted shell without terminating unrelated system services. |
| Haptic actuator failure | Disable the failed output path and preserve visual/audio feedback. |
| Brightness control failure | Report requested versus actual state where available; avoid unsafe or permanently unusable output. |
| Suspend/resume mismatch | Reconcile panel, touch, and compositor state before accepting normal interaction. |

The platform MUST NOT assume that display failure implies compute, cellular, audio, or system-service failure.

## 14. Validation strategy

Validation must proceed in stages and must not confuse simulator behavior with hardware evidence.

### 14.1 Host-side and software validation

- Exercise shell layouts at multiple logical sizes, scale factors, orientations, and RTL/LTR directions.
- Test touch event sequences, cancellation, focus changes, multi-touch, and gesture conflict handling with synthetic input.
- Verify that ordinary applications cannot access raw input, DRM, backlight, or haptic devices.
- Measure compositor frame pacing, dropped frames, UI responsiveness, and idle rendering.
- Verify clean suspend/resume and service recovery paths using available test infrastructure.

### 14.2 Prototype hardware validation

- Measure optical quality and readability in representative environments.
- Measure display power at multiple brightness and refresh settings.
- Measure touch-to-photon latency, touch accuracy, edge behavior, and multi-touch tracking.
- Measure controller idle, active, and wake power.
- Test charging noise, thermal variation, screen protectors, moisture, and other supported conditions.
- Measure haptic current, perceived strength, acoustic noise, and energy cost.
- Test power-key and volume behavior during screen-off, suspend, active calls, boot, recovery, and failure conditions.
- Record driver maturity, firmware provenance, kernel support, and recovery/update path.

### 14.3 Release evidence

A requirement is not verified by implementation alone. Each hardware-dependent requirement MUST link to a test report, reproducible measurement, or documented analysis. Results from a simulator or development board MUST be labelled with the platform and limitations and MUST NOT be presented as production-hardware evidence.

## 15. Requirements

| ID | Requirement | Verification direction |
|---|---|---|
| HW-070 | Production visual output MUST use the maintained Linux DRM/KMS and Wayland presentation path, subject to target-platform validation. | Driver/compositor integration test |
| HW-071 | Panel, display link, power, reset, and control interfaces MUST be documented for each candidate module. | Datasheet and schematic review |
| HW-072 | Applications MUST NOT directly access DRM or panel-control device interfaces. | Sandbox and permission tests |
| HW-073 | Brightness MUST be independently controllable through an appropriate maintained kernel interface. | Brightness range and state test |
| HW-074 | Display states MUST support active, dimmed, off, and recovery behavior; doze remains optional. | Power-state transition test |
| HW-075 | Display candidates MUST be compared using optical, mechanical, driver, thermal, and measured power criteria. | Candidate evaluation report |
| HW-076 | UI layout MUST use device-independent geometry and platform-provided scale and safe-area information. | Multi-resolution and physical-size test |
| HW-077 | Touch input SHOULD use a maintained Linux input driver and standard userspace event path. | Driver and evdev integration test |
| HW-078 | Multi-touch drivers SHOULD implement Linux Type B reporting when multi-touch is supported. | Protocol conformance test |
| HW-079 | Touch coordinates, orientation, synchronization, cancellation, and recovery MUST be consistent across supported display states. | Input and suspend/resume test |
| HW-080 | Applications MUST NOT receive unrestricted raw input or global input streams. | Sandbox and compositor isolation test |
| HW-081 | System navigation MUST have deterministic priority and accessible alternatives to gesture-only actions. | Gesture conflict and accessibility test |
| HW-082 | Touch wake SHOULD be interrupt-driven where supported, and wake sources MUST be explicitly documented. | Wakeup and current measurement |
| HW-083 | The product SHOULD provide a reliable non-touch path for essential wake/lock and volume operations. | Physical-control usability test |
| HW-084 | Haptic requests MUST pass through system policy and MUST NOT expose raw actuator access to applications. | API, authorization, and duration-limit tests |
| HW-085 | Low-power and thermal policies MUST be able to reduce non-essential display, graphics, touch, and haptic energy use. | Energy and thermal tests |
| HW-086 | Display, touch, physical-control, and haptic failures MUST have defined degraded-mode behavior. | Fault-injection and recovery tests |

## 16. Open decisions

The following remain OPEN:

1. Display technology, size, aspect ratio, resolution, pixel density, refresh modes, brightness and optical targets.
2. Panel interface, bridge, controller, lane configuration, and driver support.
3. Touch technology, controller, bus, firmware, touch count, and supported environmental conditions.
4. Display cutouts, safe areas, orientation policy, and mechanical stack.
5. Brightness control details and whether ambient-light sensing is justified.
6. Physical key inventory, placement, dimensions, force, and action mapping.
7. Haptic actuator, mounting, waveform capability, and feedback vocabulary.
8. Hardware composition capabilities and actual DRM/KMS support on the selected SoC.
9. Touch wake capability, wake-source policy, and low-power controller mode.
10. Numeric targets for latency, optical performance, touch accuracy, power, and durability.

These decisions MUST be resolved through candidate comparison and prototypes, not by inheriting arbitrary values from another phone.

## 17. Exit criteria

This architecture is ready to enter component trade studies when:

- The intended display and input use cases have measurable evaluation criteria.
- Candidate display and touch interfaces can be compared against the Linux/Wayland software baseline.
- Physical-control and haptic use cases are sufficiently defined to evaluate their value and cost.
- Preliminary display and input power measurements or defensible estimates exist.
- Mechanical, optical, electrical, thermal, and driver dependencies are documented.
- A repeatable prototype validation plan exists.
- No panel, controller, actuator, or connector is treated as selected without an explicit decision and supporting evidence.

## 18. References

- Linux kernel DRM/KMS documentation: https://docs.kernel.org/gpu/drm-kms.html
- Linux kernel input subsystem documentation: https://docs.kernel.org/input/input.html
- Linux kernel multi-touch protocol: https://docs.kernel.org/input/multi-touch-protocol.html
- Linux kernel backlight framework: https://docs.kernel.org/gpu/backlight.html
- Qt 6 high-DPI support: https://doc.qt.io/qt-6/highdpi.html
- Qt 6 touch events: https://doc.qt.io/qt-6/qtouchevent.html
- Qt Quick multi-point touch area: https://doc.qt.io/qt-6/qml-qtquick-multipointtoucharea.html
- libinput device support: https://wayland.freedesktop.org/libinput/doc/latest/what-is-libinput.html

External references explain upstream interfaces; they do not prove that a future TALKEN hardware platform has complete drivers or suitable performance.


## 18. Accessibility and alternative input integration (Stage 22)

The input architecture MUST support semantic alternatives to precision touch and complex gestures. Essential navigation and confirmation actions SHOULD be reachable through keyboard and switch-style navigation where supported. Focus state MUST remain visible and logically ordered. Text scaling and reduced-motion behavior must not make controls unreachable.

Haptic feedback is optional, configurable and never the sole carrier of critical information. External switches, keyboards, pointing devices and Braille peripherals remain subject to driver, transport and target-platform validation; this document does not select a device or physical control layout.

See [22 — Accessibility, Assistive Technology and Inclusive Interaction](22-accessibility-assistive-technology-and-inclusive-interaction.md) for normative accessibility requirements and workflow validation.


## Internationalized input and text direction (Stage 23)

Input-method selection MUST be independent of UI language and locale. IME composition, candidate selection, commit/cancel and focus restoration must be handled through documented toolkit interfaces. RTL layout must not invalidate hit targets, navigation order or touch coordinate transforms; text direction is distinct from overall layout direction. Secure authentication fields must use trusted input paths and protect composition data.

See [23 — Internationalization, Localization and Regional Adaptation](23-internationalization-localization-and-regional-adaptation.md).
