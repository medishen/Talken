# ADR-0003 — Hierarchical Power Management Architecture

- **Status:** ACCEPTED
- **Date:** 2026-12-29
- **Decision owners:** TALKEN project

## Context

Low power consumption is one of TALKEN's primary product priorities. Power behavior affects the complete device: processor, memory, display, modem, radios, sensors, audio, storage, charger, battery, and thermal design.

The product uses an embedded Linux baseline. The power architecture therefore needs to coordinate product behavior without replacing Linux kernel and hardware power-management mechanisms.

## Decision

TALKEN adopts a hierarchical, policy-driven power architecture with three layers:

1. **Hardware/platform:** PMIC, battery protection, charger, power domains, retention, thermal cutoffs, and hardware wake sources.
2. **Linux kernel:** Runtime PM, system suspend/resume, CPUIdle, CPUFreq, Devfreq where applicable, wakeup-source handling, thermal framework, and power-supply interfaces.
3. **Product policy:** a dedicated TALKEN Power Manager service exposed to trusted system components through a versioned D-Bus API.

The following product policy decisions are accepted:

- Runtime PM is the default device-level power mechanism where supported.
- Suspend-to-RAM is the target deep screen-off state when supported by the selected SoC.
- S2Idle is allowed for early bring-up, diagnostics, or as a platform fallback, but does not replace deep-suspend validation.
- Hibernation is excluded from the first-generation baseline unless a future ADR demonstrates a concrete requirement.
- Power policy is event-driven and minimizes polling and unnecessary wakeups.
- Thermal protection overrides all performance and power preferences.
- Battery and charging safety must work independently of user-space availability.
- The modem must support the telephony behavior and host wake signaling required during screen-off operation.
- A separate always-on MCU/controller will not be added without a measurable requirement and benefit.
- Power and battery-life claims require repeatable measurements under documented workloads.

## Rationale

This design preserves a clear boundary between policy and mechanism. The product service decides what the device should prioritize; kernel drivers and hardware perform the supported transitions. Centralized policy improves consistency and diagnostics without requiring custom kernel power-control code for each product behavior.

Suspend-to-RAM is the intended target for prolonged screen-off states because it retains system memory while allowing platform devices and domains to enter deeper low-power states. Actual support, wake sources, and energy savings are hardware-dependent and must be demonstrated on the selected platform.

## Consequences

### Positive

- Power policy has one product-level owner and explicit interfaces.
- Kernel mechanisms and hardware protections remain authoritative.
- Energy regressions can be measured and traced by subsystem and workload.
- The architecture can evolve with different SoCs without rewriting product policy.
- Thermal and battery safety are not delegated solely to user space.

### Negative and risks

- A reliable Power Manager requires robust kernel drivers and accurate hardware telemetry.
- Deep suspend may be unavailable or incomplete on candidate SoCs.
- Modem integration and wake signaling are major sources of risk.
- Central policy can become a complexity hotspot unless service boundaries and state transitions remain explicit.
- Meaningful battery-life claims require real hardware and controlled test conditions.

## Deferred decisions

- Battery chemistry and capacity.
- PMIC, charger, fuel gauge, and power-path components.
- SoC and its supported suspend/idle states.
- Modem and its low-power/wakeup behavior.
- Exact wakeup-source set.
- Auxiliary always-on controller.
- Thermal limits and sensor placement.
- Numerical current, power, battery-life, and wake-latency targets.

## Validation

Validation requires measuring battery-input and subsystem power under reproducible workloads, testing runtime PM and suspend/resume, measuring wake latency and spurious wakeups, verifying modem behavior, and testing low-battery and thermal responses on the selected hardware.

## References

- [04 — Hardware Architecture](../04-hardware-architecture.md)
- [05 — Software Architecture](../05-software-architecture.md)
- [06 — Power Architecture](../06-power-architecture.md)


## External references

- [Linux Runtime Power Management Framework](https://www.kernel.org/doc/html/latest/power/runtime_pm.html)
- [Linux System Sleep States](https://www.kernel.org/doc/html/latest/admin-guide/pm/sleep-states.html)
- [Linux Device Power Management Basics](https://www.kernel.org/doc/html/latest/driver-api/pm/devices.html)
- [Linux Power Supply Class](https://www.kernel.org/doc/html/latest/power/power_supply_class.html)
- [Linux Thermal Sysfs Interface](https://www.kernel.org/doc/html/latest/driver-api/thermal/sysfs-api.html)
- [systemd Sleep and Hibernation Configuration](https://www.freedesktop.org/software/systemd/man/latest/sleep.conf.d.html)
