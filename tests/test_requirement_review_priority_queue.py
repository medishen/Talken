"""Tests for the deterministic requirement review priority queue."""
from __future__ import annotations
import csv
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build_requirement_review_queue as builder  # noqa: E402
SOURCE = ROOT / "tests" / "traceability-gap-register.csv"
QUEUE = ROOT / "tests" / "requirement-review-priority-queue.csv"


class RequirementReviewPriorityQueueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        with SOURCE.open(encoding="utf-8-sig", newline="") as stream:
            cls.source = list(csv.DictReader(stream))
        with QUEUE.open(encoding="utf-8-sig", newline="") as stream:
            cls.queue = list(csv.DictReader(stream))

    def test_generated_queue_matches_builder(self) -> None:
        self.assertEqual(self.queue, builder.build())

    def test_exact_source_inventory_is_preserved(self) -> None:
        source_ids = {row["requirement_id"] for row in self.source}
        queue_ids = [row["requirement_id"] for row in self.queue]
        self.assertGreater(len(self.source), 0)
        self.assertEqual(len(self.queue), len(self.source))
        self.assertEqual(set(queue_ids), source_ids)
        self.assertEqual(len(queue_ids), len(set(queue_ids)))

    def test_domain_label_does_not_create_a_security_signal(self) -> None:
        row = {
            "requirement_id": "DEMO-001",
            "requirement_definition": "- **DEMO-001:** The device MUST support the documented display mode.",
            "domain": "Hardware/platform/security integration",
            "source_section": "Display requirements",
            "earliest_candidate_phase": "P1_CANDIDATE_BOARD_OR_LATER",
        }
        result = builder.classify(row)
        self.assertEqual(result["risk_flags"], "NONE_DETECTED")
        self.assertEqual(result["risk_review_tier"], "H3_STANDARD_REVIEW")

    def test_power_and_connectivity_are_not_safety_by_themselves(self) -> None:
        base = {
            "requirement_id": "DEMO-003",
            "domain": "Hardware/platform/security integration",
            "earliest_candidate_phase": "P1_CANDIDATE_BOARD_OR_LATER",
        }
        power = builder.classify({**base, "requirement_definition": "Device power consumption MUST be measured.", "source_section": "Power"})
        radio = builder.classify({**base, "requirement_definition": "Radio capability MUST be documented.", "source_section": "Connectivity"})
        self.assertEqual(power["risk_flags"], "POWER_PERFORMANCE")
        self.assertEqual(power["risk_review_tier"], "H2_ELEVATED_REVIEW")
        self.assertEqual(radio["risk_flags"], "CONNECTIVITY")
        self.assertEqual(radio["risk_review_tier"], "H2_ELEVATED_REVIEW")

    def test_requirement_text_controls_security_signal(self) -> None:
        row = {
            "requirement_id": "DEMO-002",
            "requirement_definition": "- **DEMO-002:** The boot chain MUST authenticate the production key.",
            "domain": "Software/system",
            "source_section": "General requirements",
            "earliest_candidate_phase": "P1_CANDIDATE_BOARD_OR_LATER",
        }
        result = builder.classify(row)
        self.assertEqual(result["risk_review_tier"], "H1_REVIEW_FIRST")
        self.assertIn("SECURITY_PRIVACY_OR_TRUST", result["risk_flags"])

    def test_rf_token_matching_uses_word_boundaries(self) -> None:
        self.assertFalse(builder.has_term("proof of concept", "rf"))
        self.assertTrue(builder.has_term("RF front-end", "rf"))

    def test_phase_dependencies_are_never_promoted(self) -> None:
        for row in self.queue:
            phase = row["earliest_candidate_phase"]
            if phase.startswith("P0_"):
                self.assertIn("G0_APPROVAL", row["dependency_class"])
            elif phase.startswith("P1_"):
                self.assertIn("CANDIDATE_BOARD", row["dependency_class"])
            elif phase.startswith("P2_"):
                self.assertIn("INTEGRATED_HANDSET", row["dependency_class"])
            elif phase.startswith("P3_"):
                self.assertIn("PRODUCTION_CONFIGURATION", row["dependency_class"])

    def test_queue_order_is_deterministic(self) -> None:
        order = {"H1_REVIEW_FIRST": 0, "H2_ELEVATED_REVIEW": 1, "H3_STANDARD_REVIEW": 2}
        keys = [(order[row["risk_review_tier"]], row["review_wave"], row["requirement_id"]) for row in self.queue]
        self.assertEqual(keys, sorted(keys))


if __name__ == "__main__":
    unittest.main()
