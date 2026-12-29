# ADR-0011 — Hardware-Enforced Battery Safety and System-Managed Energy Policy

- Status: PROPOSED
- Date: 2026-12-30
- Decision owners: TALKEN maintainers

## Context

TALKEN's battery and charging architecture must support safety, long battery life, low power, a predictable user experience, and maintainable hardware. The product is based on Linux, but charging and battery protection must remain safe when the operating system is unavailable.

A single userspace daemon controlling all charging and protection functions would create an unsafe dependency on software availability. Conversely, placing all product policy in a fixed charger configuration would prevent the product from offering useful features such as battery health reporting, user charge limits, workload-aware power policy, and market-specific charging behavior.

The design therefore needs a clear responsibility boundary between hardware protection, charging/power-path hardware, battery measurement, kernel interfaces, and product-level policy.

## Constraints

- Hardware protection and charging safety must work without Linux, user space, or network access.
- The selected cell/pack supplier's charge/discharge/temperature limits are authoritative.
- Linux power-supply class is the kernel-to-userspace baseline for telemetry.
- The TALKEN Power Manager owns product-level power policy.
- The battery service boundary and replacement path are defined together with the mechanical architecture.
- Cell chemistry, capacity, topology, charger, PMIC, gauge, USB-C/PD profile, and charging rate remain OPEN.
- Target markets and regulatory applicability must be verified before component selection.

## Options considered

### Option A — Userspace-controlled charging and protection

Let the Power Manager or a daemon control the charger, with software responsible for safety decisions.

Advantages:
- Centralized product policy.
- Easy to change software behavior.
- Potentially fewer hardware policy interfaces.

Disadvantages:
- Unsafe dependency on OS, driver, process, and service availability.
- Cannot guarantee response during suspend, boot, recovery, crash, or loss of power.
- Weakens the independent protection boundary.
- Does not replace hardware charger and battery protection functions.

### Option B — Hardware-enforced safety with system-managed policy (recommended)

Use independent hardware protection and autonomous charger safeguards for cell safety. Expose measured state through kernel drivers and the Linux power-supply interface. Let the TALKEN Power Manager implement product-level charge limits, thermal-aware policy, and low-battery behavior within hardware-enforced limits.

Advantages:
- Preserves safety when software is unavailable.
- Separates measurement, safety enforcement, and user policy.
- Supports replaceable gauges/chargers across hardware candidates.
- Enables user-visible health and charge-limit features without making UI the safety authority.
- Aligns with the existing Power Manager and service architecture.

Disadvantages:
- Requires careful definition of hardware and software ownership.
- Driver and system-service integration still requires validation.
- Some product features depend on accurate gauge data and supported hardware controls.

### Option C — Fixed charger-only behavior with minimal telemetry

Use a hardware charger and protection circuit with limited battery reporting and no meaningful product-level charge policy.

Advantages:
- Small software surface.
- Potentially simple bring-up.

Disadvantages:
- Limits battery-health visibility, diagnostics, and lifetime features.
- Makes workload-aware charging and user-configurable limits difficult.
- Does not provide the desired product-level power-management behavior.

## Decision

**PROPOSED: adopt Option B as the battery and charging architecture baseline.**

The system should use:

1. Independent hardware protection for cell/pack safety.
2. A charger with chemistry-appropriate autonomous charge control and termination safeguards.
3. A controlled power path that allocates external input to system loads and battery charging within source, cable, hardware, thermal, and cell limits.
4. Battery monitoring/fuel-gauge functions exposed through the Linux power-supply class and documented TALKEN service APIs.
5. The TALKEN Power Manager for product-level charging, thermal, low-battery, and energy policy.
6. A trusted Settings surface for charge limits and battery-health information.

Hardware must retain the final safety authority. Software may request a more conservative limit but cannot override protection or the cell supplier's permissible operating envelope.

The decision does not select a cell chemistry, pack topology, charger, PMIC, fuel gauge, USB-PD profile, charge wattage, or battery replacement method.

## Consequences

Positive:
- Charging and protection remain safe across OS failure and power states.
- Product policy can evolve without bypassing hardware limits.
- Battery telemetry becomes a consistent system interface.
- Battery health, cycle information, and charge-limit features can be tested independently.
- Hardware candidates can be compared using clear interface and evidence requirements.

Negative:
- More than one hardware/software layer must be validated together.
- Accurate battery health and state estimation require measurement, calibration, and lifetime testing.
- Candidate hardware must expose sufficient telemetry and control capabilities.

Neutral:
- Cell topology, charger components, USB-PD profile, charging power, and battery capacity remain open.

## Validation

1. Demonstrate battery protection and charger safeguards with Linux and user space unavailable.
2. Verify chemistry-specific charging, termination, input limits, and temperature behavior against the selected cell supplier's requirements.
3. Demonstrate uninterrupted system power across supported source insertion/removal and load-transient conditions.
4. Validate fuel-gauge SoC/SoH accuracy, cycle count, and persistent battery information.
5. Test safe handling of invalid or absent temperature, gauge, pack, and charger data.
6. Verify all app access is mediated by trusted platform APIs and that applications cannot directly change charger or protection settings.
7. Validate applicable battery/charging standards and target-market regulations.
8. Test battery replacement and confirm compatible batteries are not blocked by device-specific software pairing where prohibited.

## References

- [14 — Battery, Charging and Energy Storage Architecture](../14-battery-charging-and-energy-storage-architecture.md)
- [06 — Power Architecture](../06-power-architecture.md)
- [04 — Hardware Architecture](../04-hardware-architecture.md)
- [13 — Mechanical and Industrial Design Architecture](../13-mechanical-and-industrial-design-architecture.md)
- Linux power-supply class: https://docs.kernel.org/power/power_supply_class.html
- USB Power Delivery: https://usb.org/usb-charger-pd
- Commission Regulation (EU) 2023/1670: https://eur-lex.europa.eu/eli/reg/2023/1670/oj/eng
- Commission Notice C/2026/5531: https://eur-lex.europa.eu/eli/C/2026/5531/oj
