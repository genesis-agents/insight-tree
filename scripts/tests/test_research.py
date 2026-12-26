"""Regression tests for the research read model and feedback lifecycle."""
import sys as _sys, pathlib as _pl  # scripts/ is grouped into subfolders; make sibling groups importable
_sys.path[:0] = [str(_pl.Path(__file__).resolve().parents[1] / _d) for _d in ('core', 'guards', 'pipeline', 'tests')]
import json
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
from research import build,page,feedback_records,stable_id
from ontology import call_tool
ROOT=Path(__file__).resolve().parents[2]
REG=json.loads((ROOT/"registry.json").read_text())
class ResearchTest(unittest.TestCase):
    def setUp(self):
        self.x=build(ROOT,REG)
    def test_rebuild_is_deterministic_and_no_fake_growth(self):
        self.assertEqual(self.x,REG["ontology"]["research"])
        self.assertEqual(self.x,build(ROOT,REG))
        self.assertEqual(len(self.x["events"]),sum(n["kind"]=="evidence" and n["status"]=="已核实" for n in REG["nodes"]))
        self.assertEqual(self.x["metrics"]["active_assertion_anchors"],sum(len(r["evidence_ids"]) for r in REG["ontology"]["relations"]))
        self.assertEqual(len({a["id"] for a in self.x["assertions"]}),len(self.x["assertions"]))
    def test_assertion_provenance_and_dates(self):
        event_by={e["id"]:e for e in self.x["events"]}
        for a in self.x["assertions"]:
            self.assertEqual(a["id"],stable_id("ast",a["relation_id"],a["evidence_id"]))
            self.assertEqual(a["evidence_id"],event_by[a["event_id"]]["evidence_id"])
            self.assertTrue(a["source_url"].startswith("https://"))
            self.assertIsNone(a["valid_from"]);self.assertIsNone(a["valid_to"])
            if a["semantic_contract"]=="legacy_unreviewed":self.assertIsNone(a["source_locator"])
            if a["state"]=="superseded":self.assertTrue(a["replacement_relation_id"])
        self.assertTrue(any(e["date_precision"]=="unspecified_or_partial" and e["event_date"] is None for e in self.x["events"]))
    def test_cursor_paging_and_snapshot_binding(self):
        a=page(self.x,"tasks",limit=3);b=page(self.x,"tasks",cursor=a["next_cursor"],limit=3)
        self.assertEqual(len(a["items"]),3)
        self.assertFalse({x["id"] for x in a["items"]}&{x["id"] for x in b["items"]})
        self.assertLessEqual(a["items"][-1]["priority"],b["items"][0]["priority"])
        with self.assertRaises(ValueError):page(self.x,"events",cursor=a["next_cursor"])
        with self.assertRaises(ValueError):page({**self.x,"snapshot":"changed"},"tasks",cursor=a["next_cursor"])
        with self.assertRaises(ValueError):page(self.x,"tasks",cursor="not-valid")
        with self.assertRaises(ValueError):page(self.x,"events",limit=51)
        r=self.x["assertions"][0];self.assertTrue(page(self.x,"assertions",target=r["relation_id"])["items"])
        self.assertEqual(call_tool(REG,"ontology_research_query",{"kind":"events","limit":2})["items"],page(self.x,"events",limit=2)["items"])
    def test_feedback_and_resolution_append_only(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);p=root/"ontology/feedback";p.mkdir(parents=True)
            resolution=root/"ontology/feedback-resolutions";resolution.mkdir()
            r={"issue":123,"kind":"gap","query":"missing evidence","referenced_ids":[],"rationale":"A specific research gap requires independent source review.","source_urls":[],"checked_date":"2026-12-23"}
            batch={"version":1,"agent":"test","base_sha":"a"*40,"records":[r]}
            (p/"test.json").write_text(json.dumps(batch))
            x=build(root,REG); self.assertEqual(x["metrics"]["feedback_receipts"],1)
            self.assertTrue(any(t["kind"]=="feedback_review" for t in x["tasks"]))
            reply={"issue":123,"disposition":"addressed","rationale":"Reviewed published outcome and linked the evidence ID.","referenced_ids":[REG["nodes"][0]["id"]],"checked_date":"2026-12-23"}
            (resolution/"test.json").write_text(json.dumps({**batch,"records":[reply]}))
            y=build(root,REG);self.assertEqual(y["metrics"]["feedback_closed"],1)
            self.assertFalse(any(t["kind"]=="feedback_review" for t in y["tasks"]))
            self.assertEqual(x["assertions"],y["assertions"])
            (resolution/"test.json").write_text(json.dumps({**batch,"records":[{**reply,"referenced_ids":[]}]}))
            with self.assertRaises(ValueError):build(root,REG)
            (resolution/"test.json").unlink()
            (p/"duplicate.json").write_text(json.dumps(batch))
            with self.assertRaises(ValueError):build(root,REG)
    def test_feedback_unknown_reference_invalid_url(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);p=root/"ontology/feedback";p.mkdir(parents=True)
            base={"issue":123,"kind":"conflict","query":"potential conflict","rationale":"Read original public material and check existing context.","referenced_ids":["unknown"],"source_urls":[],"checked_date":"2026-12-23"}
            def write(r):(p/"test.json").write_text(json.dumps({"version":1,"agent":"test","base_sha":"a"*40,"records":[r]}))
            write(base)
            with self.assertRaises(ValueError):feedback_records(root,{"valid"})
            write({**base,"referenced_ids":["valid"],"source_urls":["https://user:pass@example.org"]})
            with self.assertRaises(ValueError):feedback_records(root,{"valid"})
    def test_research_page_bounded_and_graph_first(self):
        s=(ROOT/"scripts/templates/tree-template.html").read_text()
        page=s[s.index("function ontologyPage("):s.index("function renderOperations(")]
        self.assertIn("pagedList(taskList",page);self.assertIn("pagedList(ledgerList",page)
        self.assertIn("semanticDiagram(traceOut,start)",page)
        # The graph remains the first/default workspace, and the paged ledger
        # lives in the separate events/assertions workspace instead of a left column.
        self.assertIn("[['relations','关系与溯源'],['ledger','事件与断言']",page)
        self.assertIn("sections.relations.append(",page)
        self.assertIn("sections.ledger.append(ledger)",page)
        self.assertLess(page.index("semanticDiagram(traceOut,start)"),page.index("sections.ledger.append(ledger)"))
if __name__=="__main__":unittest.main(verbosity=2)
