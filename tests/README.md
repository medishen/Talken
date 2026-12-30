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

The CSV currently contains only its header. This is intentional: no product test cases are being invented before P0 implementation establishes runnable test assets. The validator reports the number of requirement IDs that have no test-case mapping. A green structural CI result does not mean that test coverage exists.

Populate rows as test cases are implemented and retain execution evidence. The test strategy remains defined in [SPEC/26](../SPEC/26-testing-strategy-quality-assurance-and-verification-engineering.md).
