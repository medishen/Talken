"""Static consistency tests for TALKEN's system-wide security threat model."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC_DIR = ROOT / "SPEC"
MODEL_PATH = SPEC_DIR / "system-security-threat-model.json"
DOC_PATH = SPEC_DIR / "system-security-threat-model.md"


class SystemSecurityThreatModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.model = json.loads(MODEL_PATH.read_text(encoding="utf-8"))
        cls.document = DOC_PATH.read_text(encoding="utf-8")

    def test_model_preserves_proposed_status_and_evidence_boundary(self) -> None:
        self.assertEqual(self.model["decision_status"], "PROPOSED")
        boundary = self.model["evidence_boundary"]
        self.assertTrue(boundary["architecture_only"])
        self.assertFalse(boundary["implementation_evidence_claimed"])
        self.assertFalse(boundary["independent_security_audit_claimed"])
        self.assertFalse(boundary["penetration_test_claimed"])
        self.assertFalse(boundary["hardware_validation_claimed"])
        self.assertEqual(boundary["runtime_scenarios"], "planned-not-executed")
        self.assertEqual(boundary["g0"], "BLOCKED")
        self.assertEqual(boundary["adr_0031"], "PROPOSED")
        self.assertEqual(boundary["p0"], "NOT_STARTED")

    def test_assets_and_trust_boundaries_have_unique_stable_ids(self) -> None:
        for key, prefix in (("assets", "AS-"), ("boundaries", "TB-"), ("threats", "THR-")):
            values = self.model[key]
            ids = [item["id"] for item in values]
            self.assertEqual(len(ids), len(set(ids)), key)
            self.assertTrue(all(value.startswith(prefix) for value in ids), key)
        self.assertEqual(len(self.model["boundaries"]), 13)

    def test_each_threat_references_existing_assets_and_boundaries(self) -> None:
        asset_ids = {item["id"] for item in self.model["assets"]}
        boundary_ids = {item["id"] for item in self.model["boundaries"]}
        valid_stride = {
            "Spoofing",
            "Tampering",
            "Repudiation",
            "Information disclosure",
            "Denial of service",
            "Elevation of privilege",
        }
        for threat in self.model["threats"]:
            self.assertTrue(threat["title"], threat["id"])
            self.assertTrue(threat["scenario"], threat["id"])
            self.assertTrue(threat["impact"], threat["id"])
            self.assertTrue(threat["actor"], threat["id"])
            self.assertTrue(threat["controls"], threat["id"])
            self.assertTrue(threat["validation"], threat["id"])
            self.assertTrue(threat["residual"], threat["id"])
            self.assertTrue(set(threat["assets"]).issubset(asset_ids), threat["id"])
            self.assertTrue(set(threat["boundary_ids"]).issubset(boundary_ids), threat["id"])
            self.assertTrue(set(threat["stride"]).issubset(valid_stride), threat["id"])
            self.assertIn(threat["severity"], {"CRITICAL", "HIGH", "MEDIUM", "LOW"})

    def test_threat_register_covers_all_major_lifecycle_attack_surfaces(self) -> None:
        ids = {item["id"] for item in self.model["threats"]}
        required = {
            "THR-BOOT-001",
            "THR-BOOT-002",
            "THR-UPDATE-001",
            "THR-UPDATE-002",
            "THR-APP-001",
            "THR-IPC-001",
            "THR-IPC-002",
            "THR-KERN-001",
            "THR-DATA-001",
            "THR-NET-001",
            "THR-MODEM-001",
            "THR-SUPPLY-001",
            "THR-SUPPLY-002",
            "THR-PHYS-001",
            "THR-FACTORY-001",
            "THR-PRIV-001",
            "THR-REC-001",
        }
        self.assertTrue(required.issubset(ids))
        self.assertGreaterEqual(len(ids), 20)

    def test_qualitative_risk_and_assurance_levels_avoid_false_certainty(self) -> None:
        self.assertIn("No numeric likelihood", self.model["method"]["risk_scale"])
        self.assertEqual(
            self.model["verification_policy"]["levels"],
            [
                "ARCHITECTURE_SPECIFIED",
                "STATIC_CONSISTENCY_CHECKED",
                "IMPLEMENTATION_REVIEWED",
                "RUNTIME_TESTED",
                "TARGET_HARDWARE_VALIDATED",
                "INDEPENDENTLY_ASSESSED",
            ],
        )
        self.assertIn("not considered verified", self.model["verification_policy"]["rule"])

    def test_planned_runtime_scenarios_are_indexed_and_not_claimed_as_executed(self) -> None:
        scenarios = self.model["planned_runtime_scenarios"]
        self.assertEqual(len(scenarios), 18)
        self.assertTrue(
            all(
                item.startswith(f"TC-THREAT-RT-{index:03d}:")
                for index, item in enumerate(scenarios, 1)
            )
        )
        self.assertIn("not implemented or executed", self.document.lower())
        self.assertIn("G0 BLOCKED", self.document)

    def test_document_links_normative_architecture_sources(self) -> None:
        for path in (
            "07-security-architecture.md",
            "08-data-and-identity-architecture.md",
            "10-system-services-architecture.md",
            "19-trusted-hardware-and-key-management-architecture.md",
            "20-connectivity-and-network-security-architecture.md",
            "25-build-system-ci-cd-reproducible-builds-and-release-engineering.md",
            "26-testing-strategy-quality-assurance-and-verification-engineering.md",
            "28-system-reliability-fault-tolerance-and-recovery-engineering.md",
            "30-storage-persistence-and-data-integrity-architecture.md",
            "34-prototype-readiness-and-architecture-baseline.md",
        ):
            self.assertIn(path, self.document)


if __name__ == "__main__":
    unittest.main()
