# ADR-0010 — Serviceable Modular Mechanical Architecture

- Status: PROPOSED
- Date: 2026-12-30
- Decision owners: TALKEN maintainers

## Context

TALKEN's enclosure must integrate a display/touch assembly, battery, main and possible secondary boards, radio antennas, acoustics, thermal paths, buttons, connectors, and protective structures.

A fully bonded enclosure can reduce part count and improve rigidity or sealing, but may make common failures expensive to repair, complicate battery replacement, and increase material waste. A highly modular enclosure can improve serviceability but add connectors, fasteners, seals, tolerances, assembly time, volume, and failure points.

The project has not selected a target market, external dimensions, materials, battery replacement path, ingress rating, or manufacturing process. The mechanical architecture must preserve these choices until evidence exists.

## Constraints

- Simplicity, attractive industrial design, low power, and end-to-end control are core TALKEN priorities.
- Battery safety, antenna performance, thermal behavior, acoustic quality, ingress, and drop durability are system-level concerns.
- Display/input hardware and software boundaries are described in [12 — Display and Input Architecture](../12-display-and-input-architecture.md).
- Battery and power operating limits are governed by supplier specifications and the Power Architecture.
- Repairability and battery replacement may be constrained by target-market rules.
- No exact enclosure shape, material, fastener, or adhesive is selected.

## Options considered

### Option A — Predominantly bonded sealed enclosure

Use a highly integrated enclosure with extensive permanent adhesive bonding and a small number of replaceable assemblies.

Advantages:
- Potentially fewer fasteners and parts.
- May improve stiffness and ingress sealing.
- May simplify some automated assembly steps.

Disadvantages:
- Can make battery, display, port, or other repairs destructive or expensive.
- Often needs heat, solvents, or specialized tools for disassembly.
- Can complicate compliance with repairability and spare-part obligations in intended markets.
- May increase replacement waste and reduce field serviceability.

### Option B — Serviceable modular enclosure (recommended)

Use a controlled number of replaceable modules, documented fasteners and seals, and a deliberate disassembly sequence. Keep critical structure and sealing robust while designing access for the components most likely to require service.

Advantages:
- Supports battery and wear-component serviceability.
- Makes repair procedures, diagnostics, and replacement boundaries explicit.
- Can reduce whole-device replacement after a component failure.
- Can accommodate different market-required battery replacement paths.

Disadvantages:
- Adds interfaces, seals, tolerances, fasteners, and assembly steps.
- Can increase thickness, mass, cost, and ingress risk.
- Requires disciplined parts, repair, and reassembly documentation.

### Option C — User-serviceable architecture for all major modules

Make the battery, display, connectors, and most internal assemblies readily replaceable by the owner.

Advantages:
- Maximum direct user repair access.
- Clear replaceability and ownership.
- Potentially fewer specialized repair dependencies.

Disadvantages:
- Adds access interfaces and sealing complexity.
- May require compromises to structural stiffness and appearance.
- Not all modules can be safely or economically serviced by an ordinary user.
- Risks over-engineering the enclosure around a repair model not yet selected by the product.

## Decision

**PROPOSED: adopt Option B as the mechanical design baseline.**

TALKEN should use a serviceable mechanical architecture with explicit module boundaries, a documented opening/disassembly sequence, replaceable seals where appropriate, and a repair strategy for major wear or failure components.

The design should avoid making the battery, display, external connectors, keys, speakers, microphones, or other likely service components irreversibly bonded to unrelated assemblies unless a documented safety, structural, ingress, or lifecycle justification exists.

This does **not** mean every component must be user-replaceable or that the enclosure must have a removable rear cover. The battery replacement path, module inventory, fastening strategy, and sealing construction remain OPEN until target markets and prototype evidence are available. For EU smartphone scope, the two battery replacement alternatives in Annex II B of Regulation (EU) 2023/1670 must be applied precisely: a layperson in a use environment with the permitted basic tool conditions, or the alternative generalist/workshop process with its separate cycle-life and IP67 conditions. See [13 — Mechanical and Industrial Design Architecture](../13-mechanical-and-industrial-design-architecture.md) and [14 — Battery, Charging and Energy Storage Architecture](../14-battery-charging-and-energy-storage-architecture.md).

## Consequences

Positive:
- Repair and maintenance are designed into the product rather than added after enclosure freeze.
- Major failures can be addressed at the appropriate module boundary.
- The project can evaluate multiple battery replacement paths without rebuilding the entire mechanical architecture.
- Service instructions and post-repair testing become normal product artifacts.

Negative:
- More interfaces and seals may increase cost, volume, and reliability risks.
- Serviceable connections and gaskets require careful aging and reassembly tests.
- A serviceability target may conflict with the thinnest or simplest possible construction.

Neutral:
- Final materials, dimensions, display/battery removal direction, IP rating, and fastener count remain undecided.

## Validation

1. Produce a first-order CAD package with module boundaries and disassembly sequence.
2. Demonstrate removal and reinstallation of representative battery, display, charging, and button assemblies without damaging adjacent components.
3. Measure service time, tool requirements, part damage, and fastener/adhesive repeatability.
4. Re-test ingress, drop, torsion, RF, thermal, and acoustic behavior after representative service operations.
5. Compare user-serviceable and professional-service battery options against the chosen target-market requirements.
6. Review spare-part availability, repair documentation, component lifecycle, and total repair cost.
7. Record exceptions for any non-serviceable or permanently bonded assembly.

## References

- [13 — Mechanical and Industrial Design Architecture](../13-mechanical-and-industrial-design-architecture.md)
- [04 — Hardware Architecture](../04-hardware-architecture.md)
- [12 — Display and Input Architecture](../12-display-and-input-architecture.md)
- [ADR-0003 — Hierarchical Power Management Architecture](ADR-0003-power-architecture.md)
- Commission Regulation (EU) 2023/1670: https://eur-lex.europa.eu/eli/reg/2023/1670/oj/eng
- Commission Notice C/2026/5531: https://eur-lex.europa.eu/eli/C/2026/5531/oj
