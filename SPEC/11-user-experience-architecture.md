# 11 — User Experience Architecture

> **Status:** Draft  
> **Architecture maturity:** Core UX principles and logical surfaces proposed; visual design, physical interaction mapping, and hardware envelope remain OPEN  
> **Related decision:** [ADR-0008 — Mobile Shell and Interaction Model](decisions/ADR-0008-mobile-shell-interaction-model.md)

## 1. Purpose

This document defines the user-experience architecture of TALKEN: the system-owned user interface, navigation model, major interaction surfaces, application presentation, notification and call behavior, accessibility, localization, and UX behavior under power, thermal, and failure constraints.

It defines logical responsibilities and requirements, not a finished visual design. Screen dimensions, aspect ratio, display technology, physical controls, gesture geometry, typography scale, colors, and detailed layouts remain open until supported by product research and hardware prototypes.

The physical display, touch, key, and haptic contracts that support this UX are defined in [12 — Display and Input Architecture](12-display-and-input-architecture.md). That document does not select a physical panel or input component.

## 2. UX goals

The TALKEN experience MUST support:

1. A coherent, dependable smart-phone experience rather than a desktop interface compressed onto a phone.
2. Simple and predictable navigation with low interaction overhead.
3. Clear distinction between system-owned UI and application-owned content.
4. Safe access to telephony, owner data, permissions, and other sensitive operations.
5. Useful operation with one focused foreground application while allowing policy-controlled background work.
6. Accessibility across visual, motor, auditory, and cognitive needs.
7. Localization across languages, scripts, and writing directions, including mixed-direction content.
8. Responsive behavior across screen, input, power, and thermal states.
9. Recovery from UI or application failure without unnecessarily interrupting unrelated platform services.
10. A design system that can evolve without changing system-service contracts.

## 3. Architectural constraints inherited from other specifications

This document MUST be read together with:

- [03 — System Architecture](03-system-architecture.md)
- [05 — Software Architecture](05-software-architecture.md)
- [06 — Power Architecture](06-power-architecture.md)
- [07 — Security Architecture](07-security-architecture.md)
- [08 — Data and Identity Architecture](08-data-and-identity-architecture.md)
- [09 — Application Architecture](09-application-architecture.md)
- [10 — System Services Architecture](10-system-services-architecture.md)

The following are existing architecture constraints, not new decisions made by this document:

- Linux, Wayland, Qt 6 / Qt Quick, and systemd form the selected software baseline; final hardware integration remains subject to validation.
- The TALKEN shell and other privileged core components are part of the signed platform image, not ordinary installable applications.
- Installable applications run under the application sandbox baseline and must use portals or narrow TALKEN brokers for protected capabilities.
- System services remain authoritative for permissions, identity, telephony state, power policy, and sensitive datasets. A UI component is not an authority merely because it displays a control.
- The system bus is an internal service control plane. Applications MUST NOT receive unrestricted access to privileged system-bus APIs.
- The owner profile, BFU/AFU data availability, and lock-screen privacy rules are defined by ADR-0005 and the identity architecture.
- Application background execution is governed by the App Lifecycle Service and Power Manager, not by whether an application is visible in the task switcher.

## 4. UX trust and responsibility boundaries

### 4.1 System-owned interface

The platform image MUST own the components responsible for:

- Boot, first-run setup, lock and authentication surfaces.
- Home and the application launcher.
- Global navigation and task switching.
- Notification presentation and system-level quick controls.
- Permission and privileged-operation prompts.
- Incoming-call and active-call system surfaces.
- Critical power, thermal, update, recovery, and security messages.
- Device settings that change platform-wide behavior.
- Accessibility integration and global input policy.

The implementation MAY combine several logical components into a smaller number of processes. Process boundaries are governed by the service, security, lifecycle, and failure architecture, not by the visual component list.

### 4.2 Application-owned interface

Applications own their task-specific content and ordinary application workflows.

Applications MUST NOT be able to:

