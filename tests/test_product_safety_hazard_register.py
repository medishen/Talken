"""Integrity tests for the preliminary TALKEN product safety hazard register."""
from __future__ import annotations

import csv
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build_product_safety_hazard_register as builder  # noqa: E402

CSV_PATH = ROOT / "tests" / "product-safety-hazard-register.csv"
JSON_PATH = ROOT / "SPEC" / "product-safety-hazard-register.json"
SOURCE_PATH = ROOT / "tests" / "hardware-h1-control-gap-review.csv"


class ProductSafetyHazardRegisterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        with CSV_PATH.open(encoding="utf-8-sig", newline="") as stream:
            cls.rows = list(csv.DictReader(stream))
        cls.summary = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        with SOURCE_PATH.open(encoding="utf-8-sig", newline="") as stream:
            cls.source = list(csv.DictReader(stream))

    def test_generated_outputs_match_builder(self) -> None:
        rows, summary = builder.build_outputs()
        self.assertEqual(self.rows, rows)
        self.assertEqual(self.summary, summary)

    def test_exact_safety_lane_source_set_is_preserved(self) -> None:
        expected = {
            row["requirement_id"] for row in self.source
            if row["review_lane"] == "SAFETY_REGULATORY_PHYSICAL_REVIEW"
        }
        actual = [row["requirement_id"] for row in self.rows]
        self.assertEqual(len(expected), 23)
        self.assertEqual(set(actual), expected)
        self.assertEqual(len(actual), len(set(actual)))

    def test_each_requirement_maps_to_known_hazards(self) -> None:
        known = {hazard["hazard_id"] for hazard in self.summary["hazards"]}
        self.assertEqual(len(known), 12)
        for row in self.rows:
            refs = set(filter(None, row["hazard_ids"].split(";")))
            self.assertTrue(refs)
            self.assertTrue(refs.issubset(known), row["requirement_id"])
        linked = {
            requirement_id
            for hazard in self.summary["hazards"]
            for requirement_id in hazard["requirement_ids"]
        }
        self.assertEqual(linked, {row["requirement_id"] for row in self.rows})

    def test_risk_ratings_remain_unassessed(self) -> None:
        for row in self.rows:
            self.assertEqual(row["risk_severity"], "UNASSESSED")
            self.assertEqual(row["risk_likelihood"], "UNASSESSED")
            self.assertEqual(row["residual_risk_status"], "UNASSESSED_NOT_ACCEPTED")
        for hazard in self.summary["hazards"]:
            self.assertEqual(hazard["severity"], "UNASSESSED")
            self.assertEqual(hazard["likelihood"], "UNASSESSED")
            self.assertEqual(hazard["residual_risk"], "UNASSESSED_NOT_ACCEPTED")

    def test_phase_counts_are_preserved(self) -> None:
        self.assertEqual(self.summary["phase_counts"], {
            "P1_CANDIDATE_BOARD_OR_LATER": 19,
            "P3_PRODUCTION_QUALIFICATION": 4,
        })
        self.assertEqual(
            {row["requirement_id"] for row in self.rows if row["candidate_phase"] == "P3_PRODUCTION_QUALIFICATION"},
            {"HW-092", "HW-125", "RAD-009", "RAD-017"},
        )

    def test_candidate_standards_and_market_scope_are_not_overstated(self) -> None:
        for row in self.rows:
            self.assertEqual(row["market_applicability"], "OPEN_BY_SKU_AND_LAUNCH_MARKET")
        for hazard in self.summary["hazards"]:
            self.assertIn("Candidate", hazard["standards"])
        self.assertEqual(self.summary["method"]["market_scope"], "OPEN. Each SKU and launch market requires a date-specific legal/standards applicability review.")

    def test_evidence_and_gate_boundaries_are_not_promoted(self) -> None:
        boundary = self.summary["evidence_boundary"]
        self.assertEqual((boundary["g0"], boundary["adr_0031"], boundary["p0"]), ("BLOCKED", "PROPOSED", "NOT_STARTED"))
        self.assertFalse(boundary["implementation_or_test_evidence_claimed"])
        self.assertFalse(boundary["candidate_safeguards_are_implemented"])
        self.assertFalse(boundary["runtime_or_hardware_verification_performed"])
        self.assertFalse(boundary["battery_abuse_testing_authorized"])
        self.assertFalse(boundary["ip_rf_sar_emc_acoustic_or_safety_compliance_claim_authorized"])
        self.assertTrue(boundary["no_numeric_thresholds_invented"])

    def test_all_hazards_define_safe_state_and_verification_route(self) -> None:
        for hazard in self.summary["hazards"]:
            self.assertTrue(hazard["safe_state"])
            self.assertTrue(hazard["verification"])
            self.assertTrue(hazard["initiators"])
            self.assertTrue(hazard["harm"])
            self.assertEqual(hazard["status"], "UNREVIEWED_HAZARD_IDENTIFICATION")


if __name__ == "__main__":
    unittest.main()
