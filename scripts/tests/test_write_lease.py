import sys as _sys, pathlib as _pl  # scripts/ is grouped into subfolders; make sibling groups importable
_sys.path[:0] = [str(_pl.Path(__file__).resolve().parents[1] / _d) for _d in ('core', 'guards', 'pipeline', 'tests')]
import json, subprocess, tempfile, unittest
from pathlib import Path
from write_lease import *

BASE="a"*40; NEXT="b"*40; HEAD="c"*40
class WriteLeaseTest(unittest.TestCase):
    def test_evidence_lane_channels_share_one_lease(self):
        refs=["entity/issue-145","structure/weekly","ontology/relations-test","ops/ui-test","maint/x"]
        s=acquire(initial(),owner="writer-001",ref=refs[0],base=BASE,live_main=BASE,acquired_at="now")
        self.assertTrue(check(s,ref=refs[0],live_main=BASE,head=HEAD,merge_base=BASE))
        for i,r in enumerate(refs[1:]):
            with self.assertRaises(Hold):acquire(s,owner=f"writer-{i+2:03}",ref=r,base=BASE,live_main=BASE,acquired_at="later")
            with self.assertRaises(Hold):check(s,ref=r,live_main=BASE,head=HEAD,merge_base=BASE)
    def test_lanes_are_isolated(self):
        self.assertEqual([lane_of(r) for r in ("intake/issue-1-2-1","entity/issue-3","structure/w","maint/x","synthesis/issue-4-5-1","trends/issue-6","discovery/run-issue-7","source-admission/a")],
                         ["intake"]+["evidence"]*3+["research"]*2+["discovery"]*2)
        self.assertNotEqual(control_ref("synthesis/issue-4-5-1"),control_ref("intake/issue-1-2-1"))
        self.assertEqual(control_ref("maint/x")[0],"refs/heads/control/insight-write")
        s=acquire(initial(),owner="actions-1-1",ref="maint/x-1",base=BASE,live_main=BASE,acquired_at="now")
        # another lane merged a report and a binding: evidence proposal stays fresh
        self.assertTrue(check(s,ref="maint/x-1",live_main=NEXT,head=HEAD,merge_base=BASE,
                              changed_since_base=["synthesis/monthly-2026-12-31.json","trends/bindings/2027-01-02-x.json","discovery/runs/a.json"]))
        # a new evidence leaf or code change on main makes it stale
        for path in ("entities.json","scripts/core/rebuild.py"):
            with self.assertRaises(Hold):check(s,ref="maint/x-1",live_main=NEXT,head=HEAD,merge_base=BASE,changed_since_base=[path])
        r=acquire(initial(),owner="actions-2-1",ref="synthesis/issue-4-5-1",base=BASE,live_main=BASE,acquired_at="now")
        self.assertTrue(check(r,ref="synthesis/issue-4-5-1",live_main=NEXT,head=HEAD,merge_base=BASE,changed_since_base=["nodes/e-1.md"]))
        with self.assertRaises(Hold):check(r,ref="synthesis/issue-4-5-1",live_main=NEXT,head=HEAD,merge_base=BASE,changed_since_base=["synthesis/weekly-2027-01-03.json"])
    def test_intake_lane_is_parallel(self):
        s=initial()
        for i in range(8):
            s=acquire(s,owner=f"actions-{i}-1",ref=f"intake/issue-{i+1}-9-1",base=BASE,live_main=BASE,acquired_at="now")
        with self.assertRaises(Hold):acquire(s,owner="actions-99-1",ref="intake/issue-99-9-1",base=BASE,live_main=BASE,acquired_at="now")
        with self.assertRaises(Hold):acquire(s,owner="actions-0-2",ref="intake/issue-1-9-1",base=BASE,live_main=BASE,acquired_at="now")
        # another Agent's evidence merged first: still fresh (finish re-runs dedup on the merge)
        self.assertTrue(check(s,ref="intake/issue-2-9-1",live_main=NEXT,head=HEAD,merge_base=BASE,changed_since_base=["nodes/e-9.md","intake/issue-1.json","synthesis/a.json"]))
        # dictionary or code changed: stale
        with self.assertRaises(Hold):check(s,ref="intake/issue-2-9-1",live_main=NEXT,head=HEAD,merge_base=BASE,changed_since_base=["entities.json"])
        # the single evidence lane is unaffected by intake holders
        e=acquire(s,owner="actions-e-1x",ref="entity/issue-5",base=BASE,live_main=BASE,acquired_at="now")
        kw=dict(owner="actions-1-1",pr_ref="intake/issue-2-9-1",pr_state="closed",merged=True,merge_commit=NEXT,merged_is_ancestor=True,closed_at="t")
        r=release(s,**kw);self.assertEqual(len(r["leases"]),7);self.assertIsNone(r["lease"])
        with self.assertRaises(Hold):release(r,**kw)
    def test_stale_main_and_no_valid_lease(self):
        with self.assertRaises(Hold):acquire(initial(),owner="writer-001",ref="intake/issue-145",base=BASE,live_main=NEXT,acquired_at="now")
        with self.assertRaises(Hold):check(initial(),ref="intake/issue-145",live_main=BASE,head=HEAD,merge_base=BASE)
        s=acquire(initial(),owner="writer-001",ref="intake/issue-145",base=BASE,live_main=BASE,acquired_at="now")
        with self.assertRaises(Hold):check(s,ref="intake/issue-145",live_main=NEXT,head=HEAD,merge_base=BASE)
    def test_no_release_before_confirmed_close(self):
        s=acquire(initial(),owner="writer-001",ref="intake/issue-145",base=BASE,live_main=BASE,acquired_at="now")
        kw=dict(owner="writer-001",pr_ref="intake/issue-145",pr_state="open",merged=False,merge_commit=None,merged_is_ancestor=False,closed_at="later")
        with self.assertRaises(Hold):release(s,**kw)
        with self.assertRaises(Hold):release(s,**{**kw,"pr_state":"closed","merged":True,"merge_commit":NEXT})
        with self.assertRaises(Hold):release(s,**{**kw,"pr_state":"closed","owner":"writer-002"})
        r=release(s,**{**kw,"pr_state":"closed","merged":True,"merge_commit":NEXT,"merged_is_ancestor":True})
        self.assertIsNone(r["lease"])
        self.assertIsNotNone(acquire(r,owner="writer-002",ref="entity/issue-145",base=NEXT,live_main=NEXT,acquired_at="later")["lease"])
    def test_true_git_cas_race_offline(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); bare=root/"bare.git"; a=root/"a"; b=root/"b"
            def g(cwd,*args,ok=True):
                p=subprocess.run(["git","-C",str(cwd),*args],capture_output=True,text=True)
                if ok:self.assertEqual(p.returncode,0,p.stderr)
                return p
            g(root,"init","--bare",str(bare))
            g(root,"clone",str(bare),str(a))
            g(a,"config","user.name","test");g(a,"config","user.email","test@example.invalid")
            (a/"write-state.json").write_text(json.dumps(initial()))
            g(a,"add","write-state.json");g(a,"commit","-m","initialize isolated control state")
            g(a,"push","origin","HEAD:refs/heads/control/insight-write")
            g(root,"clone","--branch","control/insight-write",str(bare),str(b))
            g(b,"config","user.name","test");g(b,"config","user.email","test@example.invalid")
            for work,owner,ref in [(a,"writer-001","structure/weekly"),(b,"writer-002","entity/issue-145")]:
                st=acquire(initial(),owner=owner,ref=ref,base=BASE,live_main=BASE,acquired_at="now")
                (work/"write-state.json").write_text(json.dumps(st))
                g(work,"add","write-state.json");g(work,"commit","-m",owner)
            g(a,"push","origin","HEAD:refs/heads/control/insight-write")
            failure=g(b,"push","origin","HEAD:refs/heads/control/insight-write",ok=False)
            self.assertNotEqual(failure.returncode,0)
            current=json.loads(g(bare,"show","refs/heads/control/insight-write:write-state.json").stdout)
            self.assertEqual(current["lease"]["owner"],"writer-001")
    def test_actual_git_cli_admission_and_quality_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); bare=root/"bare.git"; work=root/"work"
            script=Path(__file__).resolve().parents[1]/"pipeline"/"write_lease.py"
            def g(cwd,*args,ok=True):
                p=subprocess.run(["git","-C",str(cwd),*args],capture_output=True,text=True)
                if ok:self.assertEqual(p.returncode,0,p.stderr)
                return p.stdout.strip()
            def cli(*args,ok=True):
                p=subprocess.run(["python3",str(script),*args],cwd=work,capture_output=True,text=True)
                self.assertEqual(p.returncode==0,ok,p.stderr)
                return p
            g(root,"init","--bare",str(bare))
            g(root,"clone",str(bare),str(work))
            g(work,"config","user.name","test")
            g(work,"config","user.email","test@example.invalid")
            g(work,"checkout","-b","main")
            (work/"seed").write_text("initial")
            g(work,"add","seed");g(work,"commit","-m","initial")
            base=g(work,"rev-parse","HEAD")
            g(work,"push","origin","HEAD:refs/heads/main")
            g(work,"checkout","--orphan","control/insight-write")
            g(work,"rm","-rf",".")
            (work/"writer-state.json").write_text(json.dumps(initial()))
            g(work,"add","writer-state.json");g(work,"commit","-m","control")
            g(work,"push","origin","HEAD:refs/heads/control/insight-write")
            g(work,"checkout","main")
            cli("acquire","--owner","actions-123-1","--ref","ops/ui","--base",base)
            cli("acquire","--owner","actions-124-1","--ref","intake/issue-1","--base",base,ok=False)
            g(work,"checkout","-b","ops/ui")
            (work/"seed").write_text("update");g(work,"add","seed");g(work,"commit","-m","proposal")
            cli("check","--ref","ops/ui")
            cli("check","--ref","entity/issue-2",ok=False)
            g(work,"checkout","main")
            (work/"seed").write_text("different");g(work,"add","seed");g(work,"commit","-m","unexpected main advance")
            g(work,"push","origin","HEAD:refs/heads/main")
            g(work,"checkout","ops/ui")
            cli("check","--ref","ops/ui",ok=False)
if __name__=="__main__": unittest.main()
