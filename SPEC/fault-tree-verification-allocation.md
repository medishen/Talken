# TALKEN Fault Tree Verification Allocation

**Status:** Proposed allocation; not executed, approved or risk-accepted.  
**Source:** [common-cause-and-fault-tree-register.json](common-cause-and-fault-tree-register.json)  
**Machine-readable register:** [fault-tree-verification-allocation.json](fault-tree-verification-allocation.json)

## Coverage

- **7** fault trees
- **57** uniquely allocated nodes
- **38** basic events
- **12** intermediate events
- **7** top events

Every source node has one allocation. Basic events receive an owning-interface fault-injection or negative-configuration test. Intermediate and top events receive gate/combination and integrated-scenario verification. The JSON is authoritative for node-level methods, pass criteria, fixtures, evidence and requirement references.

## Allocation summary

| Tree | Scenario | Nodes | Phase |
|---|---|---:|---|
| FTA-001 | Integrated device continues operation beyond its approved thermal envelope | 10 | P1_CANDIDATE_BOARD_OR_LATER |
| FTA-002 | Battery is charged outside the selected cell/pack permitted envelope while the host OS is unavailable | 9 | P1_CANDIDATE_BOARD_OR_LATER |
| FTA-003 | Emergency call appears connected but reliable two-way audio is unavailable | 7 | P1_CANDIDATE_BOARD_OR_LATER |
| FTA-004 | Required emergency caller-location is unavailable, wrong or stale | 7 | P1_CANDIDATE_BOARD_OR_LATER |
| FTA-005 | Radio transmits using a configuration not authorized for the exact SKU and market | 8 | P3_PRODUCTION_QUALIFICATION |
| FTA-006 | Update or rollback activates a mixed safety-critical software/firmware configuration | 8 | P1_CANDIDATE_BOARD_OR_LATER |
| FTA-007 | A shipped unit's actual safety-relevant configuration differs from its qualification evidence | 8 | P3_PRODUCTION_QUALIFICATION |

## Evidence rules

1. QEMU/emulator results are labelled simulated/emulated; they do not prove physical battery, thermal, RF, audio, GNSS or board behavior.
2. Candidate-board evidence records exact board/BOM/firmware identity, approved fixture, calibration, procedure revision and raw results.
3. Production qualification binds evidence to the exact serialized SKU/market configuration and approved laboratory/manufacturing records.
4. PASS requires raw evidence, exact configuration, procedure revision, result, independent review and requirement trace.
5. Safety-related fault injection requires approved fixtures and procedures. No live emergency calls, uncontrolled battery tests or unauthorized RF transmission.

## Ownership

Subsystem owner roles and an independent reviewer role are allocated per node. **Named owners and reviewers remain OPEN** and must be assigned by project governance.

## Execution and approval state

All allocations are **NOT_STARTED**. No tree is considered verified, complete, safe or accepted. Gate logic, completeness, common-cause independence and risk acceptability remain subject to formal safety review.

## Open prerequisites

- Freeze candidate board, battery/pack, PMIC, modem, RF, audio, GNSS, storage and manufacturing configurations.
- Approve numeric limits and tolerances from product requirements and supplier specifications.
- Assign named owners, independent reviewers, fixtures and laboratory/operator approvals.
- Execute phase-appropriate tests and attach evidence to each node and requirement.
