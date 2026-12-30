"""Integrity tests for qualitative common-cause and fault-tree registers."""
from __future__ import annotations

import csv
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build_ccf_fta_register as builder  # noqa: E402

SOURCE_PATH = ROOT / "SPEC" / "common-cause-and-fault-tree-register.json"
CCF_CSV = ROOT / "tests" / "common-cause-failure-register.csv"
FTA_CSV = ROOT / "tests" / "fault-tree-node-register.csv"
PARENT_PATH = ROOT / "SPEC" / "product-safety-hazard-register.json"
CROSS_PATH = ROOT / "SPEC" / "cross-system-hazard-register.json"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


class CommonCauseAndFaultTreeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.data = json.loads(SOURCE_PATH.read_text(encoding="utf-8"))
        cls.ccf_rows = read_csv(CCF_CSV)
        cls.fta_rows = read_csv(FTA_CSV)
        cls.parent = json.loads(PARENT_PATH.read_text(encoding="utf-8"))
        cls.cross = json.loads(CROSS_PATH.read_text(encoding="utf-8"))
        cls.parent_ids = {item["hazard_id"] for item in cls.parent["hazards"]}
        cls.cross_ids = {item["hazard_id"] for item in cls.cross["hazards"]}
        cls.requirements = set()
        for path in (ROOT / "SPEC").rglob("*.md"):
            cls.requirements.update(
                re.findall(r"\b[A-Z][A-Z0-9]{0,9}-\d{3}\b", path.read_text(encoding="utf-8"))
            )

    def test_csv_views_match_canonical_json(self) -> None:
        expected_ccf, expected_fta = builder.build_outputs()
        self.assertEqual(self.ccf_rows, expected_ccf)
        self.assertEqual(self.fta_rows, expected_fta)

    def test_expected_inventory_and_unique_ids(self) -> None:
        ccf_ids = [item["id"] for item in self.data["common_cause_register"]]
        tree_ids = [item["tree_id"] for item in self.data["fault_trees"]]
        self.assertEqual(len(ccf_ids), 9)
        self.assertEqual(len(ccf_ids), len(set(ccf_ids)))
        self.assertEqual(len(tree_ids), 7)
        self.assertEqual(len(tree_ids), len(set(tree_ids)))
        self.assertEqual(len(self.data["fault_trees"]), self.data["counts"]["qualitative_fault_trees"])

    def test_common_cause_links_and_review_fields_are_valid(self) -> None:
        known_ccf = {item["id"] for item in self.data["common_cause_register"]}
        self.assertEqual(len(known_ccf), 9)
        for item in self.data["common_cause_register"]:
            links = set(item["linked_hazards"])
            self.assertTrue(links, item["id"])
            self.assertTrue(links.issubset(self.parent_ids), item["id"])
            self.assertGreaterEqual(len(item["domains"]), 2, item["id"])
            for field in ("common_cause", "propagation", "candidate_barriers", "independence_questions", "verification", "review"):
                self.assertTrue(item[field], (item["id"], field))
            self.assertEqual(item["status"], "UNCONFIRMED_COMMON_CAUSE_HYPOTHESIS")

    def test_fault_tree_parent_hazard_and_ccf_references_are_valid(self) -> None:
        known_ccf = {item["id"] for item in self.data["common_cause_register"]}
        for tree in self.data["fault_trees"]:
            self.assertTrue(set(tree["parents"]).issubset(self.parent_ids), tree["tree_id"])
            self.assertTrue(set(tree["parents"]).issubset(self.cross_ids | self.parent_ids), tree["tree_id"])
            self.assertTrue(set(tree["ccf"]).issubset(known_ccf), tree["tree_id"])
            self.assertTrue(set(tree["requirements"]).issubset(self.requirements), tree["tree_id"])

    def test_each_fault_tree_is_a_valid_connected_boolean_graph(self) -> None:
        for tree in self.data["fault_trees"]:
            nodes = tree["nodes"]
            by_id = {node["id"]: node for node in nodes}
            self.assertEqual(len(nodes), len(by_id), tree["tree_id"])
            roots = [node for node in nodes if node["type"] == "TOP_EVENT"]
            self.assertEqual(len(roots), 1, tree["tree_id"])
            root = roots[0]
            self.assertEqual(root["id"], tree["top_event_id"])
            self.assertIsNone(root["parent"])
            children: dict[str, list[str]] = {node_id: [] for node_id in by_id}
            for node in nodes:
                self.assertIn(node["type"], {"TOP_EVENT", "INTERMEDIATE_EVENT", "BASIC_EVENT"})
                if node["type"] == "BASIC_EVENT":
                    self.assertIsNone(node["gate"])
                else:
                    self.assertIn(node["gate"], {"AND", "OR"})
                if node["parent"] is not None:
                    self.assertIn(node["parent"], by_id)
                    children[node["parent"]].append(node["id"])
            for node in nodes:
                if node["type"] == "BASIC_EVENT":
                    self.assertEqual(children[node["id"]], [], (tree["tree_id"], node["id"]))
                else:
                    self.assertGreaterEqual(len(children[node["id"]]), 2, (tree["tree_id"], node["id"]))

            visited: set[str] = set()
            active: set[str] = set()

            def walk(node_id: str) -> None:
                self.assertNotIn(node_id, active, (tree["tree_id"], "cycle"))
                if node_id in visited:
                    return
                active.add(node_id)
                for child in children[node_id]:
                    walk(child)
                active.remove(node_id)
                visited.add(node_id)

            walk(root["id"])
            self.assertEqual(visited, set(by_id), tree["tree_id"])

    def test_phase_routes_and_risk_states_are_not_promoted(self) -> None:
        self.assertEqual(
            {tree["tree_id"]: tree["phase"] for tree in self.data["fault_trees"] if tree["phase"] == "P3_PRODUCTION_QUALIFICATION"},
            {"FTA-005": "P3_PRODUCTION_QUALIFICATION", "FTA-007": "P3_PRODUCTION_QUALIFICATION"},
        )
        self.assertEqual(self.data["risk_state"], "UNASSESSED_NOT_ACCEPTED")
        self.assertEqual(self.data["evidence_state"], "DOCUMENTATION_ONLY_NO_VERIFICATION")
        for ccf in self.data["common_cause_register"]:
            self.assertEqual(ccf["status"], "UNCONFIRMED_COMMON_CAUSE_HYPOTHESIS")

    def test_quantitative_and_independence_claims_are_explicitly_absent(self) -> None:
        method = self.data["method"]
        self.assertIn("No common-cause factor", method["ccf"])
        self.assertIn("No probabilities", method["no_quantitative_claims"])
        self.assertIn("No protection", method["no_independence_assumption"])
        boundary = self.data["evidence_boundary"]
        self.assertEqual((boundary["g0"], boundary["adr_0031"], boundary["p0"]), ("BLOCKED", "PROPOSED", "NOT_STARTED"))
        self.assertFalse(boundary["probabilities_assigned"])
        self.assertFalse(boundary["common_cause_factor_assigned"])
        self.assertFalse(boundary["independence_claimed"])
        self.assertFalse(boundary["minimal_cut_sets_approved"])
        self.assertFalse(boundary["implementation_or_hardware_test_claimed"])
        self.assertFalse(boundary["safety_or_compliance_claim_authorized"])
        self.assertFalse(boundary["battery_abuse_testing_authorized"])


if __name__ == "__main__":
    unittest.main()
