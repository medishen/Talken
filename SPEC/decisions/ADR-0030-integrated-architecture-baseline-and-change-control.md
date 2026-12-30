# ADR-0030 — Integrated Architecture Baseline and Change Control

- Status: PROPOSED
- Date: 2026-12-30
- Decision owners: TALKEN maintainers

## Context

TALKEN now has multiple subsystem specifications and architecture decisions spanning product direction, software, hardware, power, security, data, services, lifecycle, build, verification, observability, reliability, performance, storage, platform integration and safety. Without explicit authority, traceability and dependency rules, the documentation can drift, duplicate ownership or silently contradict itself.

## Constraints

- Accepted ADRs remain authoritative until superseded by a new accepted ADR.
- Proposed and open choices must not be presented as settled.
- Requirements and test evidence must remain traceable.
- Hardware, regional and certification claims require actual evidence.
- The integration review must not make unsupported selections to create the appearance of closure.

## Options considered

### Option A — Allow independent subsystem documents to evolve without central review

Advantages: low process overhead. Disadvantages: inconsistent API semantics, duplicated data authority, missed dependencies and contradictory assumptions.

### Option B — Maintain a controlled integrated baseline and review checklist

Advantages: makes authority, dependency and evidence chains explicit; supports consistent changes. Disadvantages: adds review work and requires discipline to update indexes and cross-links.

## Decision

**PROPOSED: Option B.** TALKEN shall maintain a central architecture index, ADR index, canonical domain ownership map, stable requirement namespaces, dependency graph and repeatable cross-spec review. Every material change must identify affected domains and requirements. Accepted decisions change only through superseding ADRs; proposals remain proposals until explicitly accepted.

The integrated baseline records both stable decisions and unresolved choices. Completion of documentation does not imply implementation, validation, certification or launch readiness.

## Consequences

- Architectural changes need traceability and impact analysis.
- Cross-domain requirements and API boundaries become reviewable.
- Open hardware and market decisions remain visible rather than being prematurely frozen.
- Prototype readiness can be assessed against explicit evidence gates.

## Validation

- Audit all specification links and ADR statuses.
- Check every requirement namespace for registration and uniqueness.
- Review data, identity, security, power, service, recovery, update and regulatory ownership.
- Confirm all critical open items have owner and prototype/market/hardware gate.
- Repeat the review after platform selection or significant requirement change.

## References

- [SPEC/33 — Architecture Integration and Consistency Review](../33-architecture-integration-and-consistency-review.md)
- SPEC/00–32
- ADR-0001–ADR-0029
- Issues #162, #163, #23, #34, #143, #146 and #157–#161
