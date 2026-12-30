"""Integrity tests for hardware-domain H1 assurance routing."""
from __future__ import annotations
import csv
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build_hardware_h1_review_register as builder  # noqa: E402
CSV_PATH = ROOT / "tests" / "hardware-h1-control-gap-review.csv"
JSON_PATH = ROOT / "SPEC" / "hardware-h1-subsystem-review.json"
MATRIX_PATH = ROOT / "SPEC" / "security-control-allocation-and-verification-matrix.json"


class HardwareH1ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        with CSV_PATH.open(encoding="utf-8-sig", newline="") as stream:
            cls.rows = list(csv.DictReader(stream))
        cls.summary = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.matrix = json.loads(MATRIX_PATH.read_text(encoding="utf-8"))

    def test_generated_outputs_match_builder(self) -> None:
        rows, summary = builder.build_outputs()
        self.assertEqual(self.rows, rows)
        self.assertEqual(self.summary, summary)

    def test_exact_source_gap_set_is_preserved(self) -> None:
        with (ROOT / "tests" / "h1-security-review-crosswalk.csv").open(encoding="utf-8-sig", newline="") as stream:
            crosswalk = list(csv.DictReader(stream))
        expected = {
            row["requirement_id"] for row in crosswalk
            if row["domain"] == "Hardware/platform/security integration"
            and row["risk_review_tier"] == "H1_REVIEW_FIRST"
            and not row["explicit_control_ids"]
        }
        actual = [row["requirement_id"] for row in self.rows]
        self.assertEqual(len(expected), 48)
        self.assertEqual(set(actual), expected)
        self.assertEqual(len(actual), len(set(actual)))

    def test_lane_counts_are_exact(self) -> None:
        self.assertEqual(self.summary["lane_counts"], {
            "SECURITY_CONTROL_CANDIDATE_REVIEW": 15,
            "SAFETY_REGULATORY_PHYSICAL_REVIEW": 23,
            "FUNCTIONAL_PLATFORM_INTEGRATION_REVIEW": 8,
            "POWER_PERFORMANCE_REVIEW": 2,
        })
        self.assertEqual(sum(self.summary["lane_counts"].values()), 48)

    def test_candidate_sca_references_exist_and_remain_suggestions(self) -> None:
        known = {control["id"] for control in self.matrix["controls"]}
        for row in self.rows:
            candidates = set(filter(None, row["candidate_sca_control_ids"].split(";")))
            self.assertTrue(candidates.issubset(known), row["requirement_id"])
            self.assertEqual(bool(candidates), row["review_lane"] == "SECURITY_CONTROL_CANDIDATE_REVIEW")
            self.assertEqual(row["review_state"], "UNREVIEWED_CANDIDATE_ROUTING")

    def test_source_fields_and_phase_gates_are_preserved(self) -> None:
        with (ROOT / "tests" / "h1-security-review-crosswalk.csv").open(encoding="utf-8-sig", newline="") as stream:
            source = {row["requirement_id"]: row for row in csv.DictReader(stream)}
        for row in self.rows:
            for key, value in source[row["requirement_id"]].items():
                if key == "review_state":  # This is intentionally refined for the routed review register.
                    continue
                self.assertEqual(row[key], value, f"{row['requirement_id']}:{key}")
        self.assertEqual(self.summary["phase_counts"], {
            "P1_CANDIDATE_BOARD_OR_LATER": 43,
            "P3_PRODUCTION_QUALIFICATION": 5,
        })

    def test_gate_and_control_states_are_not_promoted(self) -> None:
        boundary = self.summary["evidence_boundary"]
        self.assertEqual((boundary["g0"], boundary["adr_0031"], boundary["p0"]), ("BLOCKED", "PROPOSED", "NOT_STARTED"))
        self.assertTrue(boundary["candidate_control_references_are_suggestions_not_matrix_changes"])
        self.assertTrue(boundary["no_control_is_marked_implemented_or_verified"])


if __name__ == "__main__":
    unittest.main()