- Draw trusted system UI or forge system-owned permission, authentication, call, or security prompts.
- Bypass the permission broker by presenting their own UI as if a permission had been granted.
- Read another application's private surface or data through shell APIs.
- Change global navigation, lock-screen policy, notification privacy, or power policy.
- Keep the display awake or execute unrestricted background work merely by remaining installed or recently used.

System UI MUST make its trusted origin distinguishable from application content. Exact visual treatment is a design-system concern and remains open.

### 4.3 UI is a client, not the policy authority

The UI requests actions through the relevant system service. The owning service MUST re-check authorization and current system state when executing the operation. Hiding or disabling a button is not a security control.

Examples:

- Permission UI communicates with the Permission / Portal Broker.
- Call UI communicates with the Telephony Service.
- Notification presentation uses the Notification Service.
- Power controls request policy changes from the Power Manager.
- Owner-data views use the relevant data-owning service through approved APIs.

## 5. Conceptual screen and surface model

TALKEN uses a small set of recognizable system surfaces. The list describes logical roles; it does not prescribe a particular screen layout or separate executable for each surface.

### 5.1 Boot, setup, and recovery

The user MUST be able to distinguish normal startup, first-run setup, an update/recovery state, and an unrecoverable fault.

- First-run setup MUST support the minimum steps required to establish local device ownership and essential connectivity without making a cloud account mandatory.
- Setup MUST NOT expose owner-protected data before successful owner authentication.
- Recovery and update surfaces MUST clearly identify destructive operations and their consequences.
- Recovery functionality MUST remain usable when the ordinary shell or an installable application fails.

The exact setup sequence and recovery UI are OPEN.

### 5.2 Lock Screen

The Lock Screen is a system-owned authentication boundary and a privacy-sensitive presentation surface.

It MUST:

- Clearly show that the device is locked.
- Provide the configured owner-authentication entry point.
- Apply BFU/AFU data-availability rules from the identity architecture.
- Redact notification content by default when the applicable privacy policy requires it.
- Avoid exposing private content from CE storage while the device is BFU.
- Expose only explicitly permitted lock-screen actions.
- Avoid presenting application-controlled content as trusted system controls.

Locking the screen MUST NOT, by itself, imply termination of background services or eviction of all CE keys. Background behavior and key lifecycle remain governed by the identity, application-lifecycle, and power specifications.

Caller identity, notification previews, camera shortcuts, and other lock-screen affordances require explicit privacy and policy decisions. Their exact defaults remain OPEN.

### 5.3 Home and Launcher

Home is the stable landing surface after unlock and the primary entry point to installed applications and system navigation.

The v1 experience SHOULD use one coherent Home/Launcher model rather than separate, competing home and application-drawer paradigms.

It MUST support:

- Launching installed applications.
- Discovering installed applications without relying only on memorized gestures.
- Returning to a predictable starting point.
- Access to essential system settings and system-level surfaces.
- Clear indication of application launch failure or unavailability.

Pinned items, search, folders, widgets, multiple home pages, and visual organization are OPEN design choices. Arbitrary third-party widgets MUST NOT receive privileged system status or unrestricted background execution by virtue of being displayed on Home.

### 5.4 Application Surface

An application surface presents one foreground task at a time.

- The shell MUST provide a consistent system frame and input/navigation contract around application content.
- Applications MUST be able to adapt to available safe areas, input methods, font scaling, and layout direction.
- Application content MUST remain isolated according to the application and security architectures.
- System-owned overlays MUST be presented independently of app content.
- An app crash MUST NOT make the system navigation, lock screen, call handling, or recovery path unavailable.

Windowing and orientation details remain OPEN. The v1 UX is not based on a desktop-style collection of freely overlapping application windows.

### 5.5 App Switcher and task return

The App Switcher exposes recently used or resumable tasks and gives the user a predictable way to return to them.

The interface MUST distinguish task visibility from process or background-execution guarantees. A task shown in the switcher may have been suspended, recreated, or terminated according to the application lifecycle policy.

