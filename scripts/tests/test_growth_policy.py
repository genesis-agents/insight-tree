import sys as _sys, pathlib as _pl
_sys.path[:0]=[str(_pl.Path(__file__).resolve().parents[1]/d) for d in ('core','pipeline','guards','tests')]
import copy,json,unittest
from collections import Counter
from growth_policy import catalog,collector_lanes,collector_order,discovery_plan
from scheduler_state import initial,reserve,close,Hold
from source_daily import initial as collector_initial,run_batch,admit,BATCH,SLOT_CAP
from layer_growth import tasks

BASE="a"*40
D="2026-12-30"
R={"root":"root","nodes":[{"id":k,"kind":"theme","title":k,"parent":"root"} for k in ("communication","ai-infrastructure","security")]}
for k,c in (("communication",12),("ai-infrastructure",5),("security",1)):
    R["nodes"] += [{"id":f"e-{k}-{i}","parent":k,"kind":"evidence","status":"已核实","event_key":f"event-{k}-{i}",
                    "source_url":"https://cloudflare.com/news" if k=="security" else "https://other.example.com/news"} for i in range(c)]
RAD={"groups":[{"id":"network","seeds":["cloudflare.com","cisco.com","other.example.com"]},
               {"id":"compute","seeds":["amd.com","intel.com"]},{"id":"research","seeds":["nist.gov","arxiv.org"]}]}
CTX={"registry":R,"radar":RAD,"base_sha":BASE}
def turn(s,day,h,role="discovery",context=CTX):
    owner=f"test-{day}-{h}-{role}"
    kw={"growth_context":context} if role in ("discovery","maintenance") else {}
    if role=="structure":kw["layer_context"]={"registry":context["registry"],"base_sha":context["base_sha"],"unit":tasks(context["registry"],context["base_sha"],s,"structure")[0]}
    if role=="synthesis":kw["synthesis_context"]={"action":"initial","cadence":"quarterly","period_start":"2026-07-01","period_end":"2026-09-30","path":"synthesis/quarterly-2026-09-30.json","base_sha":BASE}
    return reserve(s,slot=f"{day}T{h:02}:00",owner=owner,role=role,now=f"{day}T{h+5:02}:00:00Z",**kw)
def receipt(p,status="attempted",**kwargs):
    r={k:p[k] for k in ("theme","domain","lane","audit_group","window_days")}
    r.update(status=status,query="actual topical search",opened_urls=["https://example.com/news"],reason="sample only, no evidence quota",work_ids=[],deferred=[])
    if status=="not_attempted":r.update(query="",opened_urls=[])
    r.update(kwargs)
    return r
def finish(s,r=None,outcome="budget",**kwargs):
    l=s["lease"]
    if l.get("layer_plan") and outcome not in ("429","uncertain"):kwargs.setdefault("layer_receipt",{"status":"not_attempted","reason":"synthetic"})
    if l.get("synthesis_plan") and outcome not in ("429","uncertain"):kwargs.setdefault("synthesis_receipt",{"status":"not_attempted","reason":"synthetic"})
    return close(s,owner=l["owner"],now=l["started_at"],requests=20,outcome=outcome,note="local synthetic fixture",growth_receipt=r,**kwargs)

