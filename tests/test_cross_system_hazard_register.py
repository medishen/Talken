"""Integrity tests for cross-system product safety hazard interactions."""
from __future__ import annotations

import csv
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build_cross_system_hazard_register as builder  # noqa: E402

CSV_PATH = ROOT / "tests" / "cross-system-hazard-interaction-register.csv"
JSON_PATH = ROOT / "SPEC" / "cross-system-hazard-register.json"
PARENT_PATH = ROOT / "SPEC" / "product-safety-hazard-register.json"


class CrossSystemHazardRegisterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        with CSV_PATH.open(encoding="utf-8-sig", newline="") as stream:
            cls.rows = list(csv.DictReader(stream))
        cls.summary = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.parent = json.loads(PARENT_PATH.read_text(encoding="utf-8"))

    def test_generated_outputs_match_builder(self) -> None:
        rows, summary = builder.build_outputs()
        self.assertEqual(self.rows, rows)
        self.assertEqual(self.summary, summary)

    def test_exact_interaction_inventory_and_unique_ids(self) -> None:
        ids = [row["hazard_id"] for row in self.rows]
        self.assertEqual(len(ids), 12)
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(set(ids), {item["hazard_id"] for item in self.summary["hazards"]})

    def test_parent_links_are_valid_and_nonempty(self) -> None:
        parent_ids = {item["hazard_id"] for item in self.parent["hazards"]}
        linked = set()
        for row in self.rows:
            refs = set(filter(None, row["linked_hazard_ids"].split(";")))
            self.assertTrue(refs, row["hazard_id"])
            self.assertTrue(refs.issubset(parent_ids), row["hazard_id"])
            linked.update(refs)
        self.assertEqual(self.summary["counts"]["linked_parent_hazard_ids"], len(linked))

    def test_requirement_references_and_interaction_domains_exist(self) -> None:
        for item in builder.SCENARIOS:
            self.assertTrue(item["interaction_domains"], item["hazard_id"])
            self.assertTrue(item["requirements"], item["hazard_id"])
            self.assertTrue(item["chain"], item["hazard_id"])
            self.assertTrue(item["candidate"], item["hazard_id"])
            self.assertTrue(item["safe_state"], item["hazard_id"])
            self.assertTrue(item["verification"], item["hazard_id"])
            self.assertTrue(item["owners"], item["hazard_id"])

    def test_requirement_references_exist_in_canonical_specs(self) -> None:
        known = set()
        for path in (ROOT / "SPEC").rglob("*.md"):
            known.update(re.findall(r"\\b[A-Z][A-Z0-9]{0,9}-\\d{3}\\b", path.read_text(encoding="utf-8")))
        for item in builder.SCENARIOS:
            self.assertTrue(set(item["requirements"]).issubset(known), item["hazard_id"])

    def test_phase_routes_are_preserved(self) -> None:
        self.assertEqual(self.summary["phase_counts"], {
            "P1_CANDIDATE_BOARD_OR_LATER": 10,
            "P3_PRODUCTION_QUALIFICATION": 2,
        })
        p3 = {
            row["hazard_id"] for row in self.rows
            if row["candidate_phase"] == "P3_PRODUCTION_QUALIFICATION"
        }
        self.assertEqual(p3, {"XS-H-007", "XS-H-010"})

    def test_risk_and_evidence_states_are_not_promoted(self) -> None:
        for row in self.rows:
            self.assertEqual(row["severity"], "UNASSESSED")
            self.assertEqual(row["likelihood"], "UNASSESSED")
            self.assertEqual(row["residual_risk"], "UNASSESSED_NOT_ACCEPTED")
            self.assertEqual(row["evidence_status"], "DOCUMENTATION_ONLY_NO_VERIFICATION")
            self.assertEqual(row["review_state"], "UNREVIEWED_CROSS_SYSTEM_INTERACTION")
        boundary = self.summary["evidence_boundary"]
        self.assertEqual((boundary["g0"], boundary["adr_0031"], boundary["p0"]), ("BLOCKED", "PROPOSED", "NOT_STARTED"))
        self.assertFalse(boundary["implementation_or_test_evidence_claimed"])
        self.assertFalse(boundary["candidate_controls_are_implemented"])
        self.assertFalse(boundary["runtime_or_hardware_verification_performed"])
        self.assertFalse(boundary["safety_or_compliance_claim_authorized"])
        self.assertFalse(boundary["battery_abuse_testing_authorized"])

    def test_parent_register_is_extended_not_replaced(self) -> None:
        self.assertEqual(self.summary["parent_register"], "SPEC/product-safety-hazard-register.json")
        self.assertTrue(self.summary["method"]["non_duplication"])
        self.assertEqual(self.summary["method"]["market_scope"], "OPEN by SKU, launch market, operator, accessories and manufacturing model.")


if __name__ == "__main__":
    unittest.main()