The exact task-retention limit, preview privacy, task dismissal semantics, and restore guarantees are OPEN. Removing a task from the switcher MUST NOT silently be treated as a security permission revocation or a guaranteed data deletion operation.

### 5.6 Notification Center and System Panel

Notifications and quick controls are related but distinct responsibilities.

- The Notification Center presents a coherent, user-controllable history of notifications.
- The System Panel exposes a small set of system-level status and quick controls.
- Both are system-owned surfaces, even if they share an entry point or visual container.
- Notification actions MUST be routed to the originating application or owning service through validated, scoped actions.
- Notification channels/categories, quiet behavior, grouping, and per-application controls MUST be manageable by the owner.
- Lock-screen content follows the lock-screen privacy policy.
- A low-priority notification MUST NOT automatically require a full display wake or an audible alert.
- Apps MUST NOT be able to impersonate privileged system alerts.

Whether these surfaces use one combined panel or two connected panels is OPEN.

### 5.7 Settings

Settings is the discoverable owner-facing control surface for device configuration, application management, privacy, security, accessibility, power, connectivity, and system maintenance.

- Settings MUST call the authoritative system service for each managed domain.
- Settings MUST clearly distinguish a requested change from a change that has actually taken effect.
- Settings MUST explain unavailable options when required hardware or software support is absent.
- Destructive, security-sensitive, or connectivity-disrupting operations MUST communicate their impact before confirmation.
- The UI MUST NOT store a second, conflicting source of truth for service-owned configuration.

The exact grouping, navigation hierarchy, and visual organization remain OPEN.

### 5.8 Telephony and critical system surfaces

Incoming-call and active-call experiences are system-owned because they depend on privileged telephony state and must remain available independently of ordinary application UI.

- An incoming call MUST be presented through a trusted system surface, including when another application is in the foreground or the device is locked, subject to modem and network state.
- Answer, decline, and other call controls MUST issue authorized requests to the Telephony Service and reflect its confirmed state.
- Call audio routing and notification interruption follow the Audio Policy Service.
- Call UI MUST NOT assume that caller identity is available while BFU or when privacy settings prohibit disclosure.
- Emergency-call access MUST NOT depend on installing or launching a third-party application. Its availability and exact flow are subject to applicable network, modem, jurisdictional, and hardware constraints.
- Alarms, emergency states, and critical thermal/power conditions require explicit system-level presentation and priority policy.

The exact priority ordering between incoming calls, alarms, authentication prompts, emergency interfaces, and other critical overlays is OPEN and must be specified before integration testing.

## 6. Navigation and interaction model

### 6.1 Semantic navigation actions

The shell MUST define stable semantic actions independent of a particular gesture or physical control:

| Action | Meaning |
|---|---|
| Home | Return to the Home surface without implying that the current task has been terminated. |
| Back | Move to the previous logical UI level or dismiss the current transient surface according to a documented precedence rule. |
| App Switcher | Open task selection and allow return to another available task. |
| System Panel | Open system status, notifications, and/or quick controls. |
| Confirm / Activate | Activate the focused control or selected action. |
| Cancel / Dismiss | Cancel the current operation or dismiss a dismissible surface without silently committing it. |

The semantic actions MUST have consistent behavior across system UI and applications. An application MUST NOT redefine global system navigation.

### 6.2 Input mapping

The mapping from semantic actions to touch gestures, physical controls, keyboard input, or assistive technology is OPEN.

The eventual mapping MUST:

- Be discoverable and consistent.
- Avoid accidental invocation during ordinary app interactions.
- Provide an accessible alternative to gesture-only operations.
- Respect right-to-left layout without incorrectly mirroring physical or semantic actions.
- Avoid requiring simultaneous multi-finger gestures for essential operations.
- Support one-handed operation where practical, subject to display and enclosure validation.

The system MUST NOT require a specific physical button layout until the industrial and hardware architecture defines one.

### 6.3 Focus, activation, and destructive actions

The UI MUST provide a visible and programmatically exposed focus/selection state where the input method requires it.

