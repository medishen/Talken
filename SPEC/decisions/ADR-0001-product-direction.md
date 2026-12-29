# ADR-0001 — TALKEN Product Direction

- **Status:** ACCEPTED
- **Date:** 2026-12-29
- **Decision owners:** TALKEN project

## Context

TALKEN needed a clear product category to guide the product specification and prevent the architecture from drifting between a feature phone and a smart phone.

The project also needed explicit priorities to guide future hardware, software, interaction, and power decisions.

## Options considered

### Minimal feature phone

A device focused primarily on calls, messaging, contacts, and a small set of essential functions.

This would reduce software and hardware complexity, but would not match the intended smart-device direction.

### Smart phone

A general-purpose connected device with an application execution model and smart-phone capabilities.

This offers a broader software platform and greater flexibility, but introduces significant complexity in operating environment, security, power management, connectivity, and application support.

### Hybrid

A smart-capable device with a deliberately restricted feature set and interaction model.

This can be a useful product strategy, but the term does not define the technical capability boundary precisely enough by itself.

## Decision

TALKEN is a **smart phone**.

The accepted priorities, in order of emphasis, are:

1. Simplicity.
2. Beautiful design.
3. Low power consumption.
4. Control over hardware and software.

The product should provide meaningful smart-phone capabilities while avoiding unnecessary complexity. Simplicity is a design constraint, not a reason to reduce TALKEN to a feature phone.

## Consequences

### Positive

- Establishes a clear product category.
- Requires the architecture to account for general-purpose software and connected services.
- Gives the project a consistent basis for evaluating components and operating-system strategies.
- Makes simplicity, design, efficiency, and control explicit trade-off criteria.

### Negative and risks

- A smart-phone architecture may require substantially more memory, processing capability, software maintenance, and energy than a feature phone.
- Cellular integration, application isolation, secure updates, and regional compliance may constrain component and OS choices.
- The desired level of control may conflict with the practical use of vendor-controlled modem and silicon components.

### Constraints for future decisions

- Do not select hardware before defining workloads and power budgets.
- Do not select an OS solely because it is familiar or easy to prototype.
- Do not assume that implementing every subsystem from scratch is necessary or feasible.
- Identify closed-source and vendor-controlled components explicitly.
- Preserve a simple, coherent user experience even if the internal system is technically sophisticated.

## Validation

The product definition and system architecture documents must reflect this decision. Detailed capability, performance, power, and compatibility requirements remain to be specified.

## References

- [00 — Specification Overview](../00-overview.md)
- [01 — Vision and Engineering Principles](../01-vision-and-principles.md)
- [02 — Product Definition](../02-product-definition.md)
- [03 — System Architecture](../03-system-architecture.md)
