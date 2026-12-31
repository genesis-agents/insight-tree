"""Offline security-group and independent historical-audit regression tests."""
import copy
import json
import pathlib
import sys
import unittest
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "scripts" / part) for part in ("core", "guards")]
import growth_policy as gp
import discovery_guard as dg
import source_guard as sg
from source_group_guard import group_delta, INITIAL_SECURITY_SEEDS
RADAR = json.loads((ROOT / "discovery/radar.json").read_text())
SHA = "a" * 40
REGISTRY = {
    "root": "root",
    "nodes": [
        {"id": "communication", "kind": "theme", "title": "通信技术", "parent": "root"},
        {"id": "network", "kind": "domain", "title": "网络", "parent": "communication"},
        {"id": "ai-infrastructure", "kind": "theme", "title": "AI基础设施", "parent": "root"},
        {"id": "ai-compute-memory", "kind": "domain", "title": "算力", "parent": "ai-infrastructure"},
        {"id": "security", "kind": "theme", "title": "网络安全", "parent": "root"},
        {"id": "sec-connectivity", "kind": "domain", "title": "连接安全", "parent": "security"},
        {"id": "sec-ai-native", "kind": "domain", "title": "AI原生安全", "parent": "security"},
    ],
}
SECURITY = next(g for g in RADAR["groups"] if g["id"]=="security")
OLD = copy.deepcopy(RADAR)
OLD["groups"] = [g for g in OLD["groups"] if g["id"]!="security"]
# Fixed-size transition fixtures are isolated from future admitted seeds.
FIXTURE_OLD = copy.deepcopy(OLD)
FIXTURE_NEW = copy.deepcopy(FIXTURE_OLD)
FIXTURE_NEW["groups"].append({**copy.deepcopy(SECURITY),"seeds":sorted(INITIAL_SECURITY_SEEDS)})
def state(count):
    g = gp.initial()
    for theme in ("communication", "ai-infrastructure"):
        g["themes"][theme] = {"attempts": 1, "last_attempt_at": "2026-12-30T00:00:00Z"}
    g["themes"]["security"] = {"attempts": count}
    return {"growth": g}

class SecurityGroupTests(unittest.TestCase):
    def test_group_gate_preserves_existing_domains_and_limits(self):
        self.assertEqual(group_delta(FIXTURE_OLD,FIXTURE_NEW), 11)
        self.assertEqual(sg.domains(FIXTURE_OLD),sg.domains(FIXTURE_NEW))
        self.assertIn("security",dg.radar_groups(RADAR))
        self.assertTrue(INITIAL_SECURITY_SEEDS <= set(SECURITY["seeds"]))

    def test_rejects_new_source_and_existing_group_edit(self):
        for scenario in ("new-source","existing-group","limit","duplicate"):
            changed=copy.deepcopy(FIXTURE_NEW)
            if scenario=="new-source":changed["groups"][-1]["seeds"].append("unreviewed.example")
            if scenario=="existing-group":changed["groups"][0]["title"]="changed"
            if scenario=="limit":changed["limits"]["source_group_interval_days"]=1
            if scenario=="duplicate":changed["groups"][-1]["seeds"].append(changed["groups"][-1]["seeds"][0])
            with self.subTest(scenario=scenario), self.assertRaises(ValueError):
                group_delta(FIXTURE_OLD,changed)

    def test_every_lane_and_all_three_history_windows_use_security(self):
        windows, lanes = [],set()
        for count in range(15):
            _, p = gp.discovery_plan(state(count),REGISTRY,RADAR,SHA)
            self.assertEqual(p["theme"],"security")
            self.assertEqual(p["audit_group"],"security")
            self.assertTrue(set(SECURITY["seeds"]) <= set(p["approved_sources"]))
            lanes.add(p["lane"])
            if p["lane"]=="historical":windows.append(p["window_days"])
        self.assertEqual(lanes,set(gp.LANES))
        self.assertEqual(windows,[30,90,365])

    def test_security_coverage_independent_and_unattempted_zero(self):
        runs=[("synthetic-old",{"date":"2026-12-30","queries":[
            {"lane":"historical","status":"completed","group":"network",
             "window_days":90,"opened_urls":[]}],"candidates":[]})]
        by={x["group"]:x for x in dg.coverage(RADAR,runs,"2026-12-31")["groups"]}
        self.assertEqual(by["network"]["history_completed_samples"]["90"],"2026-12-30")
        self.assertEqual(by["security"]["history_completed_samples"],{"30":None,"90":None,"365":None})
        self.assertEqual(set(by["security"]["due_or_unseen"]),set(SECURITY["seeds"]))

    def test_collector_assigns_domains_once_and_future_security_admissions(self):
        radar=copy.deepcopy(RADAR)
        next(g for g in radar["groups"] if g["id"]=="security")["seeds"].append("synthetic-security.example")
        lanes=gp.collector_lanes(REGISTRY,radar)
        self.assertEqual(set(lanes),sg.domains(radar))
        self.assertEqual(lanes["synthetic-security.example"],"security")
        for d in SECURITY["seeds"]:self.assertEqual(lanes[d],"security")
        self.assertEqual(lanes["ericsson.com"],"communication")

    def test_legacy_snapshot_preserves_old_fallback(self):
        _,p=gp.discovery_plan(state(3),REGISTRY,OLD,SHA)
        self.assertEqual(p["audit_group"],"network")
        _,p=gp.discovery_plan(state(2),REGISTRY,OLD,SHA)
        self.assertEqual(p["audit_group"],"research")

    def test_new_security_domain_requires_same_source_admission_guard(self):
        after=copy.deepcopy(RADAR)
        next(g for g in after["groups"] if g["id"]=="security")["seeds"].append("new-security.example")
        record={"version":1,"kind":"incremental","agent":"synthetic-test","date":"2026-12-31","base_sha":SHA,
            "limitations":"Synthetic regression only","candidates":[{"domain":"new-security.example","group":"security",
            "checked_date":"2026-12-31","query":"synthetic","status":"admitted","role":"research",
            "title":"test","source_url":"https://new-security.example/test","verification":"synthetic"}]}
        self.assertEqual(sg.check_delta(RADAR,after,record),[("security","new-security.example")])
        with self.assertRaises(ValueError):sg.check_delta(RADAR,after,{**record,"candidates":[{**record["candidates"][0],"status":"held","next_check":"recheck"}]})

if __name__=="__main__":unittest.main(verbosity=2)
