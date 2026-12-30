import sys as _sys, pathlib as _pl  # scripts/ is grouped into subfolders; make sibling groups importable
_sys.path[:0] = [str(_pl.Path(__file__).resolve().parents[1] / _d) for _d in ('core', 'guards', 'pipeline', 'tests')]
import pathlib, subprocess, tempfile, unittest
from scheduler_state import *
# Existing mutex/budget tests retain their original assertions while supplying
# an entirely synthetic, offline growth context. New tests exercise receipt
# admission directly (not through these helpers).
from scheduler_state import reserve as canonical_reserve, close as canonical_close
TEST_CONTEXT={"registry":{"root":"root","nodes":[{"id":"theme","kind":"theme","title":"Test","parent":"root"}]},
              "radar":{"groups":[{"id":"theme","seeds":["example.com"]}]},"base_sha":"a"*40}
def reserve(s,**kwargs):
    if kwargs.get("role")=="discovery":kwargs.setdefault("growth_context",TEST_CONTEXT)
    return canonical_reserve(s,**kwargs)
def close(s,**kwargs):
    p=(s.get("lease") or {}).get("growth_plan")
    if p and kwargs.get("outcome") not in ("429","uncertain"):
        kwargs.setdefault("growth_receipt",{**{k:p[k] for k in ("theme","domain","lane","audit_group","window_days")},"status":"not_attempted",
                              "query":"","opened_urls":[],"reason":"synthetic no network","work_ids":[],"deferred":[]})
    return canonical_close(s,**kwargs)
D="2026-12-25"
T="2026-12-25T12:00:00Z"
def start(s,h=7,owner="test-run-0001"):
    return reserve(s,slot=f"{D}T{h:02d}:00",owner=owner,role="discovery",now=f"{D}T{h+5:02d}:00:00Z")
