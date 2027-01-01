# TALKEN Requirement Review Priority and Dependency Queue

- Status: **HEURISTIC REVIEW QUEUE — not an approved risk assessment or verification plan**
- Prepared: 2027-01-01
- Source: [794-row unmapped requirement gap register](../tests/traceability-gap-register.csv)
- Queue: [requirement review priority queue](../tests/requirement-review-priority-queue.csv)
- Canonical mapping: [tests/traceability.csv](../tests/traceability.csv)
- Governing strategy: [SPEC/26](26-testing-strategy-quality-assurance-and-verification-engineering.md)
- G0 boundary: [SPEC/34](34-prototype-readiness-and-architecture-baseline.md)

## Purpose and limitations

This companion orders the 794 unmapped requirements for human review using broad consequence-related keyword signals and the existing earliest candidate evidence phase. Current snapshot: 794 rows — 454 H1_REVIEW_FIRST, 129 H2_ELEVATED_REVIEW and 211 H3_STANDARD_REVIEW. It is a planning aid only. It does not establish actual risk, applicability, implementation priority, owner assignment, test approval, execution or evidence. Original source text and source-register fields are retained.

## Heuristic classification

Risk-review tiers are independent of delivery phase. H1 means at least two signal families, a safety/regulatory/physical signal, or a MUST requirement with a security/privacy/trust signal. H2 means one or more specialist signals without the H1 rule; H3 means no listed signal was detected.

- **H1_REVIEW_FIRST**: multiple signal families, any safety/regulatory/physical signal, or a MUST/MUST NOT requirement with a security/privacy/trust signal.
- **H2_ELEVATED_REVIEW**: at least one specialist signal family, without the H1 rule.
- **H3_STANDARD_REVIEW**: no listed keyword signal detected. This is not evidence of low risk; keyword heuristics can miss important hazards.

Signals include safety/regulatory/physical, security/privacy/trust, data durability and connectivity. Reviewers must compare these heuristic flags with the actual threat model, hazard analysis, system architecture and product/market applicability.

Delivery priority is copied from the existing earliest candidate phase: P0 after G0, P1 candidate board/BSP/physical component, P2 integrated handset, P3 production qualification. P0-HIGH means P0 candidate work with one or more specialist signals; it never overrides G0.

## Review order and dependencies

Rows are sorted by H1, H2, H3, then candidate evidence wave, then requirement ID. This is a reproducible review order, not an objective severity ranking.

| Wave | Dependency |
|---|---|
| W1 | P0 software/host/QEMU or component evidence, only after G0 approval |
| W2 | Selected candidate board, BSP, firmware or physical component |
| W3 | Integrated handset and cross-subsystem behavior |
| W4 | Production-intent configuration and applicable market qualification |

A requirement may need evidence at multiple phases. Domain owners and QA must identify all later confirmation dependencies; host/QEMU results cannot prove physical behavior.

## Required reviewer workflow

1. Confirm exact requirement wording, applicability and product/market configuration.
2. Identify the accountable domain owner and QA reviewer; proposed role labels are not staff assignments.
3. Check precision, observability, acceptance criteria and testability; raise a requirement change where ambiguous rather than inventing thresholds.
4. Review threat/hazard impact, failure consequence, dependencies, safe-abort conditions and evidence sufficiency.
5. Approve or revise method, test level, target, prerequisites, fixtures and evidence format.
6. Record a disposition with rationale. Add a row to tests/traceability.csv only when a real test, analysis, inspection or other approved evidence unit exists.

## Pre-G0 boundary

Before G0, only static document review, architecture analysis, issue/backlog preparation and governance work are permitted. This queue does not authorize a Yocto product build, runnable image, P0 implementation, QEMU product execution, hardware experiment or qualification. G0 blockers, ADR-0031 status and maintainer/authority decisions remain unchanged.

## Audit

The CSV is a derived planning artifact. It contains no test-case IDs, execution results, evidence references or named personnel. Recreate it from the source gap register using the documented heuristic before changing the source; review changes with domain owners and QA rather than treating the generated tier as authoritative.

## References

- [Requirement Traceability Gap Analysis](requirement-traceability-gap-analysis.md)
- [Security Implementation Roadmap](security-implementation-roadmap.md)
- [System-wide Security Threat Model](system-security-threat-model.md)
- [SPEC/26 — Testing Strategy](26-testing-strategy-quality-assurance-and-verification-engineering.md)
- [SPEC/34 — Prototype Readiness](34-prototype-readiness-and-architecture-baseline.md)