class FairGrowth(unittest.TestCase):
    def test_security_gets_first_unserved_turn_then_each_theme(self):
        s=initial(D);seen=[]
        for h in (7,10,13,16):
            s=turn(s,D,h);p=s["lease"]["growth_plan"];seen.append(p["theme"])
            s=finish(s,receipt(p));s=json.loads(json.dumps(s))
        self.assertEqual(seen,["security","ai-infrastructure","communication","security"])
        self.assertEqual(s["days"][D]["reserved"],80)
        self.assertEqual(s["growth"]["discovery_attempts"],4)
        self.assertEqual(s["growth"]["themes"]["security"]["last_lane"],"industry")
        with self.assertRaises(Hold):turn(s,D,16)
    def test_security_domains_rotate_independently(self):
        r=copy.deepcopy(R)
        r["nodes"].extend([{"id":"sec-pqc","kind":"domain","title":"PQC","parent":"security"},
                           {"id":"sec-agent","kind":"domain","title":"AI security","parent":"security"}])
        ctx={**CTX,"registry":r};s=initial(D);selected=[]
        for h in (7,10,13,16):
            s=turn(s,D,h,context=ctx);p=s["lease"]["growth_plan"]
            if p["theme"]=="security":selected.append(p["domain"])
            s=finish(s,receipt(p))
        self.assertEqual(set(selected),{"sec-pqc","sec-agent"})
    def test_all_four_turns_may_serve_research_within_daily_budget(self):
        s=initial(D)
        for h,role in [(7,"structure"),(10,"synthesis"),(13,"structure")]:s=finish(turn(s,D,h,role))
        s=turn(s,D,16);s=finish(s,receipt(s["lease"]["growth_plan"]))
        self.assertEqual(s["days"][D]["reserved"],80)
        with self.assertRaises(Hold):turn(s,D,17,"structure")
    def test_safety_no_context_no_receipt_and_wrong_theme(self):
        with self.assertRaises(Hold):reserve(initial(D),slot=D+"T07:00",owner="test-owner",role="discovery",now=D+"T12:00:00Z")
        s=turn(initial(D),D,7);p=s["lease"]["growth_plan"]
        with self.assertRaises(Hold):finish(s)
        with self.assertRaises(Hold):finish(s,receipt(p,theme="communication"))
        with self.assertRaises(Hold):finish(s,receipt(p,opened_urls=[]))
        with self.assertRaises(Hold):close(s,owner=s["lease"]["owner"],now=s["lease"]["started_at"],requests=0,outcome="budget",note="no calls",growth_receipt=receipt(p))
        self.assertIsNotNone(s["lease"])
        with self.assertRaises(Hold):turn(s,D,10)
    def test_not_attempted_does_not_advance_and_429_keeps_no_growth(self):
        s=turn(initial(D),D,7);p=s["lease"]["growth_plan"]
        s=finish(s,receipt(p,"not_attempted"))
        s=turn(s,D,10);self.assertEqual(s["lease"]["growth_plan"]["theme"],p["theme"])
        with self.assertRaises(Hold):finish(s,None,outcome="429")
        s=finish(s,None,outcome="429",previous_terminated=True,retry_after_seconds=3600)
        self.assertEqual(s["growth"]["discovery_attempts"],0)
        self.assertIsNotNone(s["cooldown_until"])
    def test_blocked_queue_isolation_and_proof_gate(self):
        s=turn(initial(D),D,7);p=s["lease"]["growth_plan"]
        item={"id":"r-blocked","reason":"build unavailable","unblock_condition":"verified full rebuild","evidence_id":"e-security-0"}
        s=finish(s,receipt(p,work_ids=[item["id"]],deferred=[item]))
        s=turn(s,D,10);p=s["lease"]["growth_plan"]
        self.assertIn(item["id"],p["excluded_work_ids"])
        with self.assertRaises(Hold):finish(s,receipt(p,work_ids=[item["id"]]))
        s=finish(s,receipt(p));s=turn(s,D,13);s=finish(s,receipt(s["lease"]["growth_plan"]))
        context={"registry":R,"base_sha":BASE,"work_id":"r-blocked",
                 "proof":{"artifact":"test-quality-sha","verification":"local synthetic check","condition":"verified full rebuild","base_sha":BASE}}
        with self.assertRaises(Hold):turn(s,D,16,"maintenance",{**context,"proof":{}})
        s=turn(s,D,16,"maintenance",context)
        self.assertEqual(s["growth"]["deferred"]["r-blocked"]["last_proof"],"test-quality-sha")
        self.assertEqual(s["growth"]["last_maintenance_attempt"],3)
        s=finish(s,{"status":"still_blocked","reason":"write budget insufficient"})
        self.assertEqual(s["growth"]["deferred"]["r-blocked"]["status"],"blocked")
        with self.assertRaises(Hold):turn(s,"2026-12-31",7,"maintenance",context)
        for h in (7,10,13):
            s=turn(s,"2026-12-31",h);s=finish(s,receipt(s["lease"]["growth_plan"]))
        with self.assertRaises(Hold):turn(s,"2026-12-31",16,"maintenance",context)
        context["proof"]["artifact"]="new-independent-check"
        s=turn(s,"2026-12-31",16,"maintenance",context);s=finish(s,{"status":"resolved","reason":"synthetic terminal check"})
        self.assertEqual(s["growth"]["deferred"]["r-blocked"]["status"],"resolved")
    def test_real_legacy_cursor_pattern_and_no_phantom_domains(self):
        s=initial(D);s["next_cursor"]="ontology:relation-ready:e-security-0:product-abc:uses:tech-xyz:r-cf:base-"+BASE+":source-checked-2026-12-30:blocked-full-rebuild;other"
        g,p=discovery_plan(s,R,RAD,BASE)
        self.assertIn("r-cf",p["excluded_work_ids"]);self.assertEqual(g["deferred"]["r-cf"]["theme"],"security")
        self.assertIn("cloudflare.com",p["approved_sources"])
        self.assertNotIn("fortinet.com",p["approved_sources"])
    def test_new_theme_independently_served_even_without_admitted_domains(self):
        r=copy.deepcopy(R);r["nodes"].append({"id":"new-theme","kind":"theme","title":"new","parent":"root"})
        g,p=discovery_plan(initial(D),r,RAD,BASE)
        self.assertEqual(p["theme"],"new-theme");self.assertEqual(p["lane"],"open");self.assertEqual(p["window_days"],7);self.assertIn(p["audit_group"],{g["id"] for g in RAD["groups"]})
        self.assertEqual(p["approved_sources"],[])

