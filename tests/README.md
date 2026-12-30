# TALKEN test traceability registry

`traceability.csv` is the canonical machine-readable mapping from a maintained test case to the requirements it verifies.

## Row contract

- `test_case_id`: stable identifier in the form `TC-AREA-NNN`.
- `requirement_id`: exact registered requirement ID, such as `PWR-018`.
- `verification_method`: one of analysis, inspection, unit, component, contract, integration, qemu, development-board, integrated-handset, hil, qualification.
- `test_level`: one of static, unit, component, contract, integration, image-boot, end-to-end, qemu, development-board, integrated-handset, hil, qualification.
- `status`: planned, implemented, executed, passed, failed, blocked, inconclusive, waived, not-applicable.
- `owner`: accountable role or maintainer identity.
- `evidence_reference`: required for executed, passed, failed or waived rows; use a stable local artifact path, release evidence ID, or approved report URL.
- `notes`: optional context and applicability boundaries.

A test case may map to multiple requirements by using multiple rows with the same test_case_id and different requirement_id values. Duplicate test_case_id/requirement_id pairs are invalid.

## Baseline status

The registry now includes a small number of implemented static inspection cases for the initial Identity & Profile D-Bus contract. These rows verify the declared XML shape and written API invariants only. They do not prove a running service, runtime authorization, SELinux enforcement or durable storage. The validator continues to report unmapped requirement IDs; a green structural CI result does not mean broad product test coverage exists.

Additional caller-authorization and lock-barrier scenarios TC-AUTH-001..012 are registered as planned integration tests in [identity-profile-authorization.md](../interfaces/dbus/identity-profile-authorization.md). They are not implemented or executed; they must remain planned until a runtime service and trustworthy test fixture exist. Add mappings only when a real test case exists, classify its level honestly, and retain execution evidence before using executed/passed/failed/waived states. The test strategy remains defined in [SPEC/26](../SPEC/26-testing-strategy-quality-assurance-and-verification-engineering.md).

The proposed private Session/Auth interfaces are statically checked by `tests/test_dbus_contracts.py` against [internal-session-auth-wire-contract.json](../interfaces/dbus/internal-session-auth-wire-contract.json) and their three introspection XML files. This is signature/caller/ordering consistency evidence only. TC-WIRE-001..012 are planned runtime verification scenarios and are not implemented or executed.

The cross-service recovery contract is checked structurally by the recovery cases in `tests/test_dbus_contracts.py`; TC-XREC-001..018 remain planned runtime crash/reconciliation tests. The system-wide security threat register is checked by `tests/test_security_threat_model.py` and mapped to SEC-022 through TC-THR-001. Its TC-THREAT-RT-001..018 scenarios are planned only and do not represent penetration-test or hardware-validation evidence.

The system data-flow and attack-surface map is checked structurally by `tests/test_system_data_flow_map.py` and mapped to SEC-022 through TC-FLOW-001. Its 24 TC-FLOW-RT-001..024 scenarios are planned runtime/target tests only; they are not implementation, traffic capture, fuzzing or hardware-validation evidence. See [system-data-flow-and-attack-surface-map](../SPEC/system-data-flow-and-attack-surface-map.md).

The security control allocation and verification matrix is validated structurally by `tests/test_security_control_allocation.py` and mapped through TC-CTRL-001 to SEC-022, TST-035 and TST-040. This test checks logical allocation coverage across threat, flow and attack-surface registers; it does not validate implementation or execute the planned runtime scenarios. The 24 logical controls remain NOT_IMPLEMENTED and NOT_RUN until exact-image and target-hardware evidence exists.


