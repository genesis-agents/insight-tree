import unittest
from copy import deepcopy
from structure_guard import changed_paths, validate

BASE = [
    {"id":"root","kind":"root","title":"Insight Tree","parent":None},
    {"id":"communication","kind":"theme","title":"通信技术","parent":"root"},
    {"id":"network","kind":"domain","title":"网络通信","parent":"communication"},
]
NODE = {"id":"new-branch","parent":"network","kind":"branch","title":"新分支","status":"结构","summary":"研究范围"}
PROP = {"version":1,"agent":"weekly-structure","base_sha":"base","date":"2026-12-22","title":"结构提案","nodes":[
    {"id":"new-branch","parent":"network","kind":"branch","definition":"定义","why_new":"区别","boundaries":"边界","research_questions":["问题"],
     "sources":[{"url":"https://example.org/a","organization":"Org A","title":"A","fact":"事实 A"},{"url":"https://example.net/b","organization":"Org B","title":"B","fact":"事实 B"}]}
]}
class GuardTest(unittest.TestCase):
    def test_pass(self):
        self.assertEqual(validate(BASE,[NODE],PROP,"base"),1)
        self.assertEqual(changed_paths([("A","nodes/new-branch.md"),("A","proposals/structure-2026-12-22-test.json"),("M","tree.html")])[0],["nodes/new-branch.md"])
    def test_existing_file_edits_blocked(self):
        for pair in [("M","nodes/network.md"),("D","nodes/network.md"),("M","entities.json"),("M",".github/workflows/quality.yml")]:
            with self.assertRaises(ValueError):
                changed_paths([("A","nodes/new-branch.md"),("A","proposals/structure-2026-12-22-test.json"),pair])
    def test_stale_base(self):
        with self.assertRaises(ValueError):validate(BASE,[NODE],PROP,"later")
    def test_duplicate(self):
        duplicate={**NODE,"title":"网络通信","kind":"domain","parent":"communication"}
        with self.assertRaises(ValueError):validate(BASE,[duplicate],PROP,"base")
    def test_wrong_hierarchy(self):
        with self.assertRaises(ValueError):validate(BASE,[{**NODE,"parent":"root"}],PROP,"base")
    def test_not_independent_sources(self):
        p=deepcopy(PROP);p["nodes"][0]["sources"][1]["organization"]="Org A"
        with self.assertRaises(ValueError):validate(BASE,[NODE],p,"base")
    def test_new_theme_needs_domains(self):
        theme={**NODE,"kind":"theme","parent":"root"}
        with self.assertRaises(ValueError):validate(BASE,[theme],PROP,"base")
if __name__=="__main__":unittest.main(verbosity=2)