class SchedulerTest(unittest.TestCase):
    def test_initial_deployment_hold(self):
        s=initial(D);s.update(halted=True,halt_reason="deployment_hold")
        with self.assertRaises(Hold): start(s)
        self.assertIsNone(s["lease"])
    def test_invalid_slot_and_budget(self):
        with self.assertRaises(Hold):
            reserve(initial(D),slot=D+"T07:00-05:00",owner="test-run-0001",role="discovery",now=T)
        s=start(initial(D))
        with self.assertRaises(Hold): close(s,owner="test-run-0001",now=T,requests=21,outcome="budget",note="overflow")
    def test_repeated_rate_limits_halt(self):
        s=initial(D)
        for i,h in enumerate((7,10,13)):
            owner=f"test-run-{i:04}"
            s=start(s,h,owner)
            s=close(s,owner=owner,now=f"{D}T{h+5:02d}:01:00Z",requests=4,outcome="429",note="request rejected",previous_terminated=True)
        self.assertTrue(s["halted"])
        with self.assertRaises(Hold): start(s,16,"test-run-9999")
    def test_manual_trial_exact_slot_and_relock(self):
        slot=D+"T18:54"; now="2026-12-25T23:54:00Z"; owner="test-manual-001"
        s=initial(D)
        with self.assertRaises(Hold):reserve(s,slot=slot,owner=owner,role="discovery",now=now)
        s["trial"]={"kind":"manual","authorization":"manual-approved-0001","allowed_slot":slot,"status":"armed","auto_retry":False}
        with self.assertRaises(Hold):reserve(s,slot=D+"T18:55",owner=owner,role="discovery",now=now)
        with self.assertRaises(Hold):reserve(s,slot=slot,owner=owner,role="discovery",now="2026-12-26T00:20:00Z")
        s=reserve(s,slot=slot,owner=owner,role="discovery",now=now)
        self.assertEqual(s["trial"]["status"],"in_progress")
        self.assertEqual(s["days"][D]["reserved"],20)
        with self.assertRaises(Hold):reserve(s,slot=slot,owner="test-manual-002",role="discovery",now=now)
        s=close(s,owner=owner,now="2026-12-25T23:58:00Z",requests=14,outcome="budget",note="one trial")
        self.assertTrue(s["halted"]);self.assertIsNone(s["lease"])
        self.assertEqual(s["trial"]["status"],"awaiting_review")
        with self.assertRaises(Hold):reserve(s,slot=slot,owner="test-manual-003",role="discovery",now=now)
    def test_scheduled_trial_cannot_run_other_slot(self):
        s=initial(D);s["trial"]={"allowed_slot":D+"T10:00","status":"armed","auto_retry":False}
        with self.assertRaises(Hold):start(s,7)
        s=start(s,10)
        self.assertEqual(s["trial"]["status"],"in_progress")
    def test_manual_trial_cannot_bypass_daily_cap(self):
        s=initial(D);s["days"][D]={"reserved":80,"slots":[D+"T07:00",D+"T10:00",D+"T13:00",D+"T16:00"]}
        s["trial"]={"kind":"manual","authorization":"manual-approved-0002","allowed_slot":D+"T18:54","status":"armed","auto_retry":False}
        with self.assertRaises(Hold):reserve(s,slot=D+"T18:54",owner="test-manual-003",role="discovery",now="2026-12-25T23:54:00Z")
    def test_mutex_no_timeout_takeover(self):
        s=start(initial(D))
        with self.assertRaises(Hold): start(s,10,"test-run-0002")
        with self.assertRaises(Hold): close(s,owner="stale-owner",now=T,requests=2,outcome="completed",note="x")
    def test_four_slots_and_no_duplicate(self):
        s=initial(D)
        for i,h in enumerate(HOURS):
            owner=f"test-run-{i:04}"
            s=start(s,h,owner)
            s=close(s,owner=owner,now=f"{D}T{h+5:02d}:03:00Z",requests=15,outcome="budget",note="partial")
        self.assertEqual(s["days"][D]["reserved"],80)
        with self.assertRaises(Hold): start(s,16,"test-run-9999")
        self.assertEqual(len(s["rounds"]),4)
    def test_cooldown_and_fail_closed(self):
        s=start(initial(D))
        with self.assertRaises(Hold): close(s,owner="test-run-0001",now=T,requests=3,outcome="429",note="limit")
        s=close(s,owner="test-run-0001",now=T,requests=3,outcome="429",note="limit",retry_after_seconds=14400,previous_terminated=True)
        with self.assertRaises(Hold): start(s,10,"test-run-0002")
        self.assertEqual(s["consecutive_429"],1)
    def test_coverage_evidence(self):
        s=start(initial(D))
        u=dict(domain="example.com",window=30,status="complete",note="sample",**{"from":"2026-11-25","to":D})
        with self.assertRaises(Hold): progress(s,owner="test-run-0001",now=T,requests=5,phase="historical",units=[u])
        u.update(status="partial")
        s=progress(s,owner="test-run-0001",now=T,requests=5,phase="historical",units=[u],cursor="page-2")
        self.assertEqual(s["coverage"]["example.com|30"]["status"],"partial")
        u.update(status="complete",enumeration_exhausted=True,audit_path="discovery/runs/2026-12-25-scan.json")
        s=progress(s,owner="test-run-0001",now=T,requests=6,phase="historical",units=[u],cursor="next")
        self.assertEqual(s["coverage"]["example.com|30"]["status"],"complete")
        with self.assertRaises(Hold): progress(s,owner="test-run-0001",now=T,requests=21,phase="scan")
    def test_git_ref_atomic_race(self):
        with tempfile.TemporaryDirectory() as d:
            def g(*a,check=True,inp=None):return subprocess.run(["git","-C",d,*a],input=inp,text=True,capture_output=True,check=check)
            g("init","-q");g("config","user.name","test");g("config","user.email","test@example.com")
            g("commit","--allow-empty","-qm","base")
            base=g("rev-parse","HEAD").stdout.strip()
            tree=g("rev-parse","HEAD^{tree}").stdout.strip()
            a=g("commit-tree",tree,"-p",base,"-m","lease-A").stdout.strip()
            b=g("commit-tree",tree,"-p",base,"-m","lease-B").stdout.strip()
            ref="refs/heads/control/insight-scheduler"
            g("update-ref",ref,base)
            self.assertEqual(g("update-ref",ref,a,base,check=False).returncode,0)
            self.assertNotEqual(g("update-ref",ref,b,base,check=False).returncode,0)
            self.assertEqual(g("rev-parse",ref).stdout.strip(),a)
if __name__=="__main__": unittest.main()
