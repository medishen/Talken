"""Static consistency tests for TALKEN's system data-flow and attack-surface map."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC_DIR = ROOT / "SPEC"
MODEL_PATH = SPEC_DIR / "system-data-flow-and-attack-surface-map.json"
DOC_PATH = SPEC_DIR / "system-data-flow-and-attack-surface-map.md"
THREAT_PATH = SPEC_DIR / "system-security-threat-model.json"


class SystemDataFlowMapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.model = json.loads(MODEL_PATH.read_text(encoding="utf-8"))
        cls.document = DOC_PATH.read_text(encoding="utf-8")
        cls.threat_model = json.loads(THREAT_PATH.read_text(encoding="utf-8"))

    def test_mapping_preserves_proposed_and_architecture_only_evidence_boundary(self) -> None:
        self.assertEqual(self.model["decision_status"], "PROPOSED")
        evidence = self.model["evidence_boundary"]
        self.assertTrue(evidence["architecture_only"])
        for claim in (
            "implementation_present",
            "runtime_flows_observed",
            "network_capture_performed",
            "hardware_interfaces_probed",
            "fuzzing_executed",
            "independent_review_completed",
        ):
            self.assertFalse(evidence[claim], msg=claim)
        self.assertEqual(evidence["scenarios"], "planned-not-executed")
        self.assertEqual(evidence["g0"], "BLOCKED")
        self.assertEqual(evidence["adr_0031"], "PROPOSED")
        self.assertEqual(evidence["p0"], "NOT_STARTED")

    def test_data_classification_is_complete_and_secret_class_is_distinct(self) -> None:
        classes = {item["id"]: item for item in self.model["data_classification"]}
        self.assertEqual(set(classes), {"D0", "D1", "D2", "D3"})
        self.assertIn("credentials", " ".join(classes["D3"]["examples"]).lower())
        self.assertIn("never ordinary app data", classes["D3"]["handling"].lower())

    def test_flow_register_has_unique_ids_and_complete_contract_fields(self) -> None:
        flows = self.model["flow_register"]
        ids = [item["id"] for item in flows]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertGreaterEqual(len(flows), 35)
        required = {
            "DF-BOOT-001",
            "DF-SUPPLY-001",
            "DF-FACTORY-001",
            "DF-SETUP-001",
            "DF-AUTH-001",
            "DF-SESSION-001",
            "DF-PREF-001",
            "DF-APPDIST-001",
            "DF-APPEXEC-001",
            "DF-PORTAL-001",
            "DF-MODEM-001",
            "DF-CELLNET-001",
            "DF-LOCATION-001",
            "DF-SENSOR-001",
            "DF-CAMERA-001",
            "DF-AUDIO-001",
            "DF-USB-001",
            "DF-POWER-001",
            "DF-STORE-001",
            "DF-UPDATE-001",
            "DF-RECOVERY-001",
            "DF-RESET-001",
            "DF-LOG-001",
            "DF-SEC-EVENT-001",
            "DF-DIAG-001",
        }
        self.assertTrue(required.issubset(set(ids)))
        for item in flows:
            for key in (
                "source",
                "sink",
                "steps",
                "data_classes",
                "trust_boundaries",
                "related_threats",
                "authorization",
                "ingress_validation",
                "persistence",
                "logging_and_export",
                "failure_behavior",
                "applicability",
                "references",
            ):
                self.assertTrue(item[key], msg=f"{item['id']} missing {key}")
            self.assertEqual(item["status"], "ARCHITECTURE_ONLY")
            self.assertTrue(set(item["data_classes"]).issubset({"D0", "D1", "D2", "D3"}))

    def test_app_facing_flows_do_not_expose_secret_class_by_default(self) -> None:
        flows = {item["id"]: item for item in self.model["flow_register"]}
        for flow_id in ("DF-APPEXEC-001", "DF-PORTAL-001", "DF-CONTENT-001", "DF-APPDIST-001"):
            self.assertNotIn("D3", flows[flow_id]["data_classes"], flow_id)
        for flow_id in ("DF-LOG-001", "DF-DIAG-001", "DF-SEC-EVENT-001"):
            self.assertNotIn("D3", flows[flow_id]["data_classes"], flow_id)

    def test_attack_surface_register_has_unique_ids_and_receiver_side_controls(self) -> None:
        surfaces = self.model["attack_surface_register"]
        ids = [item["id"] for item in surfaces]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertGreaterEqual(len(surfaces), 30)
        for item in surfaces:
            for key in ("ingress", "receiver", "trust", "data", "boundaries", "related_threats", "required_controls", "planned_tests", "open_items"):
                self.assertTrue(item[key], msg=f"{item['id']} missing {key}")
            self.assertEqual(item["status"], "ARCHITECTURE_ONLY")

    def test_flow_and_surface_references_match_the_threat_model_register(self) -> None:
        boundaries = {item["id"] for item in self.threat_model["boundaries"]}
        threats = {item["id"] for item in self.threat_model["threats"]}
        for item in self.model["flow_register"]:
            self.assertTrue(set(item["trust_boundaries"]).issubset(boundaries), item["id"])
            self.assertTrue(set(item["related_threats"]).issubset(threats), item["id"])
        for item in self.model["attack_surface_register"]:
            self.assertTrue(set(item["boundaries"]).issubset(boundaries), item["id"])
            self.assertTrue(set(item["related_threats"]).issubset(threats), item["id"])

    def test_candidate_hardware_interfaces_are_not_promoted_to_selected_facts(self) -> None:
        flows = {item["id"]: item for item in self.model["flow_register"]}
        self.assertIn("not selected", flows["DF-MODEM-001"]["applicability"])
        self.assertIn("optional", flows["DF-NFC-001"]["applicability"].lower())
        self.assertIn("OPEN", flows["DF-USB-001"]["applicability"])
        self.assertIn("conditional", flows["DF-CAMERA-001"]["applicability"].lower())

    def test_runtime_scenarios_remain_planned_and_indexed(self) -> None:
        cases = self.model["planned_runtime_scenarios"]
        self.assertEqual(len(cases), 24)
        self.assertTrue(
            all(case.startswith(f"TC-FLOW-RT-{index:03d}:") for index, case in enumerate(cases, 1))
        )
        self.assertIn("not implemented or executed", self.document.lower())
        self.assertIn("G0 BLOCKED", self.document)

    def test_document_links_threat_model_and_normative_domain_specs(self) -> None:
        self.assertIn("system-security-threat-model.md", self.document)
        for name in (
            "03-system-architecture.md",
            "04-hardware-architecture.md",
            "07-security-architecture.md",
            "08-data-and-identity-architecture.md",
            "09-application-architecture.md",
            "10-system-services-architecture.md",
            "15-connectivity-radio-and-rf-architecture.md",
            "21-privacy-controls-permissions-and-security-transparency.md",
            "27-observability-diagnostics-logging-and-crash-reporting.md",
        ):
            self.assertIn(f"SPEC/{name}", self.model["references"])


if __name__ == "__main__":
    unittest.main()