class CollectorFair(unittest.TestCase):
    def test_frozen_denominator_and_security_source_attempted_in_first_batch(self):
        domains=[f"a{i:03}.example.com" for i in range(250)]+["z-security.example.com","z-ai.example.com"]
        lanes={d:"communication" for d in domains};lanes[domains[-2]]="security";lanes[domains[-1]]="ai-infrastructure"
        s=collector_initial();admit(s,domains,D,"07:00","one",lane_by_domain=lanes)
        self.assertIn(domains[-2],s["lease"]["selected"]);self.assertEqual(len(s["lease"]["selected"]),63)
        self.assertEqual(s["day"]["targets"],domains);self.assertEqual(s["day"]["reserved"],SLOT_CAP)
    def test_unattempted_domains_go_first_next_day(self):
        domains=["a.com","b.com","z.com"];lanes=dict.fromkeys(domains,"security")
        self.assertEqual(collector_order(domains,{},{"a.com":{"last_attempt_day":D},"b.com":{"last_attempt_day":D}},lanes,1),["z.com"])
    def test_only_admitted_sources_are_assigned_and_actual_429_stops(self):
        lanes=collector_lanes(R,RAD)
        self.assertEqual(lanes["cloudflare.com"],"security");self.assertEqual(lanes["nist.gov"],"security")
        self.assertNotIn("fortinet.com",lanes)
        calls=[];saves=[]
        def fetch(url,headers):
            calls.append(url);return (429,{"Retry-After":"60"},b"",False)
        def save(s,path,q):saves.append(copy.deepcopy(s))
        s=run_batch(collector_initial(),sorted(lanes),D,"07:00","owner",save,fetch,gap=0,lane_by_domain=lanes)
        # every site throttles: halt at the second 429 (SOURCE_DAILY.md), one request each
        self.assertEqual(len(calls),2);self.assertEqual(len(saves),1)
        self.assertTrue(s["halted"]);self.assertIsNotNone(saves[-1]["lease"])
        with self.assertRaises(Exception):run_batch(saves[-1],sorted(lanes),D,"10:00","other",save,fetch,gap=0,lane_by_domain=lanes)
        self.assertEqual(len(calls),2)
if __name__=="__main__":unittest.main()
