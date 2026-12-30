from __future__ import annotations

import csv
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from build_safety_control_allocation_traceability import (  # noqa: E402
    CCF_FTA_PATH,
    CROSS_SYSTEM_PATH,
    OUTPUT_PATH,
    REGISTER_PATH,
    SUBSYSTEM_PATH,
    render_csv,
    validate_register,
)


class SafetyControlAllocationTraceabilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.register = json.loads(REGISTER_PATH.read_text(encoding="utf-8"))
        cls.subsystem = json.loads(SUBSYSTEM_PATH.read_text(encoding="utf-8"))
        cls.cross_system = json.loads(CROSS_SYSTEM_PATH.read_text(encoding="utf-8"))
        cls.ccf_fta = json.loads(CCF_FTA_PATH.read_text(encoding="utf-8"))
        cls.allocations = cls.register["allocations"]
        cls.by_source = {
            (item["source_type"], item["source_id"]): item for item in cls.allocations
        }

    def test_canonical_register_and_csv_validate(self) -> None:
        validate_register(self.register, self.subsystem, self.cross_system, self.ccf_fta)
        self.assertEqual(OUTPUT_PATH.read_text(encoding="utf-8"), render_csv(self.register))

    def test_all_source_records_have_one_unique_allocation(self) -> None:
        self.assertEqual(len(self.allocations), 40)
        expected = {
            "SUBSYSTEM_HAZARD": 12,
            "CROSS_SYSTEM_HAZARD": 12,
            "COMMON_CAUSE_HYPOTHESIS": 9,
            "FAULT_TREE": 7,
        }
        actual: dict[str, int] = {}
        for item in self.allocations:
            actual[item["source_type"]] = actual.get(item["source_type"], 0) + 1
        self.assertEqual(actual, expected)
        self.assertEqual(len({item["allocation_id"] for item in self.allocations}), 40)

    def test_direct_requirement_refs_match_only_their_canonical_sources(self) -> None:
        for hazard in self.subsystem["hazards"]:
            allocation = self.by_source[("SUBSYSTEM_HAZARD", hazard["hazard_id"])]
            self.assertEqual(allocation["direct_requirement_refs"], hazard["requirement_ids"])
        for hazard in self.cross_system["hazards"]:
            allocation = self.by_source[("CROSS_SYSTEM_HAZARD", hazard["hazard_id"])]
            self.assertEqual(allocation["direct_requirement_refs"], hazard["requirement_refs"])
        for tree in self.ccf_fta["fault_trees"]:
            allocation = self.by_source[("FAULT_TREE", tree["tree_id"])]
            self.assertEqual(allocation["direct_requirement_refs"], tree["requirements"])

    def test_ccf_requirement_refs_are_inherited_from_linked_parent_hazards_only(self) -> None:
        hazards = {item["hazard_id"]: item for item in self.subsystem["hazards"]}
        for hypothesis in self.ccf_fta["common_cause_register"]:
            allocation = self.by_source[("COMMON_CAUSE_HYPOTHESIS", hypothesis["id"])]
            expected = list(dict.fromkeys(
                requirement
                for parent in hypothesis["linked_hazards"]
                for requirement in hazards[parent]["requirement_ids"]
            ))
            self.assertEqual(allocation["direct_requirement_refs"], [])
            self.assertEqual(allocation["inherited_requirement_refs"], expected)
            self.assertEqual(
                allocation["requirement_ref_provenance"],
                "INHERITED_FROM_LINKED_SUBSYSTEM_HAZARDS_ONLY",
            )

    def test_fault_tree_event_nodes_remain_linked(self) -> None:
        for tree in self.ccf_fta["fault_trees"]:
            allocation = self.by_source[("FAULT_TREE", tree["tree_id"])]
            expected = [node["id"] for node in tree["nodes"] if node.get("id")]
            self.assertEqual(allocation["related_event_or_node_ids"], expected)

    def test_all_allocation_states_remain_unapproved_and_unverified(self) -> None:
        for allocation in self.allocations:
            self.assertEqual(allocation["allocation_state"], "CANDIDATE_PROPOSAL")
            self.assertEqual(allocation["implementation_state"], "NOT_IMPLEMENTED")
            self.assertEqual(allocation["verification_state"], "NOT_VERIFIED")
            self.assertEqual(allocation["approval_state"], "REVIEW_REQUIRED")
            self.assertEqual(allocation["acceptance_criteria_state"],
                             "NOT_DEFINED_PENDING_SELECTED_CONFIGURATION_AND_QUALIFIED_REVIEW")
            self.assertEqual(allocation["linked_test_case_ids"], [])

    def test_requirement_references_exist_in_spec_markdown(self) -> None:
        spec_text = "\\n".join(
            path.read_text(encoding="utf-8")
            for path in (ROOT / "SPEC").glob("*.md")
        )
        known_ids = set(re.findall(r"\\b[A-Z][A-Z0-9]{1,7}-\\d{3}\\b", spec_text))
        referenced = {
            reference
            for allocation in self.allocations
            for reference in (
                allocation["direct_requirement_refs"]
                + allocation["inherited_requirement_refs"]
            )
        }
        self.assertTrue(referenced)
        self.assertFalse(referenced - known_ids, sorted(referenced - known_ids))

    def test_documentation_only_and_project_gate_boundaries(self) -> None:
        boundary = self.register["evidence_boundary"]
        self.assertEqual(boundary["g0"], "BLOCKED")
        self.assertEqual(boundary["adr_0031"], "PROPOSED")
        self.assertEqual(boundary["p0"], "NOT_STARTED")
        for key in (
            "implementation_or_test_evidence_claimed",
            "candidate_controls_are_implemented",
            "verification_performed",
            "residual_risk_accepted",
            "safety_or_compliance_claim_authorized",
            "numeric_acceptance_thresholds_invented",
            "test_case_ids_created",
            "battery_abuse_testing_authorized",
        ):
            self.assertIs(boundary[key], False)

    def test_pre_g0_scope_excludes_runtime_and_hardware_activity(self) -> None:
        for allocation in self.allocations:
            scope = allocation["pre_g0_allowed_evidence"].lower()
            self.assertIn("documentation", scope)
            self.assertIn("no product build", scope)
            self.assertIn("no hardware test", scope)
            self.assertIn("no runtime", scope)


if __name__ == "__main__":
    unittest.main()
