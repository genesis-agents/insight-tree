"""Local indexed read-model regression: no synthetic data in published registry."""
import sys as _sys, pathlib as _pl  # scripts/ is grouped into subfolders; make sibling groups importable
_sys.path[:0] = [str(_pl.Path(__file__).resolve().parents[1] / _d) for _d in ('core', 'guards', 'pipeline', 'tests')]
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from indexed_ontology import Index, build, build_file, call_tool

ROOT=Path(__file__).resolve().parents[2]
REG=json.loads((ROOT/"registry.json").read_text())
ONT=REG["ontology"]

class IndexedOntologyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory()
        cls.path=Path(cls.temp.name)/"test.sqlite"
        cls.meta=build_file(ROOT/"registry.json",cls.path)
        cls.idx=Index(cls.path)
    @classmethod
    def tearDownClass(cls):
        cls.idx.close()
        cls.temp.cleanup()
    def test_actual_parity_and_history(self):
        for e in REG["entities"]:
            self.assertEqual(self.idx.get(e["id"])["item"],e)
        for r in ONT["relations"]:
            self.assertEqual(self.idx.get(r["id"])["item"],r)
            for d,identifier in [("out",r["subject"]),("in",r["object"]),("anchor",r["evidence_ids"][0])]:
                self.assertIn(r["id"],[x["id"] for x in self.idx.neighbors(identifier,d,r["predicate"])["items"]])
        for old in ONT["superseded"]:
            r=self.idx.get(old["original"]["id"])["item"]
            self.assertEqual(r["replacement_id"],old["replacement_id"])
            self.assertEqual(r["state"],"superseded")
        self.assertEqual(self.meta["research"],ONT["research"]["metrics"])
    def test_search_cjk_exact_text_kind(self):
        for q in ("缓存","分离推理","Dynamo"):
            result=self.idx.search(q,mode="text",limit=3)
            self.assertTrue(result["items"],q)
        self.assertEqual(self.idx.search("英伟达","entity")["items"][0]["id"],"org-nvidia")
        self.assertTrue(all("aliases" in x for x in self.idx.search("Dynamo","entity",mode="text")["items"]))
        with self.assertRaises(ValueError):self.idx.search("a",mode="text")
    def test_keyset_and_filters(self):
        expected=sorted(ONT["research"]["tasks"],key=lambda t:(t["priority"],t["id"]))
        actual=[];cursor=None
        while True:
            page=self.idx.collection("tasks",limit=7,cursor=cursor)
            actual+=page["items"];cursor=page["next_cursor"]
            if not cursor:break
        self.assertEqual(actual,expected)
        p=self.idx.search("缓存",mode="text",limit=1)
        more=self.idx.search("缓存",mode="text",cursor=p["next_cursor"],limit=1)
        self.assertNotEqual(p["items"][0]["id"],more["items"][0]["id"])
        with self.assertRaises(ValueError):self.idx.search("Dynamo",cursor=p["next_cursor"])
        with self.assertRaises(ValueError):self.idx.collection("children")
        for n in REG["nodes"]:
            if n.get("parent"):
                self.assertIn(n["id"],[x["id"] for x in self.idx.collection("children",n["parent"],limit=50)["items"]])
    def test_db_readonly_and_snapshot(self):
        self.assertEqual(self.meta["snapshot"],hashlib.sha256((ROOT/"registry.json").read_bytes()).hexdigest())
        with self.assertRaises(ValueError):Index(self.path,"bad")
        import sqlite3
        with self.assertRaises(sqlite3.OperationalError):self.idx.db.execute("DELETE FROM resource")
        same=Path(self.temp.name)/"atomic.sqlite"
        build(REG,same,"old")
        with Index(same) as old:
            cursor=old.collection("tasks",limit=1)["next_cursor"]
            build(REG,same,"new")
            self.assertEqual(old.metrics()["snapshot"],"old")
            with Index(same) as new:
                with self.assertRaises(ValueError):new.collection("tasks",cursor=cursor)
    def test_query_plan_and_bounds(self):
        for sql,args in [
            ("SELECT id FROM adjacency WHERE owner=? AND direction=? AND predicate=? AND id>? ORDER BY id LIMIT ?",("x","all","","",20)),
            ("SELECT id FROM listing WHERE collection=? AND target=? AND state=? AND (priority,id)>(?,?) ORDER BY priority,id LIMIT ?",("tasks","","",-1,"",20)),
            ("SELECT id FROM term WHERE kind=? AND term=? AND id>? ORDER BY id LIMIT ?",("","foo","",20)),
            ("SELECT rowid FROM short_term WHERE kind=? AND term=? AND rowid>? ORDER BY rowid LIMIT ?",("","缓存",0,20)),
        ]:
            plan=" ".join(x[3] for x in self.idx.db.execute("EXPLAIN QUERY PLAN "+sql,args))
            self.assertIn("SEARCH",plan);self.assertNotIn("SCAN",plan)
        with self.assertRaises(ValueError):self.idx.neighbors("tech-kv-cache",limit=41)
        with self.assertRaises(ValueError):self.idx.collection("tasks",limit=51)
        self.assertEqual(call_tool(self.idx,"indexed_ontology_get",{"identifier":"org-nvidia"}),self.idx.get("org-nvidia"))
        with self.assertRaises(ValueError):call_tool(self.idx,"indexed_ontology_get",{"identifier":"org-nvidia","write":True})

if __name__=="__main__":unittest.main(verbosity=2)
