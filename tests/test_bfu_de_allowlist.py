"""Static checks for the field-level BFU and DE data allowlist."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALLOWLIST = ROOT / "SPEC" / "bfu-de-allowlist.json"
SPEC08 = ROOT / "SPEC" / "08-data-and-identity-architecture.md"
SPEC10 = ROOT / "SPEC" / "10-system-services-architecture.md"
SPEC21 = ROOT / "SPEC" / "21-privacy-controls-permissions-and-security-transparency.md"
MATRIX = ROOT / "interfaces" / "dbus" / "service-readiness-matrix.json"


class BfuDeAllowlistTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.data = json.loads(ALLOWLIST.read_text(encoding="utf-8"))
        cls.spec08 = SPEC08.read_text(encoding="utf-8")
        cls.spec10 = SPEC10.read_text(encoding="utf-8")
        cls.spec21 = SPEC21.read_text(encoding="utf-8")
        cls.services = json.loads(MATRIX.read_text(encoding="utf-8"))["services"]

    def test_allowlist_is_accepted_and_field_level(self) -> None:
        self.assertEqual(self.data["decision_status"], "ACCEPTED")
        records = self.data["de_filesystem_allowlist"]
        self.assertEqual(len(records), 2)
        self.assertEqual(
            {item["id"] for item in records},
            {"DE-LOCKSCREEN-PROJECTION-001", "DE-ALARM-SCHEDULE-001"},
        )
        for record in records:
            self.assertTrue(record["service_owner"])
            self.assertTrue(record["fields"])
            self.assertTrue(record["readers"])
            self.assertTrue(record["writers"])
            self.assertTrue(record["retention"])
            self.assertTrue(record["exclusions"])

    def test_authenticator_verifier_and_counter_are_not_de_files(self) -> None:
        auth = self.data["protected_non_filesystem_state"]
        self.assertEqual(len(auth), 1)
        self.assertIn("not a general DE file", auth[0]["storage"])
        self.assertIn("No normal-world service", auth[0]["rule"])

    def test_live_call_and_notification_state_is_volatile_only(self) -> None:
        volatile = {item["id"]: item for item in self.data["volatile_bfu_state"]}
        self.assertIn("TEL-LIVE-CALL-001", volatile)
        self.assertIn("NOTIFY-GENERIC-EVENT-001", volatile)
        self.assertIn("MSG-INGRESS-BFU-001", volatile)
        self.assertIn("volatile memory only", volatile["TEL-LIVE-CALL-001"]["storage"])
        self.assertIn("generic incoming-call surface", volatile["TEL-LIVE-CALL-001"]["presentation"])
        self.assertIn("no persistent plaintext DE copy", volatile["MSG-INGRESS-BFU-001"]["storage"])

    def test_sensitive_content_classes_are_excluded_from_bfu(self) -> None:
        excluded = " ".join(self.data["excluded_from_bfu"]).lower()
        for phrase in (
            "contacts",
            "sms/mms content",
            "call history",
            "application-private databases",
            "saved wi-fi passwords",
            "vpn credentials",
            "precise location",
            "clipboard contents",
            "notification content/history",
        ):
            self.assertIn(phrase, excluded)
        self.assertEqual(self.data["counts"]["filesystem_allowlist_entries"], 2)

    def test_alarm_service_is_a_logical_service_not_a_power_manager_substitute(self) -> None:
        alarm = next(item for item in self.services if item["id"] == "alarm-service")
        self.assertIn("owner alarm schedules", alarm["authority"].lower())
        self.assertIn("does not own general notification content or power-policy decisions", alarm["authority"])
        self.assertEqual(alarm["criticality"], "core")
        self.assertIn("must not stop Telephony", alarm["isolation"])

    def test_specs_reference_the_same_bfu_allowlist_and_bfu_redaction(self) -> None:
        self.assertIn("bfu-de-allowlist.json", self.spec08)
        self.assertIn("BFU/DE allowlist", self.spec08)
        self.assertIn("ADR-0037", self.spec21)
        self.assertIn("generic", self.spec21.lower())
        self.assertIn("Alarm Service", self.spec10)

    def test_runtime_evidence_is_not_claimed(self) -> None:
        boundary = self.data["evidence_boundary"]
        self.assertEqual(boundary["runtime_bfu_tests"], "not-run")
        self.assertEqual(boundary["filesystem_and_key_provider"], "not-qualified")
        self.assertEqual(boundary["g0"], "BLOCKED")
        self.assertEqual(len(self.data["planned_runtime_scenarios"]), 12)


if __name__ == "__main__":
    unittest.main()