Destructive or security-sensitive actions MUST NOT depend on an ambiguous gesture alone. Confirmation surfaces MUST describe the actual consequence, and cancellation MUST leave the protected operation uncommitted.

Dragging MUST have an alternative interaction where practical. Essential actions MUST remain available through supported accessibility input methods.

## 7. Notification and interruption policy

Notification delivery, storage, and ownership remain with the Notification Service. This document governs presentation behavior.

- The owner MUST be able to control application notification access and presentation.
- Notifications MUST identify their source and distinguish ordinary app content from system-critical messages.
- Sensitive notification content MUST follow BFU/AFU and lock-screen privacy policy.
- Notification actions MUST be scoped and validated; stale or revoked actions MUST fail safely.
- Duplicate or repeated events SHOULD be grouped where that improves comprehension.
- Low-priority notifications SHOULD be batched or presented without waking the display when policy and user settings permit.
- Calls, alarms, safety, and security events require separately defined interruption classes.
- Notification history retention and deletion semantics MUST be defined by the Notification Service and data lifecycle policies.

Exact interruption levels, per-channel defaults, and alert sounds/haptics are OPEN.

## 8. Accessibility architecture

Accessibility is a platform requirement, not a later visual polish phase.

### 8.1 Required capabilities

The system shell and first-party applications MUST be designed for:

- Screen-reader operation and meaningful spoken announcements.
- Accessible names, roles, descriptions, states, and actions for interactive and informative controls.
- Predictable focus order and logical navigation.
- Text scaling without clipped or inaccessible controls.
- High-contrast presentation and meaning that is not conveyed by color alone.
- Reduced-motion behavior and alternatives to animation-dependent cues.
- Captions or text alternatives for relevant audio/visual information.
- Haptic, visual, or audible feedback alternatives where a single feedback channel would exclude users.
- Switch, keyboard, and other supported alternative-input operation.
- Accessible authentication, permission, call, setup, and recovery flows.

The exact accessibility service implementation and supported assistive input devices require platform prototyping.

### 8.2 Qt Quick accessibility contract

Qt Quick components MUST expose correct accessibility metadata and actions through Qt's accessibility framework. At minimum, custom interactive elements MUST provide appropriate accessible name, role, state, and action behavior. The accessibility action MUST produce the same result as the equivalent ordinary activation.

Using a built-in QML control is not proof that the containing screen is accessible. Custom controls, overlays, focus movement, dynamic announcements, and service-driven state changes require explicit testing with actual assistive technology.

### 8.3 Touch target guidance

TALKEN SHOULD use WCAG 2.2's 24 × 24 CSS-pixel minimum target-size criterion as a reference floor for interactive targets, including its spacing and exception logic. This is a design reference, not a claim that native Qt UI automatically conforms to WCAG or that CSS pixels equal Qt logical pixels or physical display pixels.

The implementation MUST translate target-size guidance into the selected platform's logical coordinate system using display scale information, then validate real-world touch accuracy and spacing on physical hardware. Larger targets may be necessary for primary or frequent actions.

## 9. Localization and writing systems

Localization MUST be supported by architecture from the beginning.

- User-visible strings MUST be translatable and MUST NOT be embedded as unstructured literals throughout UI logic.
- Layouts MUST support both left-to-right and right-to-left direction.
- Mixed-direction text, phone numbers, identifiers, dates, and embedded Latin text MUST remain legible and correctly ordered.
- Text expansion, plural forms, locale-specific number/date formatting, and script coverage MUST be tested.
- Directional icons MAY be mirrored when their meaning is directional; photographs, maps, logos, and other non-directional content MUST NOT be mirrored automatically.
- Font fallback and shaping for supported scripts MUST be validated on the target image.
- Input methods MUST support the selected language and script set.

The initial supported language list, default locale, calendar preferences, and font family are OPEN.

## 10. Design system and visual consistency

A TALKEN Design System SHOULD provide shared foundations for:

- Typography and type scale.
- Color roles, contrast, and semantic status.
- Spacing, sizing, and layout primitives.
- Shapes, surfaces, icons, and elevation.
- Motion and transition patterns.
- Focus, selection, pressed, disabled, and loading states.
- System message, permission, and confirmation patterns.
- Accessibility metadata and interaction behavior.

