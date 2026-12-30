"""Static validation for TALKEN's staged security implementation roadmap."""
from __future__ import annotations
import json, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SPEC=ROOT/"SPEC"
class SecurityImplementationRoadmapTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.r=json.loads((SPEC/"security-implementation-roadmap.json").read_text(encoding="utf-8"))
  cls.doc=(SPEC/"security-implementation-roadmap.md").read_text(encoding="utf-8")
  cls.cm=json.loads((SPEC/"security-control-allocation-and-verification-matrix.json").read_text(encoding="utf-8"))
 def test_proposed_g0_p0_boundary(self):
  self.assertEqual(self.r["decision_status"],"PROPOSED");e=self.r["evidence_boundary"]
  self.assertTrue(e["planning_only"])
  for k in ("implementation_started","product_build_authorized","p0_started","formal_owners_assigned","security_control_execution_claimed","runtime_verification_claimed","target_hardware_validation_claimed"):self.assertFalse(e[k],k)
  self.assertEqual((e["g0"],e["adr_0031"],e["p0"]),("BLOCKED","PROPOSED","NOT_STARTED"))
 def test_work_package_fields_and_states(self):
  ps=self.r["work_packages"];ids=[p["id"] for p in ps];self.assertEqual(len(ids),len(set(ids)));self.assertGreaterEqual(len(ps),16)
  fields=("name","phase","required_gate","issue_refs","depends_on","primary_control_ids","lead_role","owner_assignment_state","execution_mode","purpose","entry_conditions","activities","deliverables","definition_of_done","evidence_required","non_goals","test_case_ids","risk_if_deferred")
  non_empty=("name","phase","required_gate","issue_refs","lead_role","owner_assignment_state","execution_mode","purpose","entry_conditions","activities","deliverables","definition_of_done","evidence_required","non_goals","risk_if_deferred")
  for p in ps:
   for f in fields:self.assertIn(f,p,f"{p['id']} missing field {f}")
   for f in non_empty:self.assertTrue(p[f],f"{p['id']} empty {f}")
   self.assertEqual(p["owner_assignment_state"],"ROLE_DEFINED_UNASSIGNED");self.assertEqual(p["planning_state"],"PLANNED");self.assertEqual(p["implementation_state"],"NOT_STARTED");self.assertEqual(p["verification_state"],"NOT_RUN");self.assertEqual(p["approval_state"],"AWAITING_FORMAL_REVIEW")
 def test_exact_primary_control_coverage(self):
  source={c["id"] for c in self.cm["controls"]};assigned=[c for p in self.r["work_packages"] for c in p["primary_control_ids"]]
  self.assertEqual(set(assigned),source);self.assertEqual(len(assigned),len(set(assigned)))
  s=self.r["control_allocation_summary"];self.assertEqual(s["source_control_count"],len(source));self.assertEqual(s["primary_allocated_count"],len(source));self.assertEqual(s["unique_primary_allocated_count"],len(source));self.assertEqual(s["unallocated_controls"],[]);self.assertEqual(s["duplicate_primary_allocations"],[])
 def test_dependencies_resolve_and_are_acyclic(self):
  ps={p["id"]:p for p in self.r["work_packages"]};self.assertEqual(set(ps),set(self.r["package_dependency_order"]))
  for p in ps.values():self.assertTrue(set(p["depends_on"]).issubset(ps))
  done=set();active=set()
  def visit(n):
   self.assertNotIn(n,active,f"cycle:{n}")
   if n in done:return
   active.add(n)
   for d in ps[n]["depends_on"]:visit(d)
   active.remove(n);done.add(n)
  for n in ps:visit(n)
  self.assertEqual(done,set(ps))
 def test_package_tests_are_source_backed_and_planned(self):
  known={x["id"] for x in self.cm["verification_cases"]}
  for p in self.r["work_packages"]:self.assertTrue(set(p["test_case_ids"]).issubset(known),p["id"])
  self.assertTrue(all(x["execution_status"]=="PLANNED_NOT_EXECUTED" for x in self.r["linked_verification_scenarios"]))
 def test_gate_order_and_status(self):
  g=self.r["gate_model"];self.assertEqual([x["id"] for x in g],["G0","P0","G1","G2","G3","G4","G5"])
  self.assertEqual((g[0]["current_status"],g[1]["current_status"]),("BLOCKED","NOT_STARTED"))
  self.assertTrue(all(x["current_status"]=="NOT_PASSED" for x in g[2:]))
  self.assertIn("G0: **BLOCKED**",self.doc);self.assertIn("P0: **NOT STARTED**",self.doc)
 def test_p0_host_does_not_claim_hardware_proof(self):
  p0=next(x for x in self.r["phases"] if x["id"]=="PH-01");self.assertIn("hardware-backed security claims"," ".join(p0["prohibited"]).lower())
  w=next(x for x in self.r["work_packages"] if x["id"]=="SEC-RM-WP-11");self.assertEqual(w["phase"],"P1_CANDIDATE_BOARD");self.assertTrue(any("QEMU cannot prove" in x for x in w["non_goals"]))
 def test_waivers_and_evidence_requirements_are_part_of_release_package(self):
  wp=next(x for x in self.r["work_packages"] if x["id"]=="SEC-RM-WP-16")
  self.assertTrue(any("waivers" in item.lower() and "expiry" in item.lower() for item in wp["definition_of_done"]))
  self.assertTrue(all(x["evidence_required"] for x in self.r["work_packages"]))
 def test_no_individual_owner_or_gate_fabricated(self):
  for p in self.r["work_packages"]:self.assertNotIn("@",p["lead_role"]);self.assertEqual(p["owner_assignment_state"],"ROLE_DEFINED_UNASSIGNED")
  for g in self.r["gate_model"]:self.assertNotEqual(g["current_status"],"PASSED")
  self.assertIn("UNASSIGNED",self.doc)
 def test_normative_links_and_tracker(self):
  self.assertIn("#169",self.doc)
  for n in ("34-prototype-readiness-and-architecture-baseline.md","07-security-architecture.md","security-control-allocation-and-verification-matrix.md","system-security-threat-model.md","system-data-flow-and-attack-surface-map.md"):self.assertIn(n,self.doc)
if __name__=="__main__":unittest.main()