The staged security implementation roadmap is checked by `tests/test_security_implementation_roadmap.py` and mapped through TC-ROADMAP-001 to SEC-022 and TST-032/TST-033/TST-035/TST-040. It verifies primary control allocation, package dependency graph, gate boundaries, issue/test references and evidence states. It is a static planning test only; all work packages remain NOT STARTED and no control/runtime test is thereby implemented or passed. See [security-implementation-roadmap](../SPEC/security-implementation-roadmap.md) and [Issue #169](https://github.com/medishen/Talken/issues/169).

The G0 decision and sign-off packet is maintained in [SPEC/g0-decision-and-signoff-pack.md](../SPEC/g0-decision-and-signoff-pack.md), with its machine-readable status in [g0-decision-and-signoff-pack.json](../SPEC/g0-decision-and-signoff-pack.json). `tests/test_g0_decision_pack.py` checks that charter approval, authority appointments, maintainer assignments and risk dispositions remain explicitly unresolved until supported by human decision records. These tests validate the packet's consistency only; they cannot appoint an authority, approve ADR-0031, accept a risk or pass G0.

## Unmapped requirement gap register

[`traceability-gap-register.csv`](traceability-gap-register.csv) is a planning-only companion, not a second test-case registry. It contains the exact 752-requirement set difference between 768 canonical definitions and 16 IDs in `traceability.csv`. Candidate verification method/level/phase/owner fields are heuristics for domain-owner and QA review; they do not represent approved tests, actual assignments, execution or evidence. `tests/test_traceability_gap_register.py` validates the inventory against the canonical SPEC parser and the current traceability CSV. Only real test cases and approved analysis/inspection records belong in `traceability.csv`.



The [requirement review priority and dependency queue](../SPEC/requirement-review-priority-and-dependency-queue.md) and generated requirement-review-priority-queue.csv (752 rows) provide a deterministic heuristic review order using broad consequence signals and candidate evidence phases. This is not an approved risk assessment, test plan, owner assignment or execution record. The CSV preserves source fields and contains no test IDs, execution states or evidence claims.


The [H1 security requirement review](../SPEC/h1-security-review-and-gap-review.md), tracked in [Issue #170](https://github.com/medishen/Talken/issues/170), and [row-level crosswalk](h1-security-review-crosswalk.csv) join H1 triage rows to the security-control matrix using explicit requirement references only. The 146 H1 rows without an explicit matrix reference remain review gaps, not inferred mappings. `tools/build_h1_security_review_crosswalk.py` regenerates the CSV/JSON, and `tests/test_h1_security_review_crosswalk.py` checks exact set preservation, explicit-only mapping, linked reference integrity and control evidence-state boundaries. This is static planning validation only.


The deterministic priority queue is generated by tools/build_requirement_review_queue.py from the gap register. Its classifier uses requirement ID/text and source section only, deliberately excluding domain labels to avoid category-name leakage (for example, the word security in a broad domain label). tests/test_requirement_review_priority_queue.py checks exact source inventory, deterministic ordering, domain-label isolation, separation of power/connectivity from safety, RF token boundaries and phase dependencies. Current snapshot: 414 H1, 130 H2 and 208 H3 heuristic rows; all still require domain-owner/QA review.


The [hardware-domain H1 gap review](../SPEC/hardware-h1-subsystem-review-and-assurance-routing.md), tracked in [Issue #171](https://github.com/medishen/Talken/issues/171), routes 48 corrected H1 hardware-domain control-reference gaps into 15 security-control candidate reviews, 23 safety/regulatory/physical reviews, 8 functional-platform-integration reviews and 2 power/performance reviews. Candidate SCA IDs are suggestions only. `tools/build_hardware_h1_review_register.py` generates the register and summary; `tests/test_hardware_h1_review_register.py` checks exact set coverage, lane counts, candidate-control validity, source preservation and phase/gate boundaries.

The [preliminary product safety hazard review](../SPEC/product-safety-hazard-review-and-assurance-plan.md), tracked in [Issue #160](https://github.com/medishen/Talken/issues/160), maps the 23 requirements in the hardware H1 safety/regulatory/physical lane to 12 initial hazard scenarios. `tests/product-safety-hazard-register.csv` is the requirement-to-hazard crosswalk; `SPEC/product-safety-hazard-register.json` is the compact machine-readable catalogue. `tools/build_product_safety_hazard_register.py` regenerates the CSV/JSON and `tests/test_product_safety_hazard_register.py` checks source-set completeness, hazard linkage, phase preservation and evidence boundaries. Severity, likelihood and residual risk remain unassessed; this is documentation-only and not a complete hazard analysis or safety approval.

The [cross-system hazard review](../SPEC/cross-system-hazard-review-and-assurance-plan.md), tracked under [Issue #160](https://github.com/medishen/Talken/issues/160), extends the 12 subsystem-level parent scenarios with 12 interaction scenarios across power/thermal, charging, emergency communication, radio/firmware, updates, repair, manufacturing, reliability, UX and diagnostics. `tests/cross-system-hazard-interaction-register.csv` is the interaction index; `SPEC/cross-system-hazard-register.json` is the machine-readable catalogue. `tools/build_cross_system_hazard_register.py` validates parent links and regenerates both outputs; `tests/test_cross_system_hazard_register.py` checks deterministic output, unique scenarios, parent linkage, required fields, phase routing and evidence/gate boundaries. Cross-system rows link to parent hazard IDs to avoid double counting. Severity, likelihood and residual risk remain unassessed; this is documentation-only, not a complete safety analysis or verification evidence.

The [common-cause failure and qualitative fault-tree analysis](../SPEC/common-cause-failure-and-fault-tree-analysis.md), tracked under [Issue #151](https://github.com/medishen/Talken/issues/151) and [Issue #160](https://github.com/medishen/Talken/issues/160), records 9 unconfirmed common-cause hypotheses and 7 qualitative fault trees (57 nodes). `SPEC/common-cause-and-fault-tree-register.json` is the canonical model; `tests/common-cause-failure-register.csv` and `tests/fault-tree-node-register.csv` are generated views. `tools/build_ccf_fta_register.py` generates the CSVs, and `tests/test_ccf_fta_register.py` checks deterministic output, unique IDs, parent/CCF/requirement references, connected AND/OR tree structure, phase routing and evidence boundaries. No probabilities, common-cause factors, minimal cut sets or independence claims are assigned. This is documentation-only, not a quantitative reliability analysis or safety approval.
