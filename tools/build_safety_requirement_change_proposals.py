#!/usr/bin/env python3
"""Build proposed, non-normative safety requirement change proposals.

Rebuild after source or proposal-rubric changes; outputs are committed by CI.

The output keeps canonical requirements untouched. Proposed IDs are local to this
review package and cannot be used as approved specification requirement IDs until
qualified owners approve the wording and formal change control is completed.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from io import StringIO
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_JSON = ROOT / "SPEC" / "safety-requirement-change-proposals.json"
OUTPUT_CSV = ROOT / "tests" / "safety-requirement-change-proposals.csv"

SOURCE_PATHS = {
    "AUD": "SPEC/16-audio-and-acoustic-architecture.md",
    "CAM": "SPEC/17-camera-and-imaging-architecture.md",
    "HW": {
        "default": "SPEC/04-hardware-architecture.md",
        "mechanical": "SPEC/13-mechanical-and-industrial-design-architecture.md",
    },
    "INTG": "SPEC/31-hardware-software-platform-integration-readiness.md",
    "LOC": "SPEC/18-location-and-sensor-architecture.md",
    "PWR": "SPEC/06-power-architecture.md",
    "RAD": "SPEC/15-connectivity-radio-and-rf-architecture.md",
    "REL": "SPEC/28-system-reliability-fault-tolerance-and-recovery-engineering.md",
    "SAFE": "SPEC/32-product-safety-regulatory-and-compliance-readiness.md",
    "SRV": "SPEC/10-system-services-architecture.md",
}

# Proposed child statements only. No proposal ID is a canonical requirement ID.
PROPOSALS: list[dict[str, Any]] = [
    {
        "proposal_id": "PROP-ENERGY-001",
        "package_id": "ENERGY-INDEPENDENT-PROTECTION",
        "title": "Protection independent of host software",
        "source_requirement_refs": ["SAFE-007", "PWR-012", "PWR-018", "INTG-024", "REL-031"],
        "hazard_ids": ["H-BATTERY-MECH-001"],
        "cross_system_hazard_ids": ["XS-H-002"],
        "fault_tree_ids": ["FTA-002"],
        "ccf_hypothesis_ids": ["CCF-001", "CCF-003"],
        "candidate_phase": "P1_CANDIDATE_BOARD_OR_LATER",
        "proposed_text": "The selected cell/pack protection function SHALL remain effective when the host processor, operating system, user space, Power Manager, network, boot path, or recovery environment is unavailable, resetting, stalled, or operating with invalid state.",
        "acceptance_basis": [
            "Selected cell/pack manufacturer safety and operating-limit documentation, exact part and revision.",
            "Selected protection IC, charger, PMIC and power-path component datasheets and the approved board schematic.",
            "The applicable product and battery safety standards identified for the final SKU/market in the controlled standards-applicability register."
        ],
        "acceptance_rule": "For the exact selected configuration, every protection function allocated as independent SHALL be shown to remain within the applicable supplier and approved normative limits during each defined host-unavailable/reset/brownout condition. No required protection function may rely solely on host software or a network service. Numeric limits must be copied from controlled selected-source documents, not invented here.",
        "verification_route": ["Architecture and schematic review", "Component-data and protection-boundary analysis", "Approved electrical bench fault testing with host unavailable/reset states", "Qualified laboratory testing where mandated by the applicable standard"],
        "evidence_artifacts": ["Protection-boundary diagram", "Selected component datasheets and revision manifest", "Schematic/netlist review record", "Fault-condition test procedure and calibrated measurement report", "Deviation and residual-risk review"],
        "open_inputs": ["Cell chemistry and pack topology", "Protection IC/charger/PMIC selection", "Board power-domain and reset design", "Applicable SKU/market and standards editions"],
        "review_roles": ["Battery/power hardware owner", "Product Safety/Risk Authority", "QA", "Independent laboratory where required"],
    },
    {
        "proposal_id": "PROP-ENERGY-002",
        "package_id": "ENERGY-INDEPENDENT-PROTECTION",
        "title": "Allocated abnormal electrical fault coverage",
        "source_requirement_refs": ["SAFE-007", "SAFE-008", "PWR-019", "PWR-025"],
        "hazard_ids": ["H-BATTERY-MECH-001"],
        "cross_system_hazard_ids": ["XS-H-002"],
        "fault_tree_ids": ["FTA-002"],
        "ccf_hypothesis_ids": ["CCF-001", "CCF-003"],
        "candidate_phase": "P1_CANDIDATE_BOARD_OR_LATER",
        "proposed_text": "The battery and charging safety analysis SHALL identify the selected cell/pack's applicable abnormal voltage, charge/discharge current, short-circuit, temperature, polarity, and power-path fault conditions; allocate prevention, detection, interruption, and safe-state behavior to identified hardware or software elements; and identify any condition not covered by the selected protection architecture.",
        "acceptance_basis": [
            "Selected cell/pack datasheet, safety application notes and supplier-approved operating limits.",
            "Selected charger, protection IC, PMIC and power-path datasheets, including fault response and tolerances.",
            "Applicable battery/product safety standards and approved test plans after market/SKU applicability review."
        ],
        "acceptance_rule": "Every fault condition identified as applicable by the approved hazard analysis SHALL have an explicit control allocation and a verification disposition. Test outcomes SHALL satisfy the exact selected supplier limits and applicable normative clauses. Any uncovered or failed condition remains an open hazard and blocks the relevant gate; no generic numerical threshold is introduced by this proposal.",
        "verification_route": ["Failure-mode and protection-coverage analysis", "Datasheet limit review", "Schematic/control-path inspection", "Approved fault-injection and protection-response tests"],
        "evidence_artifacts": ["Fault coverage matrix", "Component limit matrix", "Protection coordination analysis", "Test report with exact component revisions and instrument calibration"],
        "open_inputs": ["Cell/pack chemistry and supplier limits", "Applicable fault set and lab procedures", "Selected protection/charger topology"],
        "review_roles": ["Battery/power hardware owner", "Product Safety/Risk Authority", "QA", "Cell/pack supplier technical contact"],
    },
    {
        "proposal_id": "PROP-ENERGY-003",
        "package_id": "ENERGY-CHARGE-ARBITRATION",
        "title": "Deterministic restrictive-limit arbitration",
        "source_requirement_refs": ["SAFE-008", "PWR-019", "PWR-021"],
        "hazard_ids": ["H-BATTERY-MECH-001", "H-THERMAL-001"],
        "cross_system_hazard_ids": ["XS-H-001", "XS-H-003"],
        "fault_tree_ids": ["FTA-001", "FTA-002"],
        "ccf_hypothesis_ids": ["CCF-001", "CCF-002", "CCF-009"],
        "candidate_phase": "P1_CANDIDATE_BOARD_OR_LATER",
        "proposed_text": "The charging and input-power path SHALL enforce the most restrictive applicable limit among the negotiated source capability, cable and connector rating, charger and PMIC capability, selected cell/pack limits, thermal constraints, and system power allocation. Missing, stale, contradictory, or invalid limit information SHALL NOT cause a higher current or power limit to be selected.",
        "acceptance_basis": [
            "USB-C/USB Power Delivery controller and cable/connector specifications for the selected implementation.",
            "Selected charger/PMIC/power-path datasheets and configuration register definitions.",
            "Selected cell/pack charge and discharge limits and approved thermal operating envelope.",
            "Approved system power budget and hazard-analysis decision record."
        ],
        "acceptance_rule": "For each defined source/cable/charger/cell/thermal/system state, the effective limit SHALL be no greater than the minimum of all applicable valid limits. When an input is invalid, stale, missing or contradictory, the resulting behavior SHALL be the conservative state specified by the approved hazard analysis and SHALL NOT raise the limit. The calculation, input validity rules and physical response must be independently reviewable.",
        "verification_route": ["Limit-precedence and state-table review", "Software/hardware interface analysis", "Bench tests across valid, invalid, stale, missing and contradictory negotiation states", "Measured input and battery current/power report"],
        "evidence_artifacts": ["Limit arbitration table", "Input validity state machine", "PD/charger/pack interface specifications", "Bench test vectors and calibrated measurement report"],
        "open_inputs": ["Selected USB-C/PD controller and cable policy", "Charger/PMIC selection", "Cell/pack limits", "Thermal control interface"],
        "review_roles": ["Power hardware owner", "USB-C/PD integration owner", "Battery supplier contact", "QA/Product Safety"],
    },
    {
        "proposal_id": "PROP-ENERGY-004",
        "package_id": "ENERGY-CHARGE-ARBITRATION",
        "title": "Defined host-offline charging states",
        "source_requirement_refs": ["PWR-012", "PWR-018", "PWR-025", "SAFE-007"],
        "hazard_ids": ["H-BATTERY-MECH-001"],
        "cross_system_hazard_ids": ["XS-H-002"],
        "fault_tree_ids": ["FTA-002"],
        "ccf_hypothesis_ids": ["CCF-001", "CCF-003"],
        "candidate_phase": "P1_CANDIDATE_BOARD_OR_LATER",
        "proposed_text": "The charging safety specification SHALL enumerate supported powered-off, suspend, boot, recovery, operating-system-failure, host-reset, and host-power-loss states and SHALL define the autonomous charging limits, active protection elements, fault response, and observable status for each state.",
        "acceptance_basis": [
            "Selected power-tree and reset/power-domain schematics.",
            "Selected charger/PMIC/protection component behavior and supplier documentation.",
            "Approved system state model and hazard analysis for each supported host state."
        ],
        "acceptance_rule": "Every state declared supported SHALL have a documented and verified power-path/protection behavior. No state may be treated as safe solely because the host is expected to be off. Unsupported states SHALL be explicitly identified and prevented or handled according to the approved product decision.",
        "verification_route": ["State/transition matrix review", "Power-tree and reset analysis", "Controlled bench tests for host-offline, reset and recovery states"],
        "evidence_artifacts": ["Charging state matrix", "Power-tree and reset map", "Per-state verification report", "Known-limitations register"],
        "open_inputs": ["Selected board and power domains", "Supported suspend/recovery behavior", "Charger/PMIC autonomous modes"],
        "review_roles": ["Platform/power owner", "Battery hardware owner", "QA/Product Safety"],
    },
    {
        "proposal_id": "PROP-ENERGY-005",
        "package_id": "ENERGY-MECHANICAL-INTEGRITY",
        "title": "Battery retention and mechanical protection",
        "source_requirement_refs": ["HW-090", "HW-091", "HW-093", "SAFE-008", "SAFE-012"],
        "hazard_ids": ["H-BATTERY-MECH-001"],
        "cross_system_hazard_ids": ["XS-H-009"],
        "fault_tree_ids": [],
        "ccf_hypothesis_ids": ["CCF-006", "CCF-009"],
        "candidate_phase": "P1_CANDIDATE_BOARD_OR_LATER",
        "proposed_text": "The enclosure, battery retention, adhesive, interconnect, and tolerance design SHALL prevent the selected cell/pack from being punctured, crushed, bent, sharply contacted, or compressed beyond limits specified by the cell/pack supplier across the approved manufacturing tolerance, environmental, service, and product-life conditions.",
        "acceptance_basis": [
            "Selected battery/cell supplier mechanical, swelling, compression, bending and clearance requirements.",
            "Approved enclosure CAD, tolerance stack, adhesive/fastener process and assembly specification.",
            "Applicable mechanical, battery and product safety standards selected for the final SKU/market."
        ],
        "acceptance_rule": "The final controlled mechanical design and representative production-intent assembly SHALL meet every applicable supplier-derived clearance and load limit. Tolerance extremes and the defined life/environmental states must be represented in the analysis and verification plan. Values remain TBD until the selected supplier and enclosure are approved.",
        "verification_route": ["Supplier limit review", "CAD/tolerance-stack analysis", "Assembly inspection", "Approved mechanical/environmental testing on production-intent samples"],
        "evidence_artifacts": ["Battery mechanical interface drawing", "Tolerance-stack report", "Supplier limit cross-reference", "Assembly inspection and test records"],
        "open_inputs": ["Cell/pack supplier and exact part", "Enclosure materials/adhesives/fasteners", "Manufacturing tolerance capability", "Applicable market test scope"],
        "review_roles": ["Mechanical design owner", "Battery supplier technical contact", "Manufacturing/quality owner", "Product Safety"],
    },
    {
        "proposal_id": "PROP-ENERGY-006",
        "package_id": "ENERGY-MECHANICAL-INTEGRITY",
        "title": "Battery damage and service re-entry control",
        "source_requirement_refs": ["HW-092", "HW-100", "SAFE-013", "SAFE-034"],
        "hazard_ids": ["H-BATTERY-SERVICE-001", "H-BATTERY-MECH-001"],
        "cross_system_hazard_ids": ["XS-H-009"],
        "fault_tree_ids": [],
        "ccf_hypothesis_ids": ["CCF-006", "CCF-007"],
        "candidate_phase": "P3_PRODUCTION_QUALIFICATION",
        "proposed_text": "Battery removal, replacement, inspection, and enclosure reassembly SHALL use a controlled service procedure that identifies damaged-pack rejection and quarantine criteria, approved replacement-part compatibility, connector and retention checks, required seal/fastener replacement, and post-service safety checks before return to service.",
        "acceptance_basis": [
            "Selected cell/pack supplier handling and damaged-pack criteria.",
            "Approved service manual, replacement-part compatibility matrix and repair process.",
            "Applicable repairability, battery handling, transport and product safety obligations for each launch market."
        ],
        "acceptance_rule": "A serviced unit SHALL NOT return to service unless the required inspection and post-service checks are recorded against the unit, battery part/revision, procedure revision and service outcome. Any condition meeting the approved damage/quarantine rule SHALL prevent re-energization or return to service until disposition through the approved repair path.",
        "verification_route": ["Service procedure and training audit", "Representative repair/reassembly demonstration", "Post-service functional/electrical/ingress checks as applicable"],
        "evidence_artifacts": ["Controlled service procedure", "Compatible battery part list", "Technician training record", "Unit-level service and inspection record"],
        "open_inputs": ["End-user vs professional service model", "Battery replacement policy", "Approved quarantine/transport process", "Final enclosure/seal design"],
        "review_roles": ["Serviceability owner", "Battery safety owner", "Regulatory specialist", "Manufacturing/quality owner"],
    },
    {
        "proposal_id": "PROP-THERMAL-001",
        "package_id": "THERMAL-COMBINED-LOAD",
        "title": "Sourced thermal operating envelope",
        "source_requirement_refs": ["SAFE-008", "SAFE-010", "SAFE-011", "HW-061", "HW-093", "HW-097", "INTG-025"],
        "hazard_ids": ["H-THERMAL-001"],
        "cross_system_hazard_ids": ["XS-H-001"],
        "fault_tree_ids": ["FTA-001"],
        "ccf_hypothesis_ids": ["CCF-001", "CCF-002", "CCF-009"],
        "candidate_phase": "P1_CANDIDATE_BOARD_OR_LATER",
        "proposed_text": "The product thermal design SHALL define a controlled operating envelope for each safety-relevant cell, battery pack, charger, PMIC, SoC, modem/RF, camera/ISP, display, audio power stage, and user-contact surface using the applicable selected-component limits and market requirements.",
        "acceptance_basis": [
            "Selected component and cell/pack supplier operating and temperature limits.",
            "Selected thermal sensor, PMIC, charger, SoC and modem datasheets and derating requirements.",
            "Approved product safety standards and user-contact limits for the final SKU/market, with exact edition and clauses recorded in the standards register."
        ],
        "acceptance_rule": "Each controlled thermal limit SHALL identify its source document, revision, exact component/measurement location, operating mode, tolerance and applicable product configuration. No thermal limit may be accepted solely from a generic platform assumption or an unverified software setting.",
        "verification_route": ["Thermal limit/source matrix review", "Thermal modelling and engineering analysis", "Instrumented prototype measurement", "Qualified laboratory assessment where applicable"],
        "evidence_artifacts": ["Thermal limit matrix", "Component and standards source register", "Thermal model with assumptions", "Instrumented measurement report"],
        "open_inputs": ["Selected SoC/modem/camera/charger/cell", "Thermal sensor topology", "Final enclosure materials and geometry", "Target markets and applicable standards"],
        "review_roles": ["Thermal/power owner", "Mechanical owner", "Battery safety owner", "Product Safety/Risk", "QA"],
    },
    {
        "proposal_id": "PROP-THERMAL-002",
        "package_id": "THERMAL-COMBINED-LOAD",
        "title": "Combined workload and ambient thermal assessment",
        "source_requirement_refs": ["SAFE-010", "HW-061", "HW-093", "INTG-025"],
        "hazard_ids": ["H-THERMAL-001"],
        "cross_system_hazard_ids": ["XS-H-001", "XS-H-003"],
        "fault_tree_ids": ["FTA-001"],
        "ccf_hypothesis_ids": ["CCF-001", "CCF-009"],
        "candidate_phase": "P1_CANDIDATE_BOARD_OR_LATER",
        "proposed_text": "Thermal verification SHALL include the approved concurrent workload combinations of battery charging, cellular transmission, radio coexistence, camera/video capture, CPU/GPU activity, display operation, audio output, and representative background services, across the ambient and enclosure conditions defined by the product use and applicable standards.",
        "acceptance_basis": [
            "Approved product use-case and workload matrix.",
            "Selected component operating limits and controlled thermal envelope from PROP-THERMAL-001.",
            "Applicable standards and supplier test conditions recorded for the final configuration."
        ],
        "acceptance_rule": "Every workload/ambient combination identified as required by the approved use-case and hazard analysis SHALL be executed on the specified representative configuration. Measurements at defined locations SHALL remain within the applicable source limits, and protective actions SHALL operate as specified. The test matrix and worst-case rationale require owner approval.",
        "verification_route": ["Workload and worst-case analysis", "Instrumented physical prototype thermal tests", "Correlation of model predictions and measurements"],
        "evidence_artifacts": ["Combined-load test matrix", "Ambient/environmental test definition", "Calibrated sensor/thermocouple measurement records", "Model-to-test correlation report"],
        "open_inputs": ["Selected hardware and enclosure", "Ambient/use-case profiles", "Cell/charger limits", "Approved workload combinations"],
        "review_roles": ["Thermal owner", "Power owner", "Camera/RF owners", "QA"],
    },
    {
        "proposal_id": "PROP-THERMAL-003",
        "package_id": "THERMAL-CONTROL-INTEGRITY",
        "title": "Thermal sensor integrity and plausibility",
        "source_requirement_refs": ["SAFE-011", "HW-061", "HW-096", "INTG-025"],
        "hazard_ids": ["H-THERMAL-001"],
        "cross_system_hazard_ids": ["XS-H-001"],
        "fault_tree_ids": ["FTA-001"],
        "ccf_hypothesis_ids": ["CCF-002", "CCF-003"],
        "candidate_phase": "P1_CANDIDATE_BOARD_OR_LATER",
        "proposed_text": "Every thermal measurement used by a protective decision SHALL have documented physical location, sensor identity, electrical/reference path, calibration status, sampling/diagnostic behavior, validity criteria, stale-data handling, and response to open-circuit, short-circuit, frozen, implausible, or contradictory readings.",
        "acceptance_basis": [
            "Selected sensor and analogue-front-end datasheets, calibration specifications and board schematic.",
            "Approved thermal fault analysis and thermal control requirements.",
            "Selected component operating limits and measurement uncertainty budget."
        ],
        "acceptance_rule": "Each enumerated invalid/faulted sensor condition SHALL be detected or otherwise safely contained by the allocated protection design. A stale, invalid or implausible reading SHALL NOT be treated as a valid safe temperature. Detection bounds and protective response SHALL be derived from selected sensor/controller specifications and approved hazard analysis.",
        "verification_route": ["Sensor path and calibration review", "Fault-injection tests using approved fixtures", "Stale/frozen/implausible signal tests", "Measurement uncertainty review"],
        "evidence_artifacts": ["Sensor placement/path map", "Calibration and diagnostic requirements", "Fault-injection test report", "Measurement uncertainty and instrument calibration records"],
        "open_inputs": ["Thermal sensor type/count/location", "ADC/reference path", "Calibration process", "Independent hardware trip decision"],
        "review_roles": ["Thermal hardware owner", "Board/EE owner", "Firmware/platform owner", "QA/Product Safety"],
    },
    {
        "proposal_id": "PROP-THERMAL-004",
        "package_id": "THERMAL-CONTROL-INTEGRITY",
        "title": "Thermal protection priority and action definition",
        "source_requirement_refs": ["SAFE-011", "PWR-013", "CAM-018", "HW-061"],
        "hazard_ids": ["H-THERMAL-001"],
        "cross_system_hazard_ids": ["XS-H-001", "XS-H-003"],
        "fault_tree_ids": ["FTA-001"],
        "ccf_hypothesis_ids": ["CCF-001", "CCF-002", "CCF-003"],
        "candidate_phase": "P1_CANDIDATE_BOARD_OR_LATER",
        "proposed_text": "Thermal protective actions SHALL take precedence over user-selected performance, camera-quality, frame-rate, charging-speed, and non-safety power preferences. The selected design SHALL define the ordered protective actions, affected loads, entry/exit conditions, failure behavior, user indication, and recovery authorization for each thermal state.",
        "acceptance_basis": [
            "Approved thermal hazard analysis and thermal operating envelope.",
            "Selected hardware control capabilities and component derating/shutdown specifications.",
            "Approved product behavior and user-warning requirements."
        ],
        "acceptance_rule": "For each defined thermal state and competing user/system request, the implemented policy SHALL select the protective action specified by the approved priority table. Failure of a required control or sensor SHALL enter the fault response assigned by the hazard analysis. Recovery SHALL not violate the sourced operating envelope or cause uncontrolled repeated cycling.",
        "verification_route": ["Priority/state-machine review", "Software-policy and hardware-control integration tests", "Thermal state transition and fault-injection tests"],
        "evidence_artifacts": ["Thermal priority table", "State/transition and recovery specification", "Fault response allocation", "Integration test report"],
        "open_inputs": ["Thermal state model", "Available hardware throttling/charge inhibition controls", "User warning/UX policy", "Selected component limits"],
        "review_roles": ["Thermal/power owner", "Platform/Power Manager owner", "Camera owner", "Product Safety/Risk", "QA"],
    },
    {
        "proposal_id": "PROP-THERMAL-005",
        "package_id": "THERMAL-CONTROL-INTEGRITY",
        "title": "Fault response for loss of thermal control",
        "source_requirement_refs": ["SAFE-011", "PWR-013", "REL-031", "INTG-025"],
        "hazard_ids": ["H-THERMAL-001"],
        "cross_system_hazard_ids": ["XS-H-001"],
        "fault_tree_ids": ["FTA-001"],
        "ccf_hypothesis_ids": ["CCF-001", "CCF-002", "CCF-003"],
        "candidate_phase": "P1_CANDIDATE_BOARD_OR_LATER",
        "proposed_text": "The thermal safety analysis SHALL identify failures of each required sensor, power rail, control interface, driver, policy service, and actuator, and SHALL specify a safe response that does not assume the failed element can execute its own protective action.",
        "acceptance_basis": [
            "Thermal and power failure-mode analysis.",
            "Selected PMIC/charger/SoC/modem/camera thermal protection capabilities and failure specifications.",
            "Approved safety architecture and independence analysis."
        ],
        "acceptance_rule": "Each identified single failure and relevant common-cause condition SHALL have a documented response allocation. Where the required response depends on a software or powered element, the analysis SHALL identify how loss of that element is contained. Any unmitigated safety-significant failure remains open and blocks the relevant gate.",
        "verification_route": ["Failure-mode and dependency analysis", "Power/reset independence review", "Approved fault-injection and degraded-mode tests"],
        "evidence_artifacts": ["Thermal failure response matrix", "Power/control dependency graph", "Fault injection report", "Open-hazard and residual-risk record"],
        "open_inputs": ["Selected thermal control architecture", "Power/reset dependencies", "Independent cutoff decisions"],
        "review_roles": ["Thermal owner", "EE/power owner", "Reliability owner", "Product Safety/Risk", "QA"],
    },
    {
        "proposal_id": "PROP-THERMAL-006",
        "package_id": "THERMAL-MECHANICAL-INTEGRATION",
        "title": "Thermal paths and enclosure measurement locations",
        "source_requirement_refs": ["HW-061", "HW-096", "HW-097", "HW-093", "INTG-025"],
        "hazard_ids": ["H-THERMAL-001", "H-BATTERY-MECH-001"],
        "cross_system_hazard_ids": ["XS-H-001", "XS-H-009"],
        "fault_tree_ids": ["FTA-001"],
        "ccf_hypothesis_ids": ["CCF-006", "CCF-009"],
        "candidate_phase": "P1_CANDIDATE_BOARD_OR_LATER",
        "proposed_text": "The thermal design SHALL document heat sources, conduction paths, interfaces, thermal isolation, battery proximity, and user-contact measurement locations in the final controlled enclosure revision, including assembly and service-induced changes that can alter these paths.",
        "acceptance_basis": [
            "Final-intent mechanical CAD, materials, interface and tolerance documentation.",
            "Selected component temperature limits and battery supplier thermal constraints.",
            "Approved test-location and thermal model methodology."
        ],
        "acceptance_rule": "The controlled thermal model and measurement plan SHALL identify each safety-relevant source and location and explain the relationship to the selected component limits. Any mechanical/material/repair change affecting the path SHALL trigger impact review and targeted re-verification before affected configuration acceptance.",
        "verification_route": ["CAD/interface review", "Thermal model review", "Instrumented enclosure measurements", "Change-impact and repair requalification review"],
        "evidence_artifacts": ["Thermal path map", "Controlled CAD/BOM revisions", "Measurement location drawing", "Change impact/requalification records"],
        "open_inputs": ["Final enclosure stack-up and materials", "Component placement", "Adhesives/seals", "Repair/reassembly policy"],
        "review_roles": ["Mechanical owner", "Thermal owner", "Battery safety owner", "Manufacturing/quality"],
    },
    {
        "proposal_id": "PROP-EMERG-AUDIO-001",
        "package_id": "EMERGENCY-CALL-AUDIO",
        "title": "Two-way emergency-call audio service criterion",
        "source_requirement_refs": ["AUD-025", "INTG-017", "INTG-020", "SRV-030"],
        "hazard_ids": ["H-EMERGENCY-AUDIO-001"],
        "cross_system_hazard_ids": ["XS-H-005"],
        "fault_tree_ids": ["FTA-003"],
        "ccf_hypothesis_ids": ["CCF-003", "CCF-004", "CCF-009"],
        "candidate_phase": "P1_CANDIDATE_BOARD_OR_LATER",
        "proposed_text": "For every declared supported launch-market/operator configuration, an emergency call that is reported as connected SHALL provide a verified two-way audio path between the user and the emergency-service endpoint through the selected modem, host interface, audio policy, codec, transducers, and acoustic enclosure.",
        "acceptance_basis": [
            "Applicable emergency-call service and interoperability requirements for each selected market/operator.",
            "Selected modem supplier emergency-call capability statement and modem/host interface specification.",
            "Selected audio codec, amplifier, microphone, receiver, speaker and acoustic path specifications.",
            "Approved test-lab/operator procedures and any required standardized intelligibility or acoustic measurement method."
        ],
        "acceptance_rule": "For each declared market/operator and supported hardware/firmware combination, the approved end-to-end test SHALL demonstrate that the caller can transmit and receive audio under the operator/lab-defined acceptance method. No universal intelligibility number is introduced here; the metric, test fixture, call path and threshold must come from the applicable operator, standard or approved product requirement. A connected call without usable two-way audio is a failure.",
        "verification_route": ["Modem/audio architecture review", "End-to-end integration testing with approved test facility/operator", "Measured acoustic/intelligibility verification using the applicable approved method"],
        "evidence_artifacts": ["Market/operator capability matrix", "Modem and audio configuration manifest", "Approved test authorization/procedure", "Two-way audio test report", "Failure/fallback report"],
        "open_inputs": ["Launch markets and operators", "Modem/firmware selection", "Audio component selection", "Emergency-call test authority and approved test environment"],
        "review_roles": ["Telephony owner", "Audio owner", "Operator integration owner", "Product Safety/Risk", "QA"],
    },
    {
        "proposal_id": "PROP-EMERG-AUDIO-002",
        "package_id": "EMERGENCY-CALL-AUDIO",
        "title": "Continuity across system state transitions",
        "source_requirement_refs": ["AUD-025", "INTG-017", "INTG-020", "SRV-030"],
        "hazard_ids": ["H-EMERGENCY-AUDIO-001"],
        "cross_system_hazard_ids": ["XS-H-004", "XS-H-005"],
        "fault_tree_ids": ["FTA-003"],
        "ccf_hypothesis_ids": ["CCF-001", "CCF-003", "CCF-004"],
        "candidate_phase": "P1_CANDIDATE_BOARD_OR_LATER",
        "proposed_text": "The emergency-call audio path SHALL be verified across all supported call establishment, route selection, route change, suspend/resume, low-battery, thermal-degradation, modem reset/recovery, and audio-service restart states, with each unsupported or prohibited transition explicitly specified.",
        "acceptance_basis": [
            "Approved emergency-call state machine and market/operator requirements.",
            "Selected modem, audio service, codec and power-state interface contracts.",
            "Approved safety/thermal priority policy."
        ],
        "acceptance_rule": "Every supported transition in the approved state matrix SHALL preserve the two-way audio criterion or enter a documented, truthful failure/fallback state. No unsupported transition may silently leave a call presented as usable when the audio path is unavailable.",
        "verification_route": ["State-transition and dependency analysis", "Integration testing across supported system states", "Controlled service-restart and modem-recovery fault tests"],
        "evidence_artifacts": ["Emergency-call/audio state matrix", "Interface and power-state contracts", "Transition/fault test report", "Known unsupported states"],
        "open_inputs": ["Supported suspend behavior during call", "Modem reset behavior", "Thermal/low-energy policy", "Audio route inventory"],
        "review_roles": ["Telephony owner", "Audio owner", "Power Manager owner", "QA/Product Safety"],
    },
    {
        "proposal_id": "PROP-EMERG-AUDIO-003",
        "package_id": "EMERGENCY-CALL-AUDIO",
        "title": "Validated emergency audio fallback",
        "source_requirement_refs": ["AUD-025", "INTG-020", "SRV-030"],
        "hazard_ids": ["H-EMERGENCY-AUDIO-001"],
        "cross_system_hazard_ids": ["XS-H-005"],
        "fault_tree_ids": ["FTA-003"],
        "ccf_hypothesis_ids": ["CCF-003", "CCF-004"],
        "candidate_phase": "P1_CANDIDATE_BOARD_OR_LATER",
        "proposed_text": "Where the selected hardware provides an alternate local emergency-call audio route, the product SHALL define the conditions that trigger that route, the route's supported endpoints and limitations, and the behavior when both primary and alternate routes are unavailable.",
        "acceptance_basis": [
            "Selected modem/audio codec/amplifier/transducer capability documents.",
            "Approved emergency-call architecture and market/operator test expectations.",
            "Selected acoustic path and electrical safety limits."
        ],
        "acceptance_rule": "A fallback may be described as supported only after the same applicable two-way audio criterion is demonstrated on the exact fallback configuration. The system SHALL NOT claim or assume a fallback that has not been validated. If no fallback is supported, the limitation and user-visible failure behavior must be explicitly reviewed.",
        "verification_route": ["Alternate-path schematic and interface review", "End-to-end testing with approved test facility/operator", "Fault injection of the primary path"],
        "evidence_artifacts": ["Fallback architecture record", "Route trigger/limitation table", "Primary-path failure test report", "Fallback two-way audio report"],
        "open_inputs": ["Selected hardware routes", "Modem/codec capabilities", "Market/operator test process"],
        "review_roles": ["Audio owner", "Telephony owner", "Product Safety/Risk", "QA"],
    },
    {
        "proposal_id": "PROP-EMERG-AUDIO-004",
        "package_id": "EMERGENCY-CALL-AUDIO",
        "title": "Emergency audio protected from non-safety power policy",
        "source_requirement_refs": ["AUD-025", "INTG-020", "SRV-030"],
        "hazard_ids": ["H-EMERGENCY-AUDIO-001"],
        "cross_system_hazard_ids": ["XS-H-004", "XS-H-005"],
        "fault_tree_ids": ["FTA-003"],
        "ccf_hypothesis_ids": ["CCF-001", "CCF-003"],
        "candidate_phase": "P1_CANDIDATE_BOARD_OR_LATER",
        "proposed_text": "Ordinary media, background-service, and non-safety power-saving policies SHALL NOT silently disable or degrade a validated emergency-call audio path. Any thermal or electrical protective action that can affect the path SHALL follow the approved safety priority and emergency-call behavior specification.",
        "acceptance_basis": [
            "Approved power/audio policy priority table.",
            "Selected codec/amplifier/transducer and modem operating constraints.",
            "Approved thermal and electrical safety envelope."
        ],
        "acceptance_rule": "Conflicting non-safety requests SHALL be denied, deferred or limited according to the approved priority table while the emergency-call path remains within its validated operating envelope. If a higher-priority thermal/electrical protection action necessarily degrades the path, the failure mode, truthful indication and available fallback SHALL be specified and verified.",
        "verification_route": ["Power/audio policy conflict review", "Concurrent workload integration tests", "Thermal/electrical fault and degraded-mode tests"],
        "evidence_artifacts": ["Priority matrix", "Policy conflict test cases (planned only)", "Emergency path degradation/fallback report"],
        "open_inputs": ["Thermal and electrical protection architecture", "Power Manager/audio policy API", "Emergency-call behavior specification"],
        "review_roles": ["Power Manager owner", "Audio owner", "Telephony owner", "Product Safety/Risk", "QA"],
    },
    {
        "proposal_id": "PROP-EMERG-AUDIO-005",
        "package_id": "EMERGENCY-CALL-AUDIO",
        "title": "Controlled emergency audio verification authorization",
        "source_requirement_refs": ["AUD-025", "INTG-017", "INTG-020"],
        "hazard_ids": ["H-EMERGENCY-AUDIO-001"],
        "cross_system_hazard_ids": ["XS-H-005"],
        "fault_tree_ids": ["FTA-003"],
        "ccf_hypothesis_ids": ["CCF-004"],
        "candidate_phase": "P1_CANDIDATE_BOARD_OR_LATER",
        "proposed_text": "Emergency-call audio verification SHALL use test numbers, test networks, shielded or otherwise approved facilities, and operator/laboratory procedures authorized for the declared scope; unapproved live emergency calls SHALL NOT be used as a development test method.",
        "acceptance_basis": [
            "Operator and laboratory test authorization for each target market.",
            "Applicable emergency-service interoperability test procedures.",
            "Project test safety and release-control procedure."
        ],
        "acceptance_rule": "Each executed emergency-call test SHALL have prior authorization, an identified test endpoint/network, test configuration and responsible operator/lab. A test lacking authorization or traceable evidence is not an accepted verification result.",
        "verification_route": ["Test plan/authorization inspection", "Laboratory/operator audit", "Review of test records"],
        "evidence_artifacts": ["Approved test authorization", "Test-network/number details under controlled handling", "Test procedure revision", "Signed report and configuration identity"],
        "open_inputs": ["Market/operator authorization route", "Qualified lab selection", "Test network/test number availability"],
        "review_roles": ["Operator integration owner", "QA test lead", "Product Safety/Risk"],
    },
    {
        "proposal_id": "PROP-EMERG-LOC-001",
        "package_id": "EMERGENCY-CALLER-LOCATION",
        "title": "Trusted emergency-location path",
        "source_requirement_refs": ["LOC-013", "LOC-014", "RAD-023", "SRV-040"],
        "hazard_ids": ["H-EMERGENCY-LOCATION-001"],
        "cross_system_hazard_ids": ["XS-H-006"],
        "fault_tree_ids": ["FTA-004"],
        "ccf_hypothesis_ids": ["CCF-003", "CCF-004"],
        "candidate_phase": "P1_CANDIDATE_BOARD_OR_LATER",
        "proposed_text": "Emergency caller-location delivery SHALL use an authenticated system-owned Telephony/Location path that is independent of ordinary application permission grants and application lifecycle, and whose authority, data provenance, failure behavior and permitted disclosure are explicitly defined for each supported market/operator configuration.",
        "acceptance_basis": [
            "LOC-013 and the approved Telephony/Location service interface contracts.",
            "Applicable emergency caller-location law, regulator guidance and operator requirements for each target market.",
            "Selected modem/location provider capability and security documentation."
        ],
        "acceptance_rule": "For every declared market/operator configuration, the selected emergency-location path SHALL be shown to operate under the applicable authorized system flow without requiring ordinary app permission/lifecycle. Access and disclosure SHALL match the applicable market/operator requirements and the approved security/privacy boundary.",
        "verification_route": ["Trust-boundary and API review", "Telephony/Location integration tests", "BFU/AFU, permission and service-lifecycle tests as applicable", "Approved operator/lab interoperability testing"],
        "evidence_artifacts": ["Emergency-location data-flow and trust-boundary diagram", "Market/operator behavior matrix", "API authorization and lifecycle test report", "Privacy/security review"],
        "open_inputs": ["Selected markets and operators", "Modem and location-provider path", "Applicable BFU/AFU product behavior", "Emergency location delivery protocol"],
        "review_roles": ["Telephony owner", "Location owner", "Security/privacy owner", "Regulatory/operator integration", "QA"],
    },
    {
        "proposal_id": "PROP-EMERG-LOC-002",
        "package_id": "EMERGENCY-CALLER-LOCATION",
        "title": "Emergency-location provenance and freshness",
        "source_requirement_refs": ["LOC-002", "LOC-004", "LOC-013", "SRV-042", "SRV-044"],
        "hazard_ids": ["H-EMERGENCY-LOCATION-001"],
        "cross_system_hazard_ids": ["XS-H-006"],
        "fault_tree_ids": ["FTA-004"],
        "ccf_hypothesis_ids": ["CCF-002", "CCF-003"],
        "candidate_phase": "P1_CANDIDATE_BOARD_OR_LATER",
        "proposed_text": "Every emergency-location result SHALL retain its source/provider, generation time and age, validity state, coordinate reference, and accuracy/uncertainty metadata to the extent required and supported by the selected method; stale, invalid, approximate, or unavailable results SHALL remain distinguishable throughout the Telephony/Location handoff.",
        "acceptance_basis": [
            "Canonical result metadata requirements LOC-002, LOC-004, SRV-042 and SRV-044.",
            "Selected GNSS, modem-assisted and network-derived location provider interface specifications.",
            "Market/operator emergency-location metadata and accuracy/availability requirements."
        ],
        "acceptance_rule": "The receiving service and test observer SHALL be able to distinguish fresh, stale, invalid, approximate and unavailable results and identify their source and uncertainty metadata. A stale or degraded result SHALL NOT be represented as a fresh precise fix. Numeric freshness/accuracy acceptance limits must come from the applicable market/operator or approved product requirement.",
        "verification_route": ["API/schema inspection", "Timestamp and state-transition tests", "Provider substitution/stale-data tests", "Operator/laboratory interoperability testing"],
        "evidence_artifacts": ["Location data contract", "Metadata state matrix", "Stale/invalid/provider-failure test report", "Operator acceptance evidence"],
        "open_inputs": ["Selected provider and modem interfaces", "Clock/timebase integrity", "Market-specific accuracy and freshness criteria"],
        "review_roles": ["Location owner", "Telephony owner", "Operator integration owner", "QA"],
    },
    {
        "proposal_id": "PROP-EMERG-LOC-003",
        "package_id": "EMERGENCY-CALLER-LOCATION",
        "title": "Provider fallback and degraded-state honesty",
        "source_requirement_refs": ["LOC-013", "LOC-014", "SRV-040", "SRV-044", "RAD-023"],
        "hazard_ids": ["H-EMERGENCY-LOCATION-001"],
        "cross_system_hazard_ids": ["XS-H-006"],
        "fault_tree_ids": ["FTA-004"],
        "ccf_hypothesis_ids": ["CCF-002", "CCF-003", "CCF-004"],
        "candidate_phase": "P1_CANDIDATE_BOARD_OR_LATER",
        "proposed_text": "The emergency-location provider arbitration SHALL define source precedence, fallback eligibility, stale-data rejection, uncertainty propagation, and unavailable/degraded outcomes. A provider fallback SHALL update provenance and quality metadata and SHALL NOT imply precision or freshness greater than the selected method supports.",
        "acceptance_basis": [
            "Selected location-provider interface and documented accuracy/availability characteristics.",
            "LOC-004 and SRV-044 source/quality semantics.",
            "Applicable emergency-location requirements for each market/operator."
        ],
        "acceptance_rule": "For each defined provider failure and fallback transition, the output SHALL identify the selected source and quality state and preserve the applicable uncertainty. Stale data must be rejected or explicitly marked stale according to the approved operator/data contract. No fallback is credited until tested in the selected integration.",
        "verification_route": ["Provider arbitration/state-machine review", "Provider loss and stale-data fault injection", "Source/quality metadata verification"],
        "evidence_artifacts": ["Provider precedence table", "Fallback state machine", "Failure-injection test report", "Source/uncertainty audit"],
        "open_inputs": ["Selected GNSS and network providers", "Fallback services and contracts", "Market/operator data acceptance requirements"],
        "review_roles": ["Location owner", "Telephony owner", "Security/privacy owner", "QA"],
    },
    {
        "proposal_id": "PROP-EMERG-LOC-004",
        "package_id": "EMERGENCY-CALLER-LOCATION",
        "title": "Per-market/operator emergency-location qualification",
        "source_requirement_refs": ["LOC-014", "RAD-023", "INTG-022", "INTG-017"],
        "hazard_ids": ["H-EMERGENCY-LOCATION-001"],
        "cross_system_hazard_ids": ["XS-H-006", "XS-H-007"],
        "fault_tree_ids": ["FTA-004", "FTA-005"],
        "ccf_hypothesis_ids": ["CCF-004", "CCF-005", "CCF-007"],
        "candidate_phase": "P3_PRODUCTION_QUALIFICATION",
        "proposed_text": "Emergency caller-location SHALL be qualified separately for every supported launch-market/operator/radio-SKU configuration against the applicable authority and operator requirements, including supported location methods, accuracy/uncertainty, availability, latency, fallback, handset/firmware identity, and test procedure.",
        "acceptance_basis": [
            "Current consolidated law, regulator guidance and emergency-service specifications applicable to the declared market and date.",
            "Operator acceptance documents and approved interoperability test procedures.",
            "Exact modem, radio firmware, GNSS/provider, antenna and product SKU configuration."
        ],
        "acceptance_rule": "A market/operator configuration SHALL remain unsupported until the required operator/regulatory evidence is complete and approved for the exact hardware/firmware/SKU. Acceptance thresholds and sampling conditions SHALL be transcribed from the applicable authority/operator sources into the controlled market test plan; no cross-market universal value is presumed.",
        "verification_route": ["Market applicability/legal review", "Operator/laboratory interoperability test", "Configuration and evidence audit"],
        "evidence_artifacts": ["Market/operator applicability matrix", "Applicable-source and edition register", "Exact configuration manifest", "Approved operator test report", "Market enablement decision"],
        "open_inputs": ["Launch markets/operators", "Radio SKU and firmware", "Location provider stack", "Regulatory applicability dates and evidence authority"],
        "review_roles": ["Regulatory specialist", "Operator integration owner", "Telephony/location owners", "Product Safety/Risk", "QA"],
    },
]

def git_blob_sha(text: str) -> str:
    raw = text.encode("utf-8")
    payload = b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw
    return hashlib.sha1(payload).hexdigest()


def source_path_for(requirement_id: str) -> str:
    prefix = requirement_id.split("-", 1)[0]
    if prefix == "HW" and requirement_id in {"HW-090", "HW-091", "HW-092", "HW-093", "HW-096", "HW-097"}:
        return SOURCE_PATHS["HW"]["mechanical"]
    source = SOURCE_PATHS[prefix]
    return source if isinstance(source, str) else source["default"]


def extract_requirement(requirement_id: str, source_path: str, text: str) -> tuple[int, str]:
    lines = text.splitlines()
    for number, line in enumerate(lines, start=1):
        if line.strip().startswith(f"- **{requirement_id}**") or line.strip().startswith(f"- **{requirement_id}:**"):
            return number, line.strip()
        if line.strip().startswith(f"| {requirement_id} |"):
            return number, line.strip()
    raise ValueError(f"Cannot locate canonical source definition: {requirement_id} ({source_path})")


def validate_proposals(proposals: list[dict[str, Any]], source_files: dict[str, str]) -> None:
    proposal_ids = [item["proposal_id"] for item in proposals]
    if len(proposal_ids) != len(set(proposal_ids)):
        raise ValueError("Duplicate proposal IDs.")
    if any(not item.startswith("PROP-") for item in proposal_ids):
        raise ValueError("Proposal IDs must be clearly separated from canonical requirement IDs.")
    for item in proposals:
        if not item["source_requirement_refs"]:
            raise ValueError(f"No parent requirement for {item['proposal_id']}")
        if not item["acceptance_basis"] or not item["acceptance_rule"] or not item["verification_route"]:
            raise ValueError(f"Incomplete verification basis for {item['proposal_id']}")
        if not item["evidence_artifacts"] or not item["open_inputs"] or not item["review_roles"]:
            raise ValueError(f"Incomplete review/evidence information for {item['proposal_id']}")
        for ref in item["source_requirement_refs"]:
            source_path = source_path_for(ref)
            if source_path not in source_files:
                raise ValueError(f"Source file missing for {ref}: {source_path}")
            extract_requirement(ref, source_path, source_files[source_path])
        for key in ("hazard_ids", "cross_system_hazard_ids", "fault_tree_ids", "ccf_hypothesis_ids"):
            if not isinstance(item[key], list):
                raise ValueError(f"{key} must be a list")


def build_register() -> dict[str, Any]:
    source_ids = sorted({ref for item in PROPOSALS for ref in item["source_requirement_refs"]})
    source_paths = sorted({source_path_for(ref) for ref in source_ids})
    source_files = {path: (ROOT / path).read_text(encoding="utf-8") for path in source_paths}
    source_shas = {path: git_blob_sha(text) for path, text in source_files.items()}
    for item in PROPOSALS:
        refs = []
        for ref in item["source_requirement_refs"]:
            path = source_path_for(ref)
            line, definition = extract_requirement(ref, path, source_files[path])
            refs.append({
                "requirement_id": ref,
                "source_path": path,
                "source_line": line,
                "source_blob_sha": source_shas[path],
                "source_definition": definition,
            })
        item["source_definitions"] = refs
        item["proposal_state"] = "DRAFT_PROPOSAL_NOT_APPROVED"
        item["canonical_requirement_created"] = False
        item["implementation_state"] = "NOT_IMPLEMENTED"
        item["verification_state"] = "NOT_VERIFIED"
        item["acceptance_criteria_state"] = "SOURCE_DEPENDENT_NOT_BASELINED"
        item["review_disposition"] = "REQUIRES_SUBSYSTEM_QA_PRODUCT_SAFETY_REVIEW"

    validate_proposals(PROPOSALS, source_files)
    packages: dict[str, dict[str, Any]] = {}
    for item in PROPOSALS:
        package = packages.setdefault(item["package_id"], {
            "package_id": item["package_id"],
            "proposal_ids": [],
            "source_requirement_refs": [],
            "hazard_ids": [],
            "cross_system_hazard_ids": [],
            "fault_tree_ids": [],
            "ccf_hypothesis_ids": [],
            "candidate_phases": [],
        })
        package["proposal_ids"].append(item["proposal_id"])
        for key in ("source_requirement_refs", "hazard_ids", "cross_system_hazard_ids", "fault_tree_ids", "ccf_hypothesis_ids", "candidate_phase"):
            target = "candidate_phases" if key == "candidate_phase" else key
            value = item[key]
            if isinstance(value, list):
                package[target].extend(value)
            else:
                package[target].append(value)
    for package in packages.values():
        for key in ("source_requirement_refs", "hazard_ids", "cross_system_hazard_ids", "fault_tree_ids", "ccf_hypothesis_ids", "candidate_phases"):
            package[key] = sorted(set(package[key]))

    return {
        "schema_version": 1,
        "status": "PROPOSED_CHANGE_PACKAGE_NOT_APPROVED",
        "prepared_on": "2026-12-31",
        "purpose": "Prepare reviewable child-requirement wording and configuration-bound acceptance/verification bases for priority safety hazards without changing canonical normative specifications.",
        "counts": {
            "proposal_packages": len(packages),
            "proposed_child_requirements": len(PROPOSALS),
            "unique_parent_requirement_ids": len(source_ids),
            "source_requirement_reference_pairs": sum(len(item["source_requirement_refs"]) for item in PROPOSALS),
            "hazard_scenarios": len({value for item in PROPOSALS for value in item["hazard_ids"]}),
            "cross_system_hazard_scenarios": len({value for item in PROPOSALS for value in item["cross_system_hazard_ids"]}),
            "fault_trees": len({value for item in PROPOSALS for value in item["fault_tree_ids"]}),
        },
        "methodology": {
            "selection": "Priority independent battery/charging protection, thermal combined-load/control integrity, emergency-call audio, and emergency caller-location.",
            "proposal_ids": "PROP-* IDs are temporary proposal-local identifiers, not canonical requirement IDs.",
            "source_traceability": "Each parent definition is copied verbatim from the canonical SPEC file and carries its current source path, line number and Git blob SHA.",
            "acceptance_criteria": "Acceptance rules are testable templates whose actual limits must be sourced from the final selected supplier/component documents, applicable current standards, and market/operator requirements. No numeric limits are introduced here.",
            "verification": "Only proposed routes and evidence artifacts are described. No test cases are registered or executed and no evidence is credited.",
            "review": "All child wording and package boundaries require subsystem owner, QA and Product Safety/Risk review before normative adoption.",
        },
        "packages": sorted(packages.values(), key=lambda item: item["package_id"]),
        "proposals": PROPOSALS,
        "decision_boundary": {
            "g0": "BLOCKED",
            "adr_0031": "PROPOSED",
            "p0": "NOT_STARTED",
            "canonical_spec_requirements_changed": False,
            "proposal_ids_added_to_normative_spec": False,
            "acceptance_numeric_thresholds_invented": False,
            "test_case_ids_created": False,
            "tests_executed": False,
            "product_implementation_or_verification_claimed": False,
            "residual_risk_accepted": False,
            "safety_or_regulatory_approval_claimed": False,
        },
        "required_decisions": [
            "Review each proposal against the original requirement, hazard/FTA/CCF paths and existing service/hardware architecture.",
            "Select the exact cell/pack, charger/PMIC, SoC/modem, audio and location configurations, plus final enclosure and launch markets/operators.",
            "Bind each acceptance rule to exact selected supplier document revisions and current normative source editions/clauses in the controlled standards register.",
            "Approve or reject each child clause, assign controlled canonical IDs through normal change control, and retain traceability to every parent requirement.",
            "After G0 and the applicable phase gate, register detailed verification cases and approved laboratory/operator test procedures.",
        ],
    }


def render_csv(document: dict[str, Any]) -> str:
    fields = [
        "proposal_id", "package_id", "title", "source_requirement_refs",
        "hazard_ids", "cross_system_hazard_ids", "fault_tree_ids", "ccf_hypothesis_ids",
        "candidate_phase", "proposed_text", "acceptance_basis", "acceptance_rule",
        "verification_route", "evidence_artifacts", "open_inputs", "review_roles",
        "proposal_state", "canonical_requirement_created", "implementation_state",
        "verification_state", "acceptance_criteria_state", "review_disposition",
    ]
    stream = StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    for item in document["proposals"]:
        writer.writerow({
            field: ";".join(value) if isinstance(value := item.get(field, ""), list) else value
            for field in fields
        })
    return stream.getvalue()


def validate_document(document: dict[str, Any], csv_text: str) -> None:
    proposals = document["proposals"]
    if document["decision_boundary"] != {
        "g0": "BLOCKED",
        "adr_0031": "PROPOSED",
        "p0": "NOT_STARTED",
        "canonical_spec_requirements_changed": False,
        "proposal_ids_added_to_normative_spec": False,
        "acceptance_numeric_thresholds_invented": False,
        "test_case_ids_created": False,
        "tests_executed": False,
        "product_implementation_or_verification_claimed": False,
        "residual_risk_accepted": False,
        "safety_or_regulatory_approval_claimed": False,
    }:
        raise ValueError("Evidence/gate boundary changed.")
    if len({item["proposal_id"] for item in proposals}) != len(proposals):
        raise ValueError("Duplicate proposal ID.")
    for item in proposals:
        if item["proposal_state"] != "DRAFT_PROPOSAL_NOT_APPROVED":
            raise ValueError(f"Proposal promoted without approval: {item['proposal_id']}")
        if item["canonical_requirement_created"] or item["implementation_state"] != "NOT_IMPLEMENTED":
            raise ValueError(f"Proposal falsely promoted: {item['proposal_id']}")
        if item["verification_state"] != "NOT_VERIFIED" or item["acceptance_criteria_state"] != "SOURCE_DEPENDENT_NOT_BASELINED":
            raise ValueError(f"Verification/criteria overstated: {item['proposal_id']}")
        if not item["source_definitions"]:
            raise ValueError(f"Missing source traceability: {item['proposal_id']}")
    rows = list(csv.DictReader(StringIO(csv_text)))
    if len(rows) != len(proposals):
        raise ValueError("CSV proposal count mismatch.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="check generated outputs without writing")
    args = parser.parse_args()
    document = build_register()
    csv_text = render_csv(document)
    validate_document(document, csv_text)
    json_text = json.dumps(document, ensure_ascii=False, indent=2) + "\n"
    if args.check:
        if OUTPUT_JSON.read_text(encoding="utf-8") != json_text:
            raise SystemExit("Proposal JSON is stale.")
        if OUTPUT_CSV.read_text(encoding="utf-8") != csv_text:
            raise SystemExit("Proposal CSV is stale.")
    else:
        OUTPUT_JSON.write_text(json_text, encoding="utf-8", newline="")
        OUTPUT_CSV.write_text(csv_text, encoding="utf-8", newline="")
    print(f"Validated {document['counts']['proposed_child_requirements']} draft proposals.")


if __name__ == "__main__":
    main()
