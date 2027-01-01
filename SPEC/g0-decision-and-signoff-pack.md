# TALKEN G0 Decision and Sign-off Pack

- Document ID: `TALKEN-G0-DECISION-PACK`
- Status: **PROPOSED — decision preparation only**
- Prepared: 2026-12-31
- Canonical machine-readable companion: [g0-decision-and-signoff-pack.json](g0-decision-and-signoff-pack.json)
- Governing baseline: [SPEC/34 — Prototype Readiness](34-prototype-readiness-and-architecture-baseline.md)
- Governing ADR: [ADR-0031 — Prototype Entry, Evidence and Exit Gates](decisions/ADR-0031-prototype-entry-and-exit-gates.md) (**PROPOSED**)

> **This pack is not an approval.** It does not appoint anyone, accept a risk, change an ADR status, pass G0, or authorize P0. It is a controlled checklist and decision record for the people who hold the relevant authority.

## 1. Decision required

G0 is still **BLOCKED**. The current blockers are:
- [#164 — approve or revise the P0–P3 charter and G0–G5 exit criteria](https://github.com/medishen/Talken/issues/164).
- [#165 — appoint decision authorities and assign maintainers or record accepted UNSTAFFED risks](https://github.com/medishen/Talken/issues/165).

The P0 parent [#166](https://github.com/medishen/Talken/issues/166) remains **NOT STARTED**. No product Yocto build, runnable image, P0 implementation or qualification is authorized before G0 is formally passed.

The decision packet separates three things that must not be conflated:
1. **Charter approval:** the Product Owner's explicit decision on a specific revision of ADR-0031 and its P0–P3 / G0–G5 boundaries.
2. **Authority and staffing:** actual named people, GitHub assignments and evidence of delegation; role labels alone are not appointments.
3. **Gate disposition:** a G0 decision by the authority designated in the approved charter, based on refreshed evidence and explicit residual-risk dispositions.

## 2. Required Product Owner decision for #164

The Product Owner must select exactly one outcome and record it in #164 against the exact ADR-0031 revision reviewed:

| Outcome | Required treatment |
|---|---|
| `APPROVE_AS_PROPOSED` | Approve the reviewed ADR-0031 revision without substantive changes; record approver, date, revision and evidence. |
| `APPROVE_WITH_AMENDMENTS` | List every amendment and condition; commit the agreed edits first; then record approval against the resulting revision. |
| `DEFER` | Record why the decision is deferred, what evidence or decision is missing, who owns it and the review trigger. ADR-0031 stays PROPOSED; G0 stays BLOCKED. |
| `REJECT_AND_REBASELINE` | Record the rejected assumptions and required replacement scope; prepare a replacement proposal under change control. ADR-0031 stays PROPOSED; G0 stays BLOCKED. |

The decision must explicitly cover:

- P0, P1, P2 and P3 purpose, scope, non-goals, entry/exit criteria and evidence limits.
- G0–G5 entry/exit conditions, blocker policy, waiver authority, waiver evidence and review/expiry triggers.
- The distinction between host/emulator, candidate development-board, integrated handset and production-intent evidence.
- Safe test constraints for battery, charging, thermal/electrical safety, RF and emergency-call work. Laboratory, operator and legally required approvals cannot be waived by a project decision.
- Who may approve product scope, architecture/ADR changes, security residual risk and milestone gates.
- How decisions, dissent, alternatives, amendments and residual risks are retained.

A draft, issue comment that merely says “looks good,” a green documentation CI run or a delegated engineering recommendation is not a substitute for this explicit decision.

## 3. Authority appointments and staffing required by #165

The proposed authority model is described in [SPEC/34 §14](34-prototype-readiness-and-architecture-baseline.md#14-decision-accountability-authority-and-disposition-protocol). The following roles must be populated by actual people or explicitly delegated authorities in the approved governance record:

| Role | Current state | Evidence required |
|---|---|---|
| TALKEN Product Owner | **UNASSIGNED** | Person's name, GitHub login, scope of authority and appointment/delegation record. |
| TALKEN Architecture Decision Authority | **UNASSIGNED** | Person's name, GitHub login, ADR/architecture authority boundary and appointment/delegation record. |
| TALKEN G0 Gate Authority | **UNASSIGNED** | Named approver or explicit delegation in the ratified charter. |
| TALKEN Security Decision Authority | **UNASSIGNED** | Named authority and security-risk approval boundary; must not be inferred from implementation ownership. |

At minimum, before P0 is considered staffed, the canonical issues must have accountable owners for:
- [#166](https://github.com/medishen/Talken/issues/166): P0 parent delivery and coordination.
- [#139](https://github.com/medishen/Talken/issues/139), [#140](https://github.com/medishen/Talken/issues/140), [#141](https://github.com/medishen/Talken/issues/141) and [#142](https://github.com/medishen/Talken/issues/142): build/release inputs, reproducibility, SBOM/provenance and signing separation.
- [#34](https://github.com/medishen/Talken/issues/34), [#143](https://github.com/medishen/Talken/issues/143) and [#144](https://github.com/medishen/Talken/issues/144): verification strategy, harness and evidence handling.
- [#41](https://github.com/medishen/Talken/issues/41), [#49](https://github.com/medishen/Talken/issues/49), [#54](https://github.com/medishen/Talken/issues/54) and [#147](https://github.com/medishen/Talken/issues/147): service, identity/profile, readiness and diagnostic integration relevant to the approved first slice.

This is a minimum staffing focus, not a claim that these issues are currently assigned. Each issue must show one named accountable maintainer. Contributors and reviewers may be additional participants.

## 4. UNSTAFFED risk disposition

Where no qualified maintainer is available, do not invent an assignee and do not silently treat the role as staffed. Record an explicit UNSTAFFED disposition in the canonical issue with all of the following:

1. Workstream or issue and the unfilled role.
2. Why a qualified owner is unavailable and what competence is required.
3. Impact of remaining unstaffed and the gate it blocks.
4. Mitigation, or an explicit statement that no mitigation is available.
5. The authority permitted by the ratified charter to accept the residual risk.
6. A durable acceptance record and a dependency-based review trigger or expiry condition.

An UNSTAFFED record is **not automatically accepted**. The person or team recording the gap cannot approve their own residual risk unless the approved authority model explicitly permits that and the conflict is recorded. An accepted staffing risk does not waive law, safety requirements, qualified test requirements or evidence obligations.

## 5. Current G0 finding ledger

The G0 finding statuses below remain unchanged. The current traceability snapshot (33 CSV rows, 19 mapped IDs, 792 unmapped IDs) was structurally validated in [CI run #53163653475](https://github.com/medishen/Talken/actions/runs/53163653475) on commit `db40988218688e61860eb718a06d5803bce2e3d4`. This is static documentation evidence only; G0 remains BLOCKED.

| Finding | Current state | Owner / canonical issue | Meaning |
|---|---|---|---|
| G0-001 — canonical requirement ownership | RESOLVED | SPEC/33 | Keep one canonical definition per requirement ID. |
| G0-002 — checked local documentation links | PASS | #163 | Structural link validation is automated. |
| G0-003 — ADR inventory/status consistency | PASS | #163 | File/index/status consistency is checked; proposed ADRs remain non-binding. |
| G0-004 — explicit prototype charter decision | **BLOCKED** | #164 | No Product Owner approval/revision of ADR-0031 is recorded. |
| G0-005 — named authority and real maintainer ownership | **BLOCKED** | #165 | Product Owner, Architecture Decision Authority and required maintainers are not formally appointed/assigned. |
| G0-006 — validator and requirement traceability | **PARTIAL** | #163 | CI and static checks pass, but requirement mapping is incomplete. |
| G0-007 — P0 build/boot/execution evidence | **NOT STARTED** | #166 | Correctly held until G0 passes. |

### G0-006 traceability snapshot

- 33 rows in `tests/traceability.csv`.
- 19 of 811 unique requirement IDs mapped.
- 792 requirement IDs remain unmapped.
- The [traceability gap analysis](requirement-traceability-gap-analysis.md) and [792-row planning register](../tests/traceability-gap-register.csv) preserve the exact unmapped set. Candidate verification routes are heuristic proposals for domain-owner/QA review only; they do not add test IDs, count as mappings or provide execution evidence.
- Planned runtime scenarios are not executed tests and do not become evidence by being listed.
- The correct disposition is not to fabricate test cases or mark broad coverage complete. The remaining requirements need real test/analysis mappings or reviewed deferred/not-applicable dispositions with accountable ownership, rationale and a review trigger.

### What CI #186 actually proves

At the earlier CI #186 snapshot, the successful documentation workflow checked 72 Markdown files, 585 relative links, 768 requirement definitions, 42 registered namespaces, 31 ADR entries, 89 GitHub issue references and 29 traceability rows. It passed 123 unit/static tests. Those counts are historical and do not describe the current repository inventory.

This is structural and static evidence only. It does not prove a product build, a bootable image, runtime service behavior, security-control execution, target hardware, RF, battery safety or product qualification.

## 6. G0 re-evaluation checklist

Do not mark an item complete until its evidence is linked from the canonical issue and the relevant source document.

- [ ] A named Product Owner and appointment/delegation evidence are recorded in #165.
- [ ] A named Architecture Decision Authority and appointment/delegation evidence are recorded in #165.
- [ ] A named G0 Gate Authority, or explicit approved delegation, is recorded.
- [ ] The Product Owner selects one of the four outcomes in Section 2 for a specific ADR-0031 revision.
- [ ] Any approved amendments are committed; ADR-0031 and the decision index reflect the actual recorded decision.
- [ ] P0-critical issues have named accountable maintainers, or each UNSTAFFED item has an explicit, accepted risk disposition from the authorized authority.
- [ ] G0-006's unmapped requirements have an approved scoped disposition and follow-up ownership; no synthetic tests or pass claims are added.
- [ ] The G0 ledger and evidence links are refreshed in SPEC/34, #164 and #165.
- [ ] The authorized gate authority records the final G0 decision and evidence. Only after that may #166 move from NOT STARTED.

The machine-readable companion stores these checklist entries as `satisfied: false`. They must not be flipped to true by a documentation-only edit; each change requires the referenced human decision or evidence.

## 7. Conditions after a decision

If the Product Owner approves the charter:
1. Record the exact outcome, revision, approver and date in #164.
2. Update ADR-0031 status only after the approved text is committed and the formal decision is recorded.
3. Record authority appointments and issue assignees in #165; record accepted UNSTAFFED dispositions individually.
4. Refresh G0-001..G0-007 with evidence references and unresolved residual risks.
5. Ask the designated G0 authority to record PASS or BLOCKED with the supporting evidence bundle.
6. Only a recorded G0 PASS may authorize the P0 work tracked by #166.

If the charter is deferred or rejected, keep ADR-0031 PROPOSED, keep G0 BLOCKED and rebaseline the proposal. Do not start P0.

## 8. Non-authorizations

This pack does not:
- approve ADR-0031 or any other proposed ADR;
- appoint a Product Owner, Architecture Decision Authority, security authority, gate authority or maintainer;
- accept product, safety, regulatory or security risk;
- pass G0 or authorize a product build, runnable image, P0 implementation or P0 qualification;
- turn static validation into runtime or hardware evidence.

## 9. Normative references

- [SPEC/34 — Prototype Readiness](34-prototype-readiness-and-architecture-baseline.md)
- [SPEC/33 — Architecture Integration and Consistency Review](33-architecture-integration-and-consistency-review.md)
- [ADR-0031 — Prototype Entry, Evidence and Exit Gates](decisions/ADR-0031-prototype-entry-and-exit-gates.md)
- [#163 — validation and traceability](https://github.com/medishen/Talken/issues/163)
- [#164 — charter decision](https://github.com/medishen/Talken/issues/164)
- [#165 — authority and maintainer assignments](https://github.com/medishen/Talken/issues/165)
- [#166 — P0 parent implementation issue](https://github.com/medishen/Talken/issues/166)
- [#169 — staged security implementation roadmap](https://github.com/medishen/Talken/issues/169)
