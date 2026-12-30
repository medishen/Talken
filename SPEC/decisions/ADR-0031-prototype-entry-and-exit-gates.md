# ADR-0031 — Prototype Entry, Evidence and Exit Gates

- Status: PROPOSED
- Date: 2026-12-30
- Decision owners: TALKEN maintainers

## Context

The architecture specification spans product, software, hardware, services, lifecycle, build, verification, reliability, performance, storage, platform qualification and compliance. Without explicit prototype tiers and evidence gates, documentation completion can be mistaken for hardware readiness, emulated behavior can be overclaimed, and early implementation can lock unsupported platform assumptions.

## Constraints

- No SoC, modem, battery, storage, display or target market is selected.
- P0 software work can proceed before hardware selection.
- P1 requires a development platform with documented limitations.
- P2 requires integrated physical hardware and safety review.
- P3 requires production-intent manufacturing and conformity evidence.
- Critical safety, security, owner-data integrity and trust failures block advancement.

## Options considered

### Option A — One prototype milestone

Treat the first Linux image or development-board boot as the TALKEN prototype.

Advantages: simple milestone. Disadvantages: conflates host builds, board bring-up, integrated handset and product qualification; encourages unsupported claims.

### Option B — Staged P0–P3 prototypes with G0–G5 evidence gates

Separate emulated software integration, candidate platform bring-up, integrated engineering handset and production-intent validation.

Advantages: evidence has clear scope and platform decisions are made at the correct time. Disadvantages: more gates and documentation discipline.

### Option C — Wait for all hardware decisions before starting implementation

Advantages: avoids temporary platform choices. Disadvantages: delays software integration and leaves architecture contracts untested even where P0 can provide useful evidence.

## Decision

**PROPOSED: Option B.** TALKEN shall use staged prototype levels P0–P3 and gates G0–G5. P0 can begin before hardware selection; P1 requires an approved development-platform experiment; P2 requires an integrated handset and safety review; P3 requires production-intent design and market-specific qualification. Each level has explicit proof boundaries and must publish a traceable evidence package.

The architecture documentation baseline enables G0 review and P0 planning only. It does not authorize hardware design freeze, market launch, certification or production release.

## Consequences

- Work can progress in parallel without claiming that emulation proves hardware.
- Platform and product-specific decisions are delayed until mandatory gates have evidence.
- Hardware testing, safety analysis and legal applicability become explicit dependencies for P2/P3.
- Temporary development shortcuts must be removed or proven absent from production configurations.

## Validation

- Review G0 documentation, requirement and ADR indexes.
- Approve experiment scope and platform evidence matrix for G1.
- Rebuild/boot and record exact artifact identity for G2.
- Demonstrate a complete owner/service/app/data/power vertical path for G3.
- Validate integrated handset hardware and critical workflows for G4.
- Complete conformity, manufacturing, service, support and post-market evidence for G5.

## References

- [SPEC/34 — Prototype Readiness and Architecture Baseline](../34-prototype-readiness-and-architecture-baseline.md)
- SPEC/23, SPEC/25–33
- ADR-0022, ADR-0023, ADR-0024, ADR-0025, ADR-0026, ADR-0027, ADR-0028, ADR-0029 and ADR-0030
- Issues #23, #143, #146, #157–#166
