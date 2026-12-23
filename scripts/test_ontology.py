import json
import unittest
from copy import deepcopy
from pathlib import Path
from ontology import validate, relation_id, gaps, retrieve, additive_paths, call_tool, trace, review_queue, health

ROOT=Path(__file__).resolve().parents[1]
REG=json.loads((ROOT/"registry.json").read_text())
TYPES=json.loads((ROOT/"ontology/relation-types.json").read_text())["types"]
N=REG["nodes"]
E=REG["entities"]
R=json.loads((ROOT/"ontology/relations/2026-12-23-baseline.json").read_text())["records"]

class OntologyTest(unittest.TestCase):
    def test_verified_source_and_stable_id(self):
        out=validate(TYPES,R,N,E)
        self.assertEqual(len(out),3)
        for r in out:
            self.assertTrue(r["sources"][0]["source_url"].startswith("https://"))
            self.assertEqual(r["id"],relation_id(r["subject"],r["predicate"],r["object"]))
    def test_duplicate_or_bad_id(self):
        with self.assertRaises(ValueError):validate(TYPES,R+R,N,E)
        with self.assertRaises(ValueError):validate(TYPES,[dict(R[0],id="fake")],N,E)
    def test_domain_range(self):
        r=dict(R[0],predicate="supports")
        r["id"]=relation_id(r["subject"],r["predicate"],r["object"])
        with self.assertRaises(ValueError):validate(TYPES,[r],N,E)
    def test_unanchored_endpoint(self):
        r=dict(R[0],object="tech-tpu")
        r["id"]=relation_id(r["subject"],r["predicate"],r["object"])
        with self.assertRaises(ValueError):validate(TYPES,[r],N,E)
    def test_unverified_or_unknown_evidence(self):
        with self.assertRaises(ValueError):validate(TYPES,[dict(R[0],evidence_ids=["unknown"])],N,E)
        nodes=deepcopy(N)
        next(n for n in nodes if n["id"]==R[0]["evidence_ids"][0])["status"]="待核实"
        with self.assertRaises(ValueError):validate(TYPES,[R[0]],nodes,E)
    def test_wrong_claim_level(self):
        with self.assertRaises(ValueError):validate(TYPES,[dict(R[0],claim_level="research_judgment")],N,E)
    def test_query_and_gap(self):
        self.assertTrue(retrieve(REG,"NIXL")["items"])
        self.assertIsNone(retrieve(REG,id="not-present")["item"])
        self.assertTrue(retrieve(REG,id="tech-nixl")["relations"])
        self.assertIsInstance(gaps(REG)["evidence_without_entities"],list)
        self.assertTrue(call_tool(REG,"ontology_get",{"id":"tech-nixl"})["item"])
    def test_trace_explicit_no_inference(self):
        result=trace(REG,"tech-nixl",2)
        known={r["id"]:r for r in REG["ontology"]["relations"]}
        self.assertTrue(result["paths"])
        for path in result["paths"]:
            self.assertLessEqual(len(path["relation_ids"]),2)
            self.assertEqual(len(path["ids"]),len(path["relation_ids"])+1)
            for s,o,rid in zip(path["ids"],path["ids"][1:],path["relation_ids"]):
                self.assertEqual({s,o},{known[rid]["subject"],known[rid]["object"]})
        self.assertTrue(result["anchors"])
        self.assertIsNone(trace(REG,"missing")["item"])
        with self.assertRaises(ValueError):trace(REG,"tech-nixl",4)
    def test_rank_explainable_and_exact_first(self):
        result=retrieve(REG,"NIXL")
        self.assertEqual(result["items"][0]["id"],"tech-nixl")
        self.assertTrue(result["items"][0]["retrieval"]["exact_name_match"])
        self.assertIn("not a factual confidence score",result["ranking"])
    def test_review_queue_is_candidate_not_support(self):
        queues=review_queue(REG)
        # Synthetic coverage cases remain valid even as the real review queue shrinks to zero.
        fixture={"nodes":[{"id":"test-linked","kind":"trend","title":"Linked candidate"},
                          {"id":"test-gap","kind":"trend","title":"Unlinked candidate"},
                          {"id":"test-evidence","kind":"evidence","title":"Public record","status":"已核实","parent":"test-linked","source_url":"https://example.org/test","event_key":"test-event"}],
                 "entities":[],"ontology":{"relations":[]}}
        sample=review_queue(fixture)
        self.assertEqual([q["state"] for q in sample],["review_existing","research_gap"])
        self.assertEqual(sample[0]["related_verified_events"],1)
        published={r["object"] for r in REG["ontology"]["relations"] if r["predicate"] in ("supports","validates")}
        for q in queues:self.assertNotIn(q["id"],published)
        self.assertEqual(health(REG)["trends_with_related_evidence_pending_review"]+health(REG)["trends_without_direct_evidence_links"],len(queues))
        self.assertIn("queue",call_tool(REG,"ontology_review_queue",{}))
    def test_trace_anchor_evidence(self):
        result=trace(REG,"e-n-dynamo-disaggregation")
        self.assertTrue(result["relations"])
        self.assertTrue(any(c["id"]=="e-n-dynamo-disaggregation" for c in result["candidate_evidence"]))
    def test_pure_additive_guard(self):
        self.assertEqual(additive_paths([("A","ontology/relations/new.json"),("M","registry.json"),("M","tree.html")]),"ontology/relations/new.json")
        for bad in [("M","ontology/relations/old.json"),("M","entities.json"),("M","scripts/rebuild.py"),("A","nodes/new.md")]:
            with self.assertRaises(ValueError):additive_paths([("A","ontology/relations/new.json"),bad])

if __name__=="__main__":unittest.main(verbosity=2)
