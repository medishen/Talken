"""Static validation for the G0 decision and sign-off packet."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "SPEC"


class G0DecisionPackTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pack = json.loads(
            (SPEC / "g0-decision-and-signoff-pack.json").read_text(encoding="utf-8")
        )
        cls.doc = (SPEC / "g0-decision-and-signoff-pack.md").read_text(encoding="utf-8")

    def test_pack_is_proposed_and_does_not_authorize_execution(self):
        self.assertEqual(self.pack["document_status"], "PROPOSED_DECISION_PACKET")
        self.assertEqual(self.pack["current_gate_state"]["g0"], "BLOCKED")
        self.assertEqual(self.pack["current_gate_state"]["adr_0031"], "PROPOSED")
        self.assertEqual(self.pack["current_gate_state"]["p0"], "NOT_STARTED")
        self.assertFalse(self.pack["current_gate_state"]["product_build_authorized"])
        self.assertFalse(self.pack["current_gate_state"]["p0_implementation_authorized"])

    def test_charter_decision_requires_explicit_outcome_and_evidence(self):
        decision = self.pack["required_decisions"]["charter_decision"]
        self.assertEqual(decision["canonical_issue"], 164)
        self.assertEqual(decision["status"], "AWAITING_EXPLICIT_DECISION")
        self.assertEqual(
            set(decision["allowed_outcomes"]),
            {
                "APPROVE_AS_PROPOSED",
                "APPROVE_WITH_AMENDMENTS",
                "DEFER",
                "REJECT_AND_REBASELINE",
            },
        )
        self.assertIsNone(decision["selected_outcome"])
        self.assertIsNone(decision["approver_name"])
        self.assertIsNone(decision["decision_date"])
        self.assertIsNone(decision["reviewed_adr_revision"])
        self.assertTrue(decision["required_coverage"])
        self.assertTrue(decision["rules"])

    def test_required_authorities_are_not_fabricated(self):
        authorities = self.pack["required_decisions"]["authority_appointments"]
        required = {item["role"] for item in authorities if item["mandatory_for_g0"]}
        self.assertEqual(
            required,
            {
                "TALKEN Product Owner",
                "TALKEN Architecture Decision Authority",
                "TALKEN G0 Gate Authority",
            },
        )
        for item in authorities:
            self.assertEqual(item["status"], "UNASSIGNED")
            self.assertIsNone(item["person_name"])
            self.assertIsNone(item["github_login"])
            self.assertIsNone(item["appointment_evidence_url"])

    def test_unstaffed_risk_cannot_be_silently_accepted(self):
        disposition = self.pack["required_decisions"]["unstaffed_risk_disposition"]
        self.assertTrue(disposition["required_fields"])
        self.assertEqual(disposition["current_records"], [])
        self.assertIn("not automatically accepted", disposition["acceptance_rule"].lower())

    def test_g0_finding_ledger_and_traceability_arithmetic(self):
        findings = self.pack["g0_findings"]
        self.assertEqual(
            [item["id"] for item in findings],
            [f"G0-{index:03d}" for index in range(1, 8)],
        )
        self.assertEqual(
            [item["status"] for item in findings],
            ["RESOLVED", "PASS", "PASS", "BLOCKED", "BLOCKED", "PARTIAL", "NOT_STARTED"],
        )
        trace = findings[5]["traceability"]
        self.assertEqual(trace["csv_rows"], 33)
        self.assertEqual(trace["unique_requirement_ids_mapped"], 19)
        self.assertEqual(trace["total_requirement_definitions"], 811)
        self.assertEqual(trace["unmapped_requirement_ids"], 792)
        self.assertEqual(
            trace["unique_requirement_ids_mapped"] + trace["unmapped_requirement_ids"],
            trace["total_requirement_definitions"],
        )
        self.assertFalse(trace["planned_cases_are_execution_evidence"])

    def test_g0_re_evaluation_checklist_starts_unresolved(self):
        checklist = self.pack["g0_re_evaluation_checklist"]
        self.assertEqual(len(checklist), 9)
        self.assertEqual(len({item["id"] for item in checklist}), len(checklist))
        self.assertTrue(all(item["satisfied"] is False for item in checklist))
        self.assertTrue(all(item["required"] for item in checklist))

    def test_approval_record_is_empty_until_human_decision(self):
        record = self.pack["approval_record"]
        for value in record.values():
            self.assertIsNone(value)
        self.assertIn("this pack is not an approval", self.doc.lower())
        self.assertIn("G0 is still **BLOCKED**", self.doc)
        self.assertIn("#164", self.doc)
        self.assertIn("#165", self.doc)
        self.assertIn("#166", self.doc)

    def test_ci_scope_is_described_without_product_claims(self):
        for phrase in (
            "structural and static evidence only",
            "does not prove a product build",
            "no product yocto build, runnable image, p0 implementation or qualification is authorized before g0 is formally passed",
        ):
            self.assertIn(phrase, self.doc.lower())


if __name__ == "__main__":
    unittest.main()
