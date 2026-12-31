from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from build_safety_requirement_change_proposals import (  # noqa: E402
    OUTPUT_CSV,
    OUTPUT_JSON,
    build_register,
    git_blob_sha,
    render_csv,
    validate_document,
)


class SafetyRequirementChangeProposalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.document = build_register()
        cls.proposals = cls.document["proposals"]
        cls.by_id = {item["proposal_id"]: item for item in cls.proposals}

    def test_generated_json_and_csv_match_committed_outputs(self) -> None:
        csv_text = render_csv(self.document)
        validate_document(self.document, csv_text)
        self.assertEqual(
            OUTPUT_JSON.read_text(encoding="utf-8"),
            json.dumps(self.document, ensure_ascii=False, indent=2) + "\n",
        )
        self.assertEqual(OUTPUT_CSV.read_text(encoding="utf-8"), csv_text)

    def test_all_proposals_have_unique_temporary_ids_and_source_parents(self) -> None:
        ids = [item["proposal_id"] for item in self.proposals]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(all(item.startswith("PROP-") for item in ids))
        self.assertEqual(len(self.proposals), 21)
        for item in self.proposals:
            self.assertTrue(item["source_requirement_refs"])
            self.assertEqual(
                set(item["source_requirement_refs"]),
                {ref["requirement_id"] for ref in item["source_definitions"]},
            )
            for ref in item["source_definitions"]:
                self.assertTrue((ROOT / ref["source_path"]).is_file())
                self.assertGreater(ref["source_line"], 0)
                self.assertEqual(len(ref["source_blob_sha"]), 40)
                self.assertTrue(ref["source_definition"])

    def test_source_line_and_git_blob_provenance_match_current_canonical_sources(self) -> None:
        checked = set()
        for item in self.proposals:
            for ref in item["source_definitions"]:
                identity = (ref["source_path"], ref["source_blob_sha"])
                if identity in checked:
                    continue
                checked.add(identity)
                source = (ROOT / ref["source_path"]).read_text(encoding="utf-8")
                self.assertEqual(ref["source_blob_sha"], git_blob_sha(source), ref["source_path"])
                lines = source.splitlines()
                self.assertEqual(
                    lines[ref["source_line"] - 1].strip(),
                    ref["source_definition"],
                    ref["requirement_id"],
                )

    def test_all_proposals_have_acceptance_basis_and_verification_route(self) -> None:
        for item in self.proposals:
            self.assertTrue(item["acceptance_basis"])
            self.assertTrue(item["acceptance_rule"])
            self.assertTrue(item["verification_route"])
            self.assertTrue(item["evidence_artifacts"])
            self.assertTrue(item["open_inputs"])
            self.assertTrue(item["review_roles"])

    def test_no_numeric_thresholds_or_test_case_ids_are_invented(self) -> None:
        self.assertFalse(self.document["decision_boundary"]["acceptance_numeric_thresholds_invented"])
        self.assertFalse(self.document["decision_boundary"]["test_case_ids_created"])
        for item in self.proposals:
            self.assertEqual(item["acceptance_criteria_state"], "SOURCE_DEPENDENT_NOT_BASELINED")
            self.assertFalse(item["canonical_requirement_created"])
            self.assertEqual(item["verification_state"], "NOT_VERIFIED")

    def test_priority_packages_cover_energy_thermal_and_emergency_paths(self) -> None:
        packages = {item["package_id"] for item in self.document["packages"]}
        self.assertEqual(packages, {
            "ENERGY-INDEPENDENT-PROTECTION",
            "ENERGY-CHARGE-ARBITRATION",
            "ENERGY-MECHANICAL-INTEGRITY",
            "THERMAL-COMBINED-LOAD",
            "THERMAL-CONTROL-INTEGRITY",
            "THERMAL-MECHANICAL-INTEGRATION",
            "EMERGENCY-CALL-AUDIO",
            "EMERGENCY-CALLER-LOCATION",
        })
        self.assertIn("H-THERMAL-001", {x for p in self.document["packages"] for x in p["hazard_ids"]})
        self.assertIn("H-EMERGENCY-AUDIO-001", {x for p in self.document["packages"] for x in p["hazard_ids"]})
        self.assertIn("H-EMERGENCY-LOCATION-001", {x for p in self.document["packages"] for x in p["hazard_ids"]})

    def test_every_proposal_remains_review_only_and_unapproved(self) -> None:
        for item in self.proposals:
            self.assertEqual(item["proposal_state"], "DRAFT_PROPOSAL_NOT_APPROVED")
            self.assertEqual(item["implementation_state"], "NOT_IMPLEMENTED")
            self.assertEqual(item["verification_state"], "NOT_VERIFIED")
            self.assertEqual(item["review_disposition"], "REQUIRES_SUBSYSTEM_QA_PRODUCT_SAFETY_REVIEW")

    def test_gate_boundary_is_unchanged(self) -> None:
        self.assertEqual(self.document["decision_boundary"], {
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
        })


if __name__ == "__main__":
    unittest.main()
