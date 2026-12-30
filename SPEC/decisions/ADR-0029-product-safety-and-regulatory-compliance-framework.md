# ADR-0029 — Product Safety and Regulatory Compliance Framework

- Status: PROPOSED
- Date: 2026-12-30
- Decision owners: TALKEN maintainers

## Context

A smartphone is a combined radio, battery-powered, network-connected electrical product with safety, cybersecurity, environmental, repairability and post-market responsibilities. Requirements differ by market, radio configuration, manufacturer role, product release date and applicable standards. A standards list alone is not a conformity plan.

## Constraints

- Target markets, manufacturer and final hardware configuration remain OPEN.
- Safety protection must not depend solely on userspace.
- Legal text and harmonised standards change; versions and dates must be tracked.
- Component certificates do not automatically establish finished-product conformity.
- The project has no certified prototype or laboratory evidence at this stage.

## Options considered

### Option A — Defer all safety/regulatory work until after hardware design

Advantages: fewer early tasks. Disadvantages: high risk of late redesign involving battery, antenna, USB-C, repairability, materials, enclosure and security support.

### Option B — Maintain a safety case and date-aware applicability register in parallel with architecture

Advantages: identifies design constraints early, preserves legal traceability and prevents unsupported claims. Disadvantages: requires continuous review by qualified specialists and may reveal constraints before a market is selected.

### Option C — Assume EU compliance as a universal baseline

Advantages: provides a concrete reference. Disadvantages: EU law does not cover every market; product category, exemptions, dates and national duties vary, and EU compliance does not establish global compliance.

## Decision

**PROPOSED: Option B.** TALKEN shall maintain a product hazard log, standards register, per-market legal applicability matrix, technical documentation plan and post-market obligations register from architecture through release. EU/EEA requirements are documented as a reference jurisdiction only. The project shall not assume that the EU is the initial or sole launch market.

Safety controls, risk acceptance and conformity claims require evidence appropriate to the exact product configuration and release date. No safety, certification, CE or legal compliance claim may be made solely from architecture documentation.

## Consequences

- Battery, charger, enclosure, RF, repairability, software update and vulnerability-support design must incorporate legal/safety constraints early.
- Product design may need market-specific configurations, labeling, firmware or accessories.
- Standards edition and harmonisation status must be rechecked before a conformity assessment.
- Qualified laboratories and regulatory specialists are required before launch.

## Validation

- Complete the hazard log and risk review for each prototype/production configuration.
- Confirm applicable legislation and harmonised standards per target market.
- Conduct appropriate battery, electrical, thermal, mechanical, RF/SAR, EMC, acoustic and environmental tests.
- Produce technical documentation, supplier evidence, declarations, labels and post-market procedures.
- Reassess after hardware, firmware, radio, battery, supplier or market changes.

## References

- [SPEC/32 — Product Safety, Regulatory and Compliance Readiness](../32-product-safety-regulatory-and-compliance-readiness.md)
- ADR-0004, ADR-0012, ADR-0016, ADR-0022, ADR-0023, ADR-0024 and ADR-0028
- Issues #60, #80, #83, #88 and #159–#161