The design system MUST distinguish semantic tokens from their current visual values so that visual evolution does not require changes to system-service contracts.

A beautiful, coherent visual identity is a product goal, but this document does not select a color palette, typography, icon style, corner radius, animation language, or final component geometry.

## 11. Power, thermal, and display-state behavior

The UI MUST cooperate with the Power Manager and hardware/kernel power policy.

- Screen-off and suspend MUST NOT be treated as ordinary UI animation states.
- The shell MUST stop unnecessary animation, rendering, timers, and polling when surfaces are not visible.
- Background notification receipt MUST NOT imply display wake by default.
- Reduced motion and power-saving modes MUST reduce optional visual effects without hiding essential information.
- Thermal policy MUST be able to constrain animation, rendering, and nonessential visual work.
- The UI MUST preserve essential telephony, emergency, alarm, authentication, and shutdown/recovery flows under constrained conditions.
- The UI MUST respond to display availability, brightness policy, and refresh capabilities through platform abstractions instead of hard-coding panel assumptions.
- An always-on display is not selected by this architecture. Its existence, content, refresh mode, and power cost remain OPEN and hardware-dependent.

The shell SHOULD be event-driven and MUST avoid high-frequency polling merely to refresh UI state.

## 12. Failure handling and observability

The UX architecture MUST handle partial failure explicitly.

- A crash or restart of the shell MUST NOT be treated as a crash of telephony, networking, data-owning services, or the kernel.
- The system MUST have a defined way to restore a usable system surface after shell failure.
- If a service is unavailable, the UI MUST show an accurate unavailable/degraded state instead of presenting stale success.
- A failed operation MUST preserve enough context for the user to retry or safely cancel where possible.
- Critical operations MUST expose service-confirmed completion rather than optimistic UI-only completion.
- Diagnostics MUST avoid recording private screen content, message content, credentials, or other sensitive owner data by default.

Shell restart policy, watchdog ownership, and recovery presentation details remain OPEN.

## 13. UX requirements

| ID | Requirement |
|---|---|
| UX-001 | The system MUST provide a coherent, system-owned mobile shell and MUST NOT require a desktop-window paradigm for ordinary v1 use. |
| UX-002 | Core system UI MUST be shipped and updated as part of the trusted platform image. |
| UX-003 | The UI MUST treat system services as authoritative for privileged operations and service-owned data. |
| UX-004 | Applications MUST NOT forge or replace trusted system authentication, permission, call, or security surfaces. |
| UX-005 | The shell MUST define stable Home, Back, App Switcher, System Panel, Confirm, and Cancel semantic actions. |
| UX-006 | Global navigation semantics MUST remain consistent across system UI and applications. |
| UX-007 | The v1 UX MUST present one focused foreground application surface at a time; background execution remains policy-controlled. |
| UX-008 | The Home/Launcher MUST provide a predictable starting point and a discoverable way to launch installed applications. |
| UX-009 | The App Switcher MUST distinguish task visibility from process liveness and background-execution guarantees. |
| UX-010 | The Lock Screen MUST enforce authentication and BFU/AFU privacy rules from the identity architecture. |
| UX-011 | Notification previews MUST obey lock-screen privacy policy and MUST NOT expose CE-only data while BFU. |
| UX-012 | Notification actions MUST be scoped, validated, and routed through approved application/service interfaces. |
| UX-013 | The System Panel MUST expose system-owned status and quick controls without giving applications privileged UI authority. |
| UX-014 | Settings MUST delegate configuration to the authoritative service and show confirmed operation state. |
| UX-015 | Incoming and active call surfaces MUST be system-owned and MUST reflect Telephony Service state. |
| UX-016 | Emergency-call access MUST NOT depend on a third-party application being installed. |
| UX-017 | Essential interactions MUST have an accessible alternative to gesture-only operation. |
| UX-018 | Interactive controls MUST expose meaningful accessibility metadata, state, and actions. |
| UX-019 | First-party system UI MUST be testable with screen readers and supported alternative input methods. |
| UX-020 | Text scaling, contrast, reduced motion, and non-color status cues MUST be supported by the design system. |
| UX-021 | Layouts MUST support localization, bidirectional text, and right-to-left layout. |
| UX-022 | UI interaction targets SHOULD follow WCAG 2.2 target-size guidance and MUST be validated on physical hardware. |
| UX-023 | Core UI MUST adapt to power-saving and thermal constraints without suppressing essential operations. |
| UX-024 | Non-visible UI MUST NOT perform unnecessary rendering, animation, polling, or wakeups. |
| UX-025 | Shell failure MUST NOT unnecessarily terminate unrelated system services or make recovery impossible. |
| UX-026 | UI MUST distinguish requested, pending, successful, failed, and unavailable operation states where applicable. |
| UX-027 | Destructive and security-sensitive actions MUST communicate their consequences and provide a safe cancellation path. |
| UX-028 | System UI MUST distinguish its trusted origin from application-owned content. |
| UX-029 | The system MUST avoid exposing private screen content or credentials in ordinary diagnostics. |
| UX-030 | UX behavior and accessibility MUST be validated with representative users, assistive technology, and real hardware before release. |

