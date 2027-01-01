"""Integrity tests for hardware-domain H1 assurance routing."""
from __future__ import annotations
import csv
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build_hardware_h1_review_register as builder  # noqa: E402
import validate_spec as validator  # noqa: E402
import validate_spec as validator  # noqa: E402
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
        cls.defined_spec_requirement_ids: set[str] = set()
        for document in sorted((ROOT / "SPEC").glob("[0-9][0-9]-*.md")):
            for line in document.read_text(encoding="utf-8").splitlines():
                identifier = validator.parse_requirement_definition(line)
                if identifier is not None:
                    cls.defined_spec_requirement_ids.add(identifier)
                # Some assurance-requirement lists use a bold ID without the
                # colon required by the canonical SPEC inventory parser.
                match = re.match(r"^\s*-\s+\*\*([A-Z][A-Z0-9]*-\d{3})\*\*:?\s+", line)
                if match is not None:
                    cls.defined_spec_requirement_ids.add(match.group(1))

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
        self.assertEqual(set(actual), expected)
        self.assertEqual(len(actual), len(set(actual)))
        self.assertEqual(expected - set(builder.ROUTES), builder.UNROUTED_IDS)

    def test_lane_counts_are_exact(self) -> None:
        expected_counts = {}
        for row in self.rows:
            expected_counts[row["review_lane"]] = expected_counts.get(row["review_lane"], 0) + 1
        self.assertEqual(self.summary["lane_counts"], expected_counts)
        self.assertEqual(sum(expected_counts.values()), len(self.rows))
        self.assertEqual(expected_counts.get("DOMAIN_OWNER_QA_DISPOSITION_REQUIRED", 0), len(builder.UNROUTED_IDS))

    def test_candidate_sca_references_exist_and_remain_suggestions(self) -> None:
        known = {control["id"] for control in self.matrix["controls"]}
        for row in self.rows:
            candidates = set(filter(None, row["candidate_sca_control_ids"].split(";")))
            self.assertTrue(candidates.issubset(known), row["requirement_id"])
            self.assertEqual(bool(candidates), row["review_lane"] == "SECURITY_CONTROL_CANDIDATE_REVIEW")
            self.assertEqual(row["review_state"], "UNREVIEWED_CANDIDATE_ROUTING")

    def test_non_security_assurance_references_are_defined_in_spec(self) -> None:
        for row in self.rows:
            references = set(filter(None, row["non_security_assurance_references"].split(";")))
            unknown = references - self.defined_spec_requirement_ids
            self.assertFalse(unknown, f"{row['requirement_id']}: unknown assurance references {sorted(unknown)}")

    def test_source_fields_and_phase_gates_are_preserved(self) -> None:
        with (ROOT / "tests" / "h1-security-review-crosswalk.csv").open(encoding="utf-8-sig", newline="") as stream:
            source = {row["requirement_id"]: row for row in csv.DictReader(stream)}
        for row in self.rows:
            for key, value in source[row["requirement_id"]].items():
                if key == "review_state":  # This is intentionally refined for the routed review register.
                    continue
                self.assertEqual(row[key], value, f"{row['requirement_id']}:{key}")
        expected_phases = {}
        for row in self.rows:
            expected_phases[row["earliest_candidate_phase"]] = expected_phases.get(row["earliest_candidate_phase"], 0) + 1
        self.assertEqual(self.summary["phase_counts"], expected_phases)

    def test_new_hardware_h1_rows_remain_unrouted_until_human_review(self) -> None:
        by_id = {row["requirement_id"]: row for row in self.rows}
        for identifier in builder.UNROUTED_IDS:
            row = by_id[identifier]
            self.assertEqual(row["review_lane"], "DOMAIN_OWNER_QA_DISPOSITION_REQUIRED")
            self.assertEqual(row["candidate_sca_control_ids"], "")
            self.assertEqual(row["non_security_assurance_references"], "")

    def test_non_security_assurance_references_exist_in_canonical_spec(self) -> None:
        known = set()
        for document in sorted((ROOT / "SPEC").glob("[0-9][0-9]-*.md")):
            for line in document.read_text(encoding="utf-8").splitlines():
                identifier = validator.parse_requirement_definition(line)
                if identifier is None:
                    # SPEC/31 uses the equivalent bold-ID style without the colon.
                    match = re.match(r"^\s*[-*]\s+\*\*([A-Z][A-Z0-9]*-\d{3})\*\*", line)
                    identifier = match.group(1) if match else None
                if identifier is None:
                    continue
                if identifier.rsplit("-", 1)[0] in validator.LOCAL_LABEL_PREFIXES:
                    continue
                known.add(identifier)
        allowed_prefixes = {"SAFE", "INTG", "PWR", "PERF", "TRUST"}
        for row in self.rows:
            references = set(filter(None, row["non_security_assurance_references"].split(";")))
            for reference in references:
                self.assertIn(reference.rsplit("-", 1)[0], allowed_prefixes, row["requirement_id"])
            self.assertTrue(references.issubset(known), row["requirement_id"])

    def test_nfc_hardware_row_uses_radio_integration_reference(self) -> None:
        row = next(item for item in self.rows if item["requirement_id"] == "HW-128")
        self.assertEqual(row["non_security_assurance_references"], "TRUST-008;INTG-018")

    def test_gate_and_control_states_are_not_promoted(self) -> None:
        boundary = self.summary["evidence_boundary"]
        self.assertEqual((boundary["g0"], boundary["adr_0031"], boundary["p0"]), ("BLOCKED", "PROPOSED", "NOT_STARTED"))
        self.assertTrue(boundary["candidate_control_references_are_suggestions_not_matrix_changes"])
        self.assertTrue(boundary["no_control_is_marked_implemented_or_verified"])


if __name__ == "__main__":
    unittest.main()
