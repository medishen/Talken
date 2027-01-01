"""Static integrity checks for the unmapped requirement planning register."""
from __future__ import annotations

import csv
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import validate_spec as validator  # noqa: E402
import build_traceability_gap_register as gap_builder  # noqa: E402

SPEC = ROOT / "SPEC"
GAP_PATH = ROOT / "tests" / "traceability-gap-register.csv"
TRACE_PATH = ROOT / "tests" / "traceability.csv"


def source_requirement_inventory() -> dict[str, tuple[str, str]]:
    found: dict[str, tuple[str, str]] = {}
    for document in sorted(SPEC.glob("[0-9][0-9]-*.md")):
        for line_number, line in enumerate(document.read_text(encoding="utf-8").splitlines(), 1):
            requirement_id = validator.parse_requirement_definition(line)
            if requirement_id is None:
                continue
            prefix = requirement_id.rsplit("-", 1)[0]
            if prefix in validator.LOCAL_LABEL_PREFIXES:
                continue
            if requirement_id in found:
                raise AssertionError(f"duplicate canonical requirement definition: {requirement_id}")
            found[requirement_id] = (document.relative_to(ROOT).as_posix(), line.strip())
    return found


class TraceabilityGapRegisterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.source = source_requirement_inventory()
        with TRACE_PATH.open(encoding="utf-8-sig", newline="") as stream:
            cls.traceability = list(csv.DictReader(stream))
        with GAP_PATH.open(encoding="utf-8-sig", newline="") as stream:
            cls.gaps = list(csv.DictReader(stream))
        cls.mapped_ids = {row["requirement_id"] for row in cls.traceability}
        cls.gap_ids = [row["requirement_id"] for row in cls.gaps]
        cls.gap_by_id = {row["requirement_id"]: row for row in cls.gaps}

    def test_source_inventory_is_nonempty_and_unique(self) -> None:
        self.assertGreater(len(self.source), 0)
        self.assertEqual(len(self.source), len(set(self.source.keys())))

    def test_gap_register_is_exact_set_difference(self) -> None:
        expected = set(self.source) - self.mapped_ids
        self.assertTrue(self.mapped_ids.issubset(self.source))
        self.assertEqual(len(self.gap_ids), len(expected))
        self.assertEqual(set(self.gap_ids), expected)
        self.assertEqual(len(self.gap_ids), len(set(self.gap_ids)))

    def test_every_gap_row_points_to_exact_source_definition(self) -> None:
        for requirement_id, row in self.gap_by_id.items():
            self.assertEqual(row["source_spec"], self.source[requirement_id][0], requirement_id)
            self.assertEqual(row["requirement_definition"], self.source[requirement_id][1], requirement_id)
            self.assertTrue((ROOT / row["source_spec"]).is_file(), requirement_id)
            self.assertTrue(row["source_section"], requirement_id)

    def test_candidate_methods_and_levels_use_registered_vocabulary(self) -> None:
        for row in self.gaps:
            self.assertIn(row["candidate_verification_method"], validator.VERIFICATION_METHODS)
            self.assertIn(row["candidate_test_level"], validator.TEST_LEVELS)
            self.assertTrue(row["candidate_owner_role"])
            self.assertNotIn("@", row["candidate_owner_role"])

    def test_pre_g0_work_is_review_only(self) -> None:
        for row in self.gaps:
            self.assertEqual(
                row["pre_g0_activity"],
                "Analysis/inspection and review only; no product build or runtime execution before G0",
            )

    def test_generated_gap_register_matches_deterministic_builder(self) -> None:
        self.assertEqual(self.gaps, gap_builder.build())

    def test_gap_rows_are_planning_only_not_test_executions(self) -> None:
        expected_state = "UNMAPPED_PLANNING_ONLY"
        for row in self.gaps:
            self.assertEqual(row["mapping_state"], expected_state)
            self.assertIn("Heuristic proposal only", row["review_notes"])
        field_names = set(self.gaps[0])
        self.assertNotIn("test_case_id", field_names)
        self.assertNotIn("execution_status", field_names)
        self.assertNotIn("evidence_reference", field_names)
        self.assertNotIn("result", field_names)

    def test_method_and_phase_distributions_reconcile_to_all_gap_rows(self) -> None:
        self.assertEqual(sum(1 for row in self.gaps if row["candidate_verification_method"]), len(self.gaps))
        self.assertEqual(sum(1 for row in self.gaps if row["candidate_test_level"]), len(self.gaps))
        phases = {row["earliest_candidate_phase"] for row in self.gaps}
        self.assertEqual(
            phases,
            {
                "P0_HOST_QEMU_AFTER_G0",
                "P1_CANDIDATE_BOARD_OR_LATER",
                "P3_PRODUCTION_QUALIFICATION",
                "P0_QEMU_OR_COMPONENT_AFTER_G0",
                "P0_QEMU_THEN_P2_DEVICE",
                "P2_INTEGRATED_HANDSET",
            },
        )


if __name__ == "__main__":
    unittest.main()