## 14. Validation strategy

The following evidence is required before the relevant UX requirements can be marked VERIFIED:

1. **Interaction prototype:** Home, app launch, Back, App Switcher, System Panel, notification handling, and Settings are exercised using the semantic action model.
2. **Lock and privacy tests:** BFU, AFU, screen lock, notification redaction, app-switching, and protected data access are tested.
3. **Telephony tests:** incoming calls, active calls, call interruptions, lock-screen behavior, audio-route changes, and emergency-call flows are exercised with supported modem/network configurations.
4. **Accessibility tests:** screen reader, focus order, semantic labels/actions, text scaling, high contrast, reduced motion, and alternative input are tested on actual Qt Quick surfaces.
5. **Localization tests:** LTR, RTL, mixed-direction strings, long translations, date/number formats, and font shaping are tested.
6. **Power tests:** screen-off, suspend/resume, low-power mode, thermal constraints, and notification behavior are measured for unnecessary wakeups and rendering.
7. **Failure tests:** shell crash/restart, unavailable system services, stale actions, and degraded-mode recovery are exercised.
8. **Usability tests:** representative users attempt core tasks without prior instruction; findings are recorded and linked to requirements.

A prototype or emulator can validate interaction logic, but cannot establish final touch accuracy, display readability, thermal behavior, or physical accessibility.

## 15. Open decisions

The following MUST remain OPEN until supported by research, prototypes, or hardware evidence:

- Exact Home layout, app organization, pinned items, search, folders, widgets, and number of Home pages.
- Visual identity: palette, typeface, icons, shapes, density, and animation language.
- Gesture geometry and mapping of semantic navigation actions to gestures.
- Physical buttons and their UX mapping.
- Display dimensions, aspect ratio, resolution, pixel density, orientation policy, safe areas, and refresh behavior.
- Notification channels, interruption classes, quiet periods, grouping, and default alert behavior.
- Lock-screen previews and allowed quick actions for BFU/AFU.
- Exact priority ordering for calls, alarms, emergency UI, authentication, and other overlays.
- Emergency-call availability and behavior under supported modem/network and jurisdictional constraints.
- Screen-reader implementation, supported alternative input devices, and initial accessibility test matrix.
- Initial languages/locales, default locale, calendars, fonts, and input methods.
- Whether an always-on display is included in the product and, if so, its power and privacy policy.
- App task retention, preview privacy, and task dismissal semantics.
- Shell process layout, restart supervision, and watchdog/recovery ownership.

## 16. References

