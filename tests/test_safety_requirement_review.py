from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from build_safety_requirement_review import (  # noqa: E402
    ALLOCATION_PATH,
    OUTPUT_CSV,
    OUTPUT_JSON,
    build_register,
    read_json,
    validate,
)


class SafetyRequirementAdequacyReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.document, cls.csv_text = build_register()
        cls.findings = cls.document["findings"]
        cls.by_id = {item["requirement_id"]: item for item in cls.findings}
        cls.allocations = read_json(ALLOCATION_PATH)["allocations"]

    def test_generated_register_and_csv_match_committed_files(self) -> None:
        validate(self.document, self.csv_text)
        self.assertEqual(
            OUTPUT_JSON.read_text(encoding="utf-8"),
            json.dumps(self.document, ensure_ascii=False, indent=2) + "\n",
        )
        self.assertEqual(OUTPUT_CSV.read_text(encoding="utf-8"), self.csv_text)

    def test_all_105_unique_referenced_requirements_have_exact_source_definitions(self) -> None:
        referenced = {
            requirement_id
            for allocation in self.allocations
            for requirement_id in (
                allocation["direct_requirement_refs"] + allocation["inherited_requirement_refs"]
            )
        }
        self.assertEqual(len(referenced), 105)
        self.assertEqual({item["requirement_id"] for item in self.findings}, referenced)
        self.assertEqual(len(self.by_id), 105)
        for item in self.findings:
            self.assertTrue((ROOT / item["source_path"]).is_file())
            self.assertTrue(item["source_definition"].startswith("- **") or item["source_definition"].startswith("| "))
            self.assertGreater(item["source_line"], 0)
            self.assertEqual(len(item["source_blob_sha"]), 40)

    def test_allocation_provenance_counts_and_links_are_preserved(self) -> None:
        direct = sum(len(item["direct_requirement_refs"]) for item in self.allocations)
        inherited = sum(len(item["inherited_requirement_refs"]) for item in self.allocations)
        self.assertEqual(direct, 254)
        self.assertEqual(inherited, 110)
        self.assertEqual(self.document["counts"]["direct_allocation_reference_pairs"], direct)
        self.assertEqual(self.document["counts"]["inherited_allocation_reference_pairs"], inherited)
        for item in self.findings:
            self.assertEqual(item["direct_allocation_count"] + item["inherited_allocation_count"],
                             len(item["linked_allocation_ids"]))

    def test_screening_counts_are_deterministic(self) -> None:
        self.assertEqual(self.document["counts"]["requirements_with_applicability_flags"], 37)
        self.assertEqual(self.document["counts"]["composite_requirements_requiring_decomposition"], 56)
        self.assertEqual(self.document["counts"]["requirements_without_acceptance_criteria_in_requirement_text"], 101)
        self.assertEqual(self.document["counts"]["requirements_with_external_source_mention_but_unbound_criteria"], 4)
        self.assertEqual(self.document["counts"]["requirements_with_ambiguity_flags"], 75)
        self.assertEqual(self.document["counts"]["by_testability_class"], {
            "SCOPE_CLOSURE_REQUIRED": 37,
            "BEHAVIORAL_OR_INTEGRATION_TEST_CANDIDATE": 26,
            "DECOMPOSITION_REQUIRED": 37,
            "INSPECTION_OR_AUDIT_EVIDENCE": 5,
        })

    def test_priority_requirements_have_targeted_refinement_actions(self) -> None:
        for requirement_id in ("SAFE-011", "PWR-021", "PWR-025", "AUD-025", "RAD-023",
                               "LOC-014", "REL-008", "REL-009", "REL-010", "PROT-024",
                               "SAFE-035", "HW-097", "HW-099"):
            self.assertTrue(self.by_id[requirement_id]["required_refinement_actions"])
        self.assertTrue(any("limit precedence" in action.lower()
                            for action in self.by_id["PWR-021"]["required_refinement_actions"]))
        self.assertTrue(any("market/operator" in action.lower()
                            for action in self.by_id["AUD-025"]["required_refinement_actions"]))

    def test_phase_routes_retain_mixed_p1_and_p3_dependencies(self) -> None:
        self.assertEqual(self.by_id["RAD-017"]["phase_routing"], "P1_AND_P3_REVIEW_DEPENDENCIES")
        self.assertEqual(self.by_id["PROT-024"]["phase_routing"], "P3_PRODUCTION_QUALIFICATION")

    def test_no_test_cases_or_implementation_verification_claims_were_created(self) -> None:
        for item in self.findings:
            self.assertIs(item["test_case_created"], False)
            self.assertIs(item["implementation_or_verification_claimed"], False)
            self.assertEqual(item["review_basis"], "STATIC_TEXT_SCREEN_NOT_QUALIFIED_HUMAN_APPROVAL")
            self.assertEqual(item["reviewer_disposition"], "REVIEW_REQUIRED_DOMAIN_OWNER_QA_PRODUCT_SAFETY")

    def test_project_gate_boundary_is_unchanged(self) -> None:
        self.assertEqual(self.document["decision_boundary"], {
            "g0": "BLOCKED",
            "adr_0031": "PROPOSED",
            "p0": "NOT_STARTED",
            "no_requirement_text_changed": True,
            "no_acceptance_thresholds_invented": True,
            "no_test_cases_created": True,
            "no_implementation_or_verification_claimed": True,
            "no_human_approval_claimed": True,
        })


if __name__ == "__main__":
    unittest.main()
