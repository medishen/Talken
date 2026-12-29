# ADR-0009 — Compositor-Centered Display and Input Pipeline

- Status: PROPOSED
- Date: 2026-12-30
- Decision owners: TALKEN maintainers

## Context

TALKEN has selected Linux, Wayland, and Qt 6 / Qt Quick as its software baseline. The display panel, display interface, touch controller, physical controls, and haptic actuator have not been selected.

The project needs a durable boundary between hardware-specific drivers, system-wide presentation and input policy, and ordinary applications. Without this boundary, applications or UI components could become dependent on individual display controllers, touch firmware, or private device interfaces. That would increase integration cost, weaken sandboxing, and make hardware replacement harder.

## Constraints

- Linux is the accepted kernel baseline.
- Wayland and Qt 6 / Qt Quick are the accepted graphical software baseline.
- The TALKEN shell is trusted platform software.
- Installable applications are sandboxed and use portals or narrow TALKEN APIs for protected capabilities.
- Power Manager owns product-level display and wake policy.
- Display, touch, physical input, and haptic components must have documented low-power and failure behavior.
- No display technology, panel interface, SoC, touch controller, physical-key layout, or haptic actuator is selected.

## Options considered

### Option A — DRM/KMS, Wayland compositor, and Linux input/evdev (recommended)

Use the maintained Linux DRM/KMS display model with a Wayland compositor as the presentation and input-routing authority. Use the Linux input subsystem and evdev for touch and physical controls. Applications receive normal Wayland and Qt events rather than direct hardware access. Haptic output is exposed through a policy-controlled system interface.

Advantages:
- Aligns with the already selected Linux/Wayland/Qt software baseline.
- Preserves separation between drivers, system policy, compositor, and applications.
- Provides standard kernel interfaces and established tooling.
- Supports multiple replaceable hardware implementations without changing app-facing contracts.
- Fits the existing application sandbox and broker architecture.

Disadvantages and risks:
- A target SoC may have incomplete, unmaintained, or inefficient DRM/KMS support.
- Touch, panel, backlight, and haptic drivers still require hardware-specific validation.
- Compositor integration and gesture arbitration require product-specific work.
- Standard interfaces do not guarantee low power, acceptable latency, or full feature support.

### Option B — Direct framebuffer and application-owned hardware access

Allow the shell or applications to program the framebuffer, display controller, or input devices directly.

Advantages:
- May appear simpler during a narrow bring-up experiment.
- Can expose hardware-specific capabilities quickly.

Disadvantages:
- Creates competing display and input authorities.
- Conflicts with the selected Wayland architecture.
- Weakens application isolation and trusted system UI boundaries.
- Increases coupling to specific hardware and makes recovery and concurrent services harder.
- Does not provide a suitable production architecture for TALKEN.

### Option C — A custom display and input stack

Create TALKEN-specific kernel/userspace protocols and replace or bypass standard graphics and input interfaces.

Advantages:
- Maximum freedom to tailor interfaces to a particular device.
- Could be justified for a narrow hardware capability unsupported upstream.

Disadvantages:
- Creates a large long-term maintenance and security burden.
- Requires custom drivers, tooling, diagnostics, and compatibility work.
- Conflicts with the project's simplicity and maintainability goals unless a concrete gap is demonstrated.

## Decision

**PROPOSED: adopt Option A as the production architecture.**

The production presentation path should use DRM/KMS under the Wayland compositor. Touch and physical controls should use maintained Linux input drivers and the Linux input/evdev path, with the compositor owning focus and event routing. Applications should receive toolkit and Wayland events only.

Display power and brightness are implemented by the appropriate kernel interfaces and hardware drivers, while product-level policy remains with the TALKEN Power Manager. Haptic output should be mediated by system policy; applications must not access the actuator directly.

This is a logical software-interface decision, not a hardware selection. The project must validate the actual DRM/KMS, touch, backlight, and haptic drivers on candidate hardware before promoting the decision or selecting components.

## Consequences

Positive:
- Clear ownership across hardware drivers, kernel interfaces, compositor, shell, services, and applications.
- Stronger sandbox boundaries and less vendor-specific application code.
- A replaceable hardware layer that fits the existing architecture.
- A direct path to test display, touch, wake, latency, and power behavior.

Negative:
- Candidate SoCs must be screened for maintained display and input support, not only CPU performance.
- The compositor and shell must implement consistent global gesture and input-priority rules.
- Hardware validation remains necessary even when a standard interface is present.
- Haptic policy adds an explicit system-owned boundary that must be integrated with power and application permissions.

Neutral:
- DRM/KMS, display link, touch controller, key layout, and haptic actuator remain OPEN.

## Validation

Before production-intent hardware selection:

1. Demonstrate the Wayland compositor on a candidate platform using its maintained DRM/KMS driver.
2. Verify required display modes, formats, composition, synchronization, brightness, suspend/resume, and recovery behavior.
3. Validate touch and physical keys through the Linux input subsystem and evdev.
4. Measure touch latency, accuracy, multi-touch behavior, wake power, and suspend/resume reliability.
5. Verify that sandboxed applications cannot access raw display, input, backlight, or haptic devices.
6. Measure display, touch, and haptic energy under representative workloads.
7. Document any necessary hardware-specific exception and its security and maintenance consequences.

## References

- [12 — Display and Input Architecture](../12-display-and-input-architecture.md)
- [04 — Hardware Architecture](../04-hardware-architecture.md)
- [06 — Power Architecture](../06-power-architecture.md)
- [09 — Application Architecture](../09-application-architecture.md)
- [11 — User Experience Architecture](../11-user-experience-architecture.md)
- Linux DRM/KMS: https://docs.kernel.org/gpu/drm-kms.html
- Linux input subsystem: https://docs.kernel.org/input/input.html
- Linux multi-touch protocol: https://docs.kernel.org/input/multi-touch-protocol.html
- Qt high-DPI support: https://doc.qt.io/qt-6/highdpi.html