- [Qt — Accessibility for Qt Quick Applications](https://doc.qt.io/qt-6/accessible-qtquick.html)
- [Qt — Accessible QML Type](https://doc.qt.io/qt-6/qml-qtquick-accessible.html)
- [Qt — Right-to-left User Interfaces](https://doc.qt.io/qt-6/qtquick-positioning-righttoleft.html)
- [Qt — Internationalization with Qt](https://doc.qt.io/qt-6/internationalization.html)
- [W3C — Web Content Accessibility Guidelines (WCAG) 2.2](https://www.w3.org/TR/WCAG22/)
- [W3C — Understanding Target Size (Minimum)](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum)

The cited accessibility and localization documents inform implementation guidance. They do not prove that TALKEN or its native UI conforms to any accessibility standard; that requires product-specific implementation and testing.


## 17. Privacy Dashboard and system-owned indicators

The shell SHOULD expose a coherent Privacy Dashboard with current active use, recent sensitive access, app/service attribution and direct permission review/revocation. It MUST distinguish an authorization grant from an active resource session. Camera and microphone indicators MUST be driven by authoritative service state and MUST remain system-owned above application surfaces. Location indicators SHOULD represent actual active provider/subscription state rather than a standing permission.

The UI must represent unavailable or uncertain source state honestly; it must not silently clear an indicator when its authoritative source disappears. Prompts and indicators must be accessible, localizable and understandable without relying on color alone. BFU surfaces remain redacted under the data/identity policy.

The detailed behavior and requirements are defined in [21 — Privacy Controls, Permissions and Security Transparency](21-privacy-controls-permissions-and-security-transparency.md). Dashboard visual design, navigation and exact interaction details remain OPEN.


## 17. Privacy Dashboard and system-owned indicators

The shell SHOULD expose a coherent Privacy Dashboard with current active use, recent sensitive access, app/service attribution and direct permission review/revocation. It MUST distinguish an authorization grant from an active resource session. Camera and microphone indicators MUST be driven by authoritative service state and MUST remain system-owned above application surfaces. Location indicators SHOULD represent actual active provider/subscription state rather than a standing permission.

The UI must represent unavailable or uncertain source state honestly; it must not silently clear an indicator when its authoritative source disappears. Prompts and indicators must be accessible, localizable and understandable without relying on color alone. BFU surfaces remain redacted under the data/identity policy.

The detailed behavior and requirements are defined in [21 — Privacy Controls, Permissions and Security Transparency](21-privacy-controls-permissions-and-security-transparency.md). Dashboard visual design, navigation and exact interaction details remain OPEN.


## 18. Accessibility architecture integration (Stage 22)

Accessibility is a cross-platform requirement, not a visual preference layer. The system shell owns global presentation and settings; system services retain their domain authority; toolkits and applications expose semantic controls through supported Linux accessibility interfaces.

The platform MUST support meaningful accessible names, roles, values, states, focus order and actions. Custom Qt Quick controls MUST expose equivalent semantics. Screen reading, speech output, visual adaptation, alternative input and multimodal feedback are specified in [22 — Accessibility, Assistive Technology and Inclusive Interaction](22-accessibility-assistive-technology-and-inclusive-interaction.md).

Core workflows requiring accessibility coverage include first-run setup, authentication, lock screen, incoming/active/emergency calls, messaging, notifications, permission prompts, privacy dashboard, power warnings and recovery. Spoken content MUST preserve BFU/AFU and lock-screen redaction. Accessibility behavior is not considered verified until tested with representative assistive technology and users.


## 19. Internationalization and regional adaptation (Stage 23)

TALKEN MUST keep UI language, content-language preferences, locale, script/direction, region, time zone, calendar, numbering system, measurement system and input method as distinct concepts. Global preferences are owner-controlled; applications MUST NOT silently mutate them. RTL layout and mixed-direction text must preserve logical content order and trusted UI boundaries.

The shell owns global presentation preferences; applications use documented toolkit/platform APIs; domain services preserve canonical typed values rather than localized display strings. Locale selection MUST NOT determine radio configuration, emergency policy or legal market state. See [23 — Internationalization, Localization and Regional Adaptation](23-internationalization-localization-and-regional-adaptation.md) for normative requirements and validation.
