"""Static integrity tests for the H1 requirement/security-control crosswalk."""
from __future__ import annotations

import csv
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build_h1_security_review_crosswalk as builder  # noqa: E402

QUEUE = ROOT / "tests" / "requirement-review-priority-queue.csv"
CROSSWALK = ROOT / "tests" / "h1-security-review-crosswalk.csv"
SUMMARY = ROOT / "SPEC" / "h1-security-review-crosswalk.json"
MATRIX = ROOT / "SPEC" / "security-control-allocation-and-verification-matrix.json"


class H1SecurityReviewCrosswalkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        with QUEUE.open(encoding="utf-8-sig", newline="") as stream:
            cls.source = [
                row for row in csv.DictReader(stream)
                if row["risk_review_tier"] == "H1_REVIEW_FIRST"
            ]
        with CROSSWALK.open(encoding="utf-8-sig", newline="") as stream:
            cls.rows = list(csv.DictReader(stream))
        cls.summary = json.loads(SUMMARY.read_text(encoding="utf-8"))
        cls.matrix = json.loads(MATRIX.read_text(encoding="utf-8"))

    def test_crosswalk_is_exact_h1_inventory(self) -> None:
        self.assertEqual(
            {row["requirement_id"] for row in self.rows},
            {row["requirement_id"] for row in self.source},
        )
        self.assertEqual(len(self.rows), len(self.source))
        self.assertEqual(len({row["requirement_id"] for row in self.rows}), len(self.rows))

    def test_generated_outputs_match_deterministic_builder(self) -> None:
        expected_rows, expected_summary = builder.build_outputs()
        self.assertEqual(self.rows, expected_rows)
        self.assertEqual(self.summary, expected_summary)

    def test_all_source_fields_are_preserved(self) -> None:
        source_by_id = {row["requirement_id"]: row for row in self.source}
        for row in self.rows:
            source = source_by_id[row["requirement_id"]]
            for field, value in source.items():
                self.assertEqual(row[field], value, f"{row['requirement_id']}:{field}")

    def test_explicit_control_mapping_uses_only_matrix_requirement_references(self) -> None:
        mapped: dict[str, set[str]] = {}
        for control in self.matrix["controls"]:
            for reference in control["requirements"]:
                for requirement_id in builder.expand_requirement_ref(reference):
                    mapped.setdefault(requirement_id, set()).add(control["id"])
        for row in self.rows:
            actual = set(filter(None, row["explicit_control_ids"].split(";")))
            self.assertEqual(actual, mapped.get(row["requirement_id"], set()))
            if actual:
                self.assertEqual(row["mapping_basis"], "EXPLICIT_SCA_REQUIREMENT_REFERENCE")
                self.assertEqual(row["review_disposition"], "DOMAIN_REVIEW_REQUIRED")
            else:
                self.assertEqual(row["mapping_basis"], "NO_EXPLICIT_SCA_REQUIREMENT_REFERENCE")
                self.assertEqual(row["review_disposition"], "CONTROL_MAPPING_GAP_REVIEW_REQUIRED")

    def test_all_linked_references_resolve_and_runtime_cases_remain_planned(self) -> None:
        threats = {item["id"] for item in json.loads(
            (ROOT / "SPEC" / "system-security-threat-model.json").read_text(encoding="utf-8")
        )["threats"]}
        flows = {item["id"] for item in json.loads(
            (ROOT / "SPEC" / "system-data-flow-and-attack-surface-map.json").read_text(encoding="utf-8")
        )["flow_register"]}
        surfaces = {item["id"] for item in json.loads(
            (ROOT / "SPEC" / "system-data-flow-and-attack-surface-map.json").read_text(encoding="utf-8")
        )["attack_surface_register"]}
        cases = {item["id"] for item in self.matrix["verification_cases"]}
        for row in self.rows:
            self.assertTrue(set(filter(None, row["linked_threat_ids"].split(";"))).issubset(threats))
            self.assertTrue(set(filter(None, row["related_planned_verification_case_ids"].split(";"))).issubset(cases))
            self.assertTrue(set(filter(None, row["related_data_flow_ids"].split(";"))).issubset(flows))
            self.assertTrue(set(filter(None, row["related_attack_surface_ids"].split(";"))).issubset(surfaces))
        self.assertTrue(self.summary["evidence_boundary"]["all_linked_verification_scenarios_are_planned_not_executed"])

    def test_control_states_are_never_promoted_by_crosswalk(self) -> None:
        self.assertEqual(
            self.summary["control_state_summary"],
            {"NOT_IMPLEMENTED/NOT_RUN/AWAITING_FORMAL_REVIEW": len(self.matrix["controls"])},
        )
        for row in self.rows:
            if row["explicit_control_ids"]:
                self.assertEqual(row["control_implementation_states"], "NOT_IMPLEMENTED")
                self.assertEqual(row["control_verification_states"], "NOT_RUN")
                self.assertEqual(row["control_approval_states"], "AWAITING_FORMAL_REVIEW")

    def test_summary_counts_reconcile_to_crosswalk(self) -> None:
        counts = self.summary["counts"]
        mapped = sum(bool(row["explicit_control_ids"]) for row in self.rows)
        self.assertEqual(counts["h1_requirements"], len(self.rows))
        self.assertEqual(counts["requirements_with_explicit_control_reference"], mapped)
        self.assertEqual(counts["requirements_without_explicit_control_reference"], len(self.rows) - mapped)
        self.assertEqual(counts["unique_linked_controls"], len(self.summary["linked_control_ids"]))
        self.assertEqual(counts["unique_linked_threats"], len(self.summary["linked_threat_ids"]))
        self.assertEqual(counts["unique_linked_verification_scenarios"], len(self.summary["linked_planned_verification_case_ids"]))


if __name__ == "__main__":
    unittest.main()
