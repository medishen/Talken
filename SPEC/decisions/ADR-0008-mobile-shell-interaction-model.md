# ADR-0008 — Mobile Shell and Interaction Model

- Status: PROPOSED
- Date: 2026-12-30
- Decision owners: TALKEN maintainers

## Context

TALKEN is a smart phone, not a desktop environment reduced to a small display. Its UX must remain simple and coherent while protecting system-owned operations, preserving the existing application sandbox and service boundaries, and supporting accessibility, localization, and constrained power states.

The platform has selected Linux, Wayland, Qt 6 / Qt Quick, a brokered system-service architecture, a Flatpak-based application model, and a single local owner profile. The UX architecture must turn those choices into an understandable system interface without prematurely choosing hardware dimensions, physical buttons, display technology, or a finished visual identity.

## Constraints

- Privileged system UI belongs to the trusted platform image.
- Applications are sandboxed and use portals or approved brokers for protected operations.
- System services, not UI components, remain authoritative for permissions, telephony, owner data, and power policy.
- BFU/AFU and lock-screen privacy constraints from ADR-0005 apply.
- Background execution is governed by application lifecycle and power policy.
- The final display and physical input envelope remain OPEN.
- Accessibility and RTL/localization must be supported by architecture, not retrofitted after visual design.

## Options considered

### Option A — Desktop-style window manager model

Expose multiple overlapping, freely managed app windows and desktop-like task controls.

**Advantages**
- Familiar to desktop Linux developers.
- Flexible for external display or pointer-oriented use.

**Disadvantages**
- Adds interaction and state complexity to ordinary phone use.
- Does not naturally express a focused, touch-first mobile experience.
- Risks leaking desktop assumptions into the core product.

### Option B — Single-focus mobile shell with semantic system navigation

Present one focused foreground application surface, with a system-owned Home/Launcher, task switcher, notification/system panel, lock screen, and trusted call/critical surfaces. Keep navigation actions independent from their eventual physical or gesture mappings.

**Advantages**
- Clear system/application boundary.
- Predictable navigation and a small core interaction model.
- Allows the physical input mapping and visual design to evolve independently.
- Aligns with the existing application lifecycle and brokered service architecture.

**Disadvantages**
- Requires well-defined task restoration and background policies.
- Multi-window workflows are not part of the initial UX baseline.
- Gesture and physical control mappings still require research and validation.

### Option C — Application-specific navigation with minimal system shell

Allow each application to define most navigation and global status behavior.

**Advantages**
- Less central shell behavior to implement initially.
- Applications can optimize their own workflows.

**Disadvantages**
- Inconsistent navigation and status presentation.
- Weaker system/application trust distinction.
- Harder to guarantee coherent accessibility, notifications, calls, and privacy behavior.

## Proposed decision

Adopt **Option B** as the proposed v1 UX architecture:

1. Build a system-owned mobile shell around one focused foreground application surface.
2. Provide stable semantic actions for Home, Back, App Switcher, System Panel, Confirm, and Cancel.
3. Keep gesture geometry, physical-button mapping, final visual design, and hardware dimensions OPEN.
4. Keep lock/authentication, notifications, permissions, calls, and critical system prompts under trusted system UI.
5. Keep system services authoritative; UI components request actions but do not grant themselves policy authority.
6. Treat accessibility, localization, RTL, reduced motion, and power-aware rendering as baseline requirements.
7. Do not select an always-on display or desktop-style windowing for v1 through this ADR.

This ADR is PROPOSED and requires explicit maintainer approval before it is treated as an accepted project decision.

## Consequences

### Positive

- A small and consistent navigation vocabulary can be validated before choosing gestures or physical controls.
- Trusted system surfaces remain distinguishable from ordinary application content.
- UX implementation can progress through simulation and prototypes without falsely resolving hardware-specific decisions.
- Accessibility and localization are included in system architecture and validation.

### Negative / trade-offs

- The shell must implement task switching and recovery behavior.
- Applications must follow a shared navigation contract.
- External-display, multi-window, and advanced multitasking experiences are not defined by the v1 baseline.

## Validation

- Prototype the semantic navigation actions across system and app surfaces.
- Verify that shell failure does not terminate telephony or other unrelated services.
- Test notification, lock-screen, BFU/AFU, and call interaction flows.
- Exercise the Qt Quick accessibility tree with assistive technology.
- Validate RTL, text scaling, touch targets, and reduced-motion behavior.
- Measure rendering, wakeups, and animation costs on target hardware.
- Conduct usability tests before promoting this ADR to ACCEPTED.

## References

- [11 — User Experience Architecture](../11-user-experience-architecture.md)
- [ADR-0005 — Local-First Single-Owner Identity and Data Model](ADR-0005-data-identity.md)
- [ADR-0006 — Flatpak Application Deployment and Sandbox Baseline](ADR-0006-flatpak-app-model.md)
- [ADR-0007 — Domain-Oriented, Brokered System Services](ADR-0007-system-services.md)
