# Safety Requirement Adequacy and Verifiability Review

- Status: **PROPOSED STATIC SCREEN — HUMAN REVIEW REQUIRED**
- Prepared: 2026-12-31
- Source allocation register: [Safety Control Allocation and Verification Traceability](safety-control-allocation-and-verification-traceability.md)
- G0: **BLOCKED** · ADR-0031: **PROPOSED** · P0: **NOT STARTED**

## 1. Purpose and scope

This review screens the exact canonical text of every unique requirement referenced by the current safety-allocation register. It asks whether each requirement can be bound to an identifiable target, decomposed into verifiable obligations, supported by an appropriate evidence route and evaluated against a defensible acceptance criterion.

The review does not rewrite normative requirements, approve a risk assessment, establish legal applicability, create test cases or authorize implementation. It is a static text-level triage and must be checked by qualified Product Safety/Risk, subsystem and QA reviewers.

Canonical machine-readable register: [safety-requirement-adequacy-review.json](safety-requirement-adequacy-review.json). Generated requirement-level view: [tests/safety-requirement-adequacy-review.csv](../tests/safety-requirement-adequacy-review.csv).

## 2. Inventory

| Measure | Count |
|---|---:|
| Unique requirement definitions reviewed | 105 |
| Direct allocation-reference pairs | 254 |
| Inherited CCF reference pairs | 110 |
| Requirements carrying applicability/configuration flags | 37 |
| Composite clauses flagged for decomposition | 52 |
| Requirements with no acceptance criterion in the requirement text | 101 |
| Requirements with one or more ambiguity flags | 75 |

### Static testability classes

| Class | Count |
|---|---:|
| `BLOCKED_PENDING_APPLICABILITY_OR_CONFIGURATION` | 37 |
| `REVIEW_OR_AUDIT_EVIDENCE_ROUTE` | 13 |
| `BEHAVIORAL_TEST_CANDIDATE_CRITERIA_GAP` | 21 |
| `DECOMPOSE_BEFORE_TEST_DESIGN` | 34 |

These counts describe this screening rubric only. They are not pass/fail results, percentages of safety coverage or determinations of requirement correctness.

## 3. Screening rubric

- `BLOCKED_PENDING_APPLICABILITY_OR_CONFIGURATION`: the final target is still conditional on component selection, hardware support, SKU, market, operator or another declared applicability condition.
- `DECOMPOSE_BEFORE_TEST_DESIGN`: one clause combines multiple hazards, domains, operating states or outcomes that need separate verification scenarios and acceptance rules.
- `REVIEW_OR_AUDIT_EVIDENCE_ROUTE`: the proof is mainly a controlled record, assessment, declaration, traceability record or decision. It is not by itself a product runtime test.
- `BEHAVIORAL_TEST_CANDIDATE_CRITERIA_GAP`: the clause describes a product behavior, but still needs defined stimuli, expected outcomes, failure behavior and pass/fail criteria.

Each row also records normative force, applicability flags, atomicity, acceptance-criteria status, ambiguity flags, original verification hint (where a source table provides one), and the direct/inherited allocation provenance.

## 4. Cross-cutting findings

### 4.1 “Safe”, “required”, “bounded” and “validated” are not acceptance criteria on their own

Several requirements use safety-significant words without defining the controlled boundary in the same clause. Examples include thermal protection, cell/pack limits, current arbitration, low-battery shutdown, emergency-call fallback, RF exposure, audio output, service quarantine and stale-location handling.

The final verification basis must identify the selected component limits, current normative standards, market/operator requirements or approved product risk criteria. This review deliberately does not supply replacement numerical limits.

### 4.2 Applicability must be resolved before a test can be designed

A number of requirements depend on a selected battery/charger, supported platform capability, antenna/enclosure, radio SKU, EU product scope, target market or operator. These are legitimate conditional requirements, but they cannot be verified against an unspecified configuration. Keep applicability decisions separate from implementation evidence.

### 4.3 Broad assessment/documentation clauses need controlled outputs

Requirements that say “assess”, “evaluate”, “document”, “consider”, “include” or “maintain” need a named evidence artifact, mandatory fields, version/revision rules, accountable author and reviewer, approval status, update trigger and retention rule. A document existing is not enough; completeness and currency need objective checks.

### 4.4 Composite clauses need decomposition

Examples include:
- `RAD-017`: RF exposure/SAR, EMC, spectrum and operator certification;
- `SAFE-012`: mechanical, ingress, impact, connector and battery-swelling hazards;
- `SAFE-017`: acoustic, optical, haptic and warning risks;
- `PWR-021`: source, cable, connector, charger, cell, thermal and system limits;
- `PWR-025`: powered-off, suspend, recovery and OS-failure charging states;
- `HW-105`: mechanical, thermal, RF, corrosion, chemical and end-of-life compatibility;
- `SEC-024`: identity, permission, BFU, revocation and diagnostic privacy properties.

