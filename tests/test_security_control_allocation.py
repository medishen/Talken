"""Static consistency checks for the TALKEN security control allocation matrix."""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "SPEC"
MATRIX_PATH = SPEC / "security-control-allocation-and-verification-matrix.json"
DOC_PATH = SPEC / "security-control-allocation-and-verification-matrix.md"
THREAT_PATH = SPEC / "system-security-threat-model.json"
FLOW_PATH = SPEC / "system-data-flow-and-attack-surface-map.json"

class SecurityControlAllocationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.matrix = json.loads(MATRIX_PATH.read_text(encoding="utf-8"))
        cls.document = DOC_PATH.read_text(encoding="utf-8")
        cls.threats = json.loads(THREAT_PATH.read_text(encoding="utf-8"))
        cls.flows = json.loads(FLOW_PATH.read_text(encoding="utf-8"))

    def test_matrix_preserves_proposed_and_no_implementation_claims(self) -> None:
        self.assertEqual(self.matrix["decision_status"], "PROPOSED")
        evidence = self.matrix["evidence_boundary"]
        self.assertTrue(evidence["architecture_only"])
        for field in ("implementation_claimed", "control_execution_claimed", "verification_claimed", "independent_review_claimed"):
            self.assertFalse(evidence[field], field)
        self.assertEqual(evidence["g0"], "BLOCKED")
        self.assertEqual(evidence["adr_0031"], "PROPOSED")
        self.assertEqual(evidence["p0"], "NOT_STARTED")
        for control in self.matrix["controls"]:
            self.assertEqual(control["allocation_state"], "LOGICALLY_ALLOCATED")
            self.assertEqual(control["implementation_state"], "NOT_IMPLEMENTED")
            self.assertEqual(control["verification_state"], "NOT_RUN")
            self.assertEqual(control["approval_state"], "AWAITING_FORMAL_REVIEW")

    def test_control_ids_are_unique_and_control_contracts_complete(self) -> None:
        controls = self.matrix["controls"]
        ids = [item["id"] for item in controls]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertGreaterEqual(len(controls), 20)
        required = (
            "objective", "owner", "components", "point", "rules", "requirements",
            "threats", "tests", "evidence", "dependencies", "applicability",
            "flow_ids", "attack_surface_ids"
        )
        for item in controls:
            for key in required:
                self.assertTrue(item[key], f"{item['id']} missing {key}")

    def test_every_source_threat_flow_and_attack_surface_has_control_allocation(self) -> None:
        controls = self.matrix["controls"]
        threat_ids = {item["id"] for item in self.threats["threats"]}
        flow_ids = {item["id"] for item in self.flows["flow_register"]}
        surface_ids = {item["id"] for item in self.flows["attack_surface_register"]}
        mapped_threats = {value for item in controls for value in item["threats"]}
        mapped_flows = {value for item in controls for value in item["flow_ids"]}
        mapped_surfaces = {value for item in controls for value in item["attack_surface_ids"]}
        self.assertEqual(mapped_threats, threat_ids)
        self.assertEqual(mapped_flows, flow_ids)
        self.assertEqual(mapped_surfaces, surface_ids)

    def test_control_references_are_valid_and_cross_links_resolve(self) -> None:
        threat_ids = {item["id"] for item in self.threats["threats"]}
        flow_ids = {item["id"] for item in self.flows["flow_register"]}
        surface_ids = {item["id"] for item in self.flows["attack_surface_register"]}
        cases = {item["id"] for item in self.matrix["verification_cases"]}
        known_namespaces = {
            "SEC", "TRUST", "KEY", "BLD", "TST", "APP", "SRV", "IDN", "PER",
            "IND", "PRV", "SEV", "OBS", "NET", "APPNET", "DNS", "VPN", "WIFI",
            "PRIVNET", "RAD", "AUD", "CAM", "SNS", "LOC", "LIFE", "REL", "DUR",
            "PWR", "HW", "CLIP"
        }
        ref_pattern = re.compile(r"^([A-Z][A-Z0-9]*)-\d{3}(?:\.\.([A-Z][A-Z0-9]*-\d{3}))?$")
        for item in self.matrix["controls"]:
            self.assertTrue(set(item["threats"]).issubset(threat_ids), item["id"])
            self.assertTrue(set(item["flow_ids"]).issubset(flow_ids), item["id"])
            self.assertTrue(set(item["attack_surface_ids"]).issubset(surface_ids), item["id"])
            self.assertTrue(set(item["tests"]).issubset(cases), item["id"])
            for ref in item["requirements"]:
                match = ref_pattern.match(ref)
                self.assertIsNotNone(match, f"{item['id']} invalid requirement ref {ref}")
                self.assertIn(match.group(1), known_namespaces, f"{item['id']} unregistered namespace {ref}")
                if match.group(2):
                    self.assertEqual(match.group(1), match.group(2).split("-")[0], ref)

    def test_planned_verification_cases_are_source_backed_and_not_executed(self) -> None:
        source_cases = set()
        for source in (self.threats["planned_runtime_scenarios"], self.flows["planned_runtime_scenarios"]):
            source_cases.update(item.split(":")[0] for item in source)
        matrix_cases = self.matrix["verification_cases"]
        ids = [item["id"] for item in matrix_cases]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(set(ids).issubset(source_cases))
        for item in matrix_cases:
            self.assertEqual(item["execution_status"], "PLANNED_NOT_EXECUTED")
            self.assertTrue(item["control_ids"])
            self.assertTrue(item["description"])

    def test_evidence_package_and_release_gates_do_not_claim_pass(self) -> None:
        self.assertGreaterEqual(len(self.matrix["required_evidence_package"]), 5)
        gates = self.matrix["release_acceptance_gates"]
        self.assertEqual(len(gates), 5)
        self.assertTrue(all(gate["status"] != "PASSED" for gate in gates))
        self.assertIn("None of these release gates is marked passed", self.document)

    def test_control_owner_is_logical_role_not_invented_individual(self) -> None:
        self.assertIn("logical role", self.document)
        self.assertIn("No individual owner", self.document)
        for item in self.matrix["controls"]:
            self.assertTrue(item["owner"])
            self.assertNotIn("@", item["owner"])

    def test_document_links_prior_security_artifacts(self) -> None:
        for name in (
            "system-security-threat-model.md",
            "system-data-flow-and-attack-surface-map.md",
            "07-security-architecture.md",
            "19-trusted-hardware-and-key-management-architecture.md",
            "20-connectivity-and-network-security-architecture.md",
            "21-privacy-controls-permissions-and-security-transparency.md",
            "24-device-setup-provisioning-and-lifecycle.md",
            "25-build-system-ci-cd-reproducible-builds-and-release-engineering.md",
            "26-testing-strategy-quality-assurance-and-verification-engineering.md",
            "27-observability-diagnostics-logging-and-crash-reporting.md",
            "28-system-reliability-fault-tolerance-and-recovery-engineering.md",
            "30-storage-persistence-and-data-integrity-architecture.md",
        ):
            self.assertIn(name, self.document)

if __name__ == "__main__":
    unittest.main()