One evidence item or one test must not be assumed to close every branch. Decompose into linked cases and retain a top-level parent requirement.

### 4.5 Emergency-service requirements need market-specific scenarios

`AUD-025`, `LOC-014`, `RAD-023`, `INTG-017` and related requirements require an approved market/operator scope, supported service path, test authority, failure/fallback behavior and exact handset/modem/audio/location configuration. Emergency-call exercises must use approved operator/lab procedures, not casual live calls.

### 4.6 Retry, power and degraded-state requirements need explicit bounds and state models

`REL-008..REL-010`, `REL-018..REL-020`, `PWR-013..PWR-014` and `SAFE-011` need explicit state transitions, thresholds or limits sourced from engineering evidence, terminal outcomes, priority rules and failure behavior. Terms such as “bounded”, “unnecessary”, “safe”, “degraded” and “must not block” should be tied to scenarios and measurable outcomes.

### 4.7 Governance gates need named authority and defined vocabulary

`SAFE-004`, `SAFE-006`, `SAFE-035` and `PROT-024` depend on a risk method, meaning of “critical/unacceptable”, approval authority and the exact evidence package that blocks progression. G0 remains blocked, so this authority is not presumed appointed.

## 5. Highest-value refinement queue

1. **Independent energy protection:** `SAFE-007`, `PWR-012`, `PWR-018`, `PWR-019`, `PWR-021`, `PWR-025`, `INTG-024`, `REL-031`. Define the exact independent protection boundary, cell/charger limits, invalid-input behavior and supported host-offline states.
2. **Thermal protection and combined load:** `SAFE-010`, `SAFE-011`, `PWR-010`, `PWR-013`, `CAM-018`, `HW-061`, `HW-093`, `HW-096`, `HW-097`, `INTG-025`. Define sensor faults, priority arbitration, measurement locations and sourced component limits.
3. **Emergency communication and location:** `AUD-025`, `LOC-013..LOC-015`, `RAD-023`, `SRV-029..SRV-031`, `SRV-040`, `SRV-042`, `SRV-044`. Define market/operator matrix, trusted route, freshness, validity, audio fallback and test authority.
4. **RF and regional configuration:** `SAFE-014..SAFE-016`, `SAFE-022`, `RAD-009`, `RAD-017`, `HW-060`, `HW-123`, `HW-125`. Separate per-domain conformity obligations and bind exact SKU, antenna, firmware and market profile.
5. **Repair, manufacturing and materials:** `SAFE-012`, `SAFE-013`, `SAFE-018`, `SAFE-031`, `SAFE-032`, `HW-090..HW-107`. Define quarantine triggers, repair acceptance, part/revision traceability and change requalification matrix.
6. **Update and reliability:** `SEC-005`, `SRV-027`, `REL-024..REL-027`, `INTG-012`, `INTG-027`. Define component compatibility, interruption states, rollback data constraints and post-boot health criteria.
7. **Risk and evidence governance:** `SAFE-001`, `SAFE-002`, `SAFE-004`, `SAFE-005`, `SAFE-029`, `SAFE-030`, `SAFE-035`, `PROT-017`, `PROT-024`. Define controlled records, accountable approval, evidence configuration identity and gate acceptance.

This queue is prioritization for review, not a risk score or an approved change request. The complete exact requirement-level mapping and suggested refinement actions are in the JSON/CSV rows.

## 6. Important distinction: requirements that govern evidence vs requirements that govern product behavior

Some requirements are correctly verified by inspection or audit (for example, market applicability matrices, material declarations, revision traceability, controlled labels, and signed configuration records). Others require integration or physical verification (for example, independent pack protection, thermal mitigation, emergency two-way audio, RF exposure and post-repair ingress). Do not create a runtime test merely to give a documentary requirement a test ID, and do not accept a document as proof of a physical behavior.

## 7. Required next actions

- Appoint or explicitly disposition the Product Safety/Risk Authority and role-based requirement owners.
- Confirm scope choices: hardware/pack/charger, modem/radio SKU, accessories, manufacturing/repair model, target markets and operators.
- Review and correct the static classification for every requirement.
- Decompose composite requirements and define objective evidence completeness rules for process requirements.
- Approve sourced acceptance criteria and risk vocabulary.
- Only after G0 and the relevant phase gate, register test cases with configuration, stimuli, expected outcomes, limits, method, sample, uncertainty, evidence and reviewer.

## 8. Boundaries

- No normative requirement text was changed.
- No numerical safety threshold was invented.
- The 80% and 95% values in `PWR-026` and `PWR-027` are copied from the source requirement only; their date-dependent legal applicability remains a separate review.
- No new test case IDs were created.
- No implementation, runtime, board, lab or qualification verification was performed.
- No risk score, residual-risk acceptance, safety case or regulatory compliance claim is made.
- G0 remains BLOCKED; ADR-0031 remains PROPOSED; P0 remains NOT_STARTED.
