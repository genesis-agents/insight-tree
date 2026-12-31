import sys as _sys, pathlib as _pl  # scripts/ is grouped into subfolders; make sibling groups importable
_sys.path[:0] = [str(_pl.Path(__file__).resolve().parents[1] / _d) for _d in ('core', 'guards', 'pipeline', 'tests')]
#!/usr/bin/env python3
import copy
import unittest
from discovery_guard import validate, coverage

RADAR={"version":1,"groups":[{"id":"optical","title":"Optical","seeds":["example.org","unseen.org"]}]}
SHA="a"*40
NODE={"id":"e-test","kind":"evidence","status":"已核实","event_key":"evt","source_url":"https://example.org/event","event_date":"2026-05-01"}
REG={"nodes":[NODE]}

def fixture():
    qs=[]
    for lane in ("open","industry","science","historical"):
        qs.append({"id":lane,"lane":lane,"group":"optical","window_days":365 if lane=="historical" else 30,
        "from":"2025-12-25" if lane=="historical" else "2026-11-24","to":"2026-12-24",
        "query":"actual query example","status":"completed","opened_urls":["https://example.org/event"] if lane=="open" else [],
        "candidate_ids":["c1"] if lane=="open" else [],"notes":"finite synthetic sample"})
    return {"version":1,"agent":"test","cadence":"manual","date":"2026-12-24","scan_base_sha":SHA,"base_sha":SHA,
    "queries":qs,"limitations":"synthetic test only","candidates":[{"id":"c1","title":"test","source_url":NODE["source_url"],
        "event_date":NODE["event_date"],"event_key":"evt","disposition":"published","reason":"test verified",
        "node_id":"e-test","upload_issue":1,"merge_pr":2,"next_check":""}]}

class Discovery(unittest.TestCase):
    def test_valid(self):
        self.assertTrue(validate(fixture(),RADAR,REG))
    def test_missing_lane(self):
        r=fixture(); r["queries"].pop()
        with self.assertRaises(ValueError): validate(r,RADAR,REG)
    def test_fake_publication(self):
        r=fixture(); r["candidates"][0]["node_id"]="e-missing"
        with self.assertRaises(ValueError): validate(r,RADAR,REG)
    def test_date_source_mismatch(self):
        r=fixture(); r["candidates"][0]["event_date"]="2026-05-02"
        with self.assertRaises(ValueError): validate(r,RADAR,REG)
    def test_unlinked(self):
        r=fixture(); r["queries"][0]["candidate_ids"]=[]
        with self.assertRaises(ValueError): validate(r,RADAR,REG)
    def test_held_followup(self):
        r=fixture(); r["candidates"][0]["disposition"]="held"
        with self.assertRaises(ValueError): validate(r,RADAR,REG)
    def test_partial_window_is_not_complete(self):
        r=fixture(); r["queries"][-1]["status"]="partial"
        self.assertTrue(validate(r,RADAR,REG))
        stats=coverage(RADAR,[("test",r)],"2026-12-24")
        self.assertIsNone(stats["groups"][0]["history_completed_samples"]["365"])
        self.assertEqual(stats["groups"][0]["visited_last_7d"],1)
        self.assertEqual(stats["groups"][0]["due_or_unseen"],["unseen.org"])
    def test_historical_observation_not_today_event(self):
        r=fixture()
        stats=coverage(RADAR,[("test",r)],"2026-12-24")
        self.assertEqual(stats["dispositions"]["published"],1)
        self.assertEqual(stats["groups"][0]["history_completed_samples"]["365"],"2026-12-24")
    def test_blocked_no_candidate(self):
        r=fixture(); r["queries"][0]["status"]="blocked"
        with self.assertRaises(ValueError): validate(r,RADAR,REG)
    def test_duplicate_needs_existing_node(self):
        r=fixture(); r["candidates"][0]["disposition"]="duplicate";r["candidates"][0].pop("node_id")
        with self.assertRaises(ValueError): validate(r,RADAR,REG)

class IndicatorChecks(unittest.TestCase):
    def daily(self):
        r=fixture(); r["cadence"]="daily"; r["date"]="2026-12-27"
        for q in r["queries"]: q["to"]="2026-12-27"; q["from"]="2025-12-27" if q["lane"]=="historical" else "2026-11-27"
        return r
    def check(self,i,outcome="无新数值",refs=()):
        return {"indicator":i,"outcome":outcome,"opened_urls":["https://example.org/ir"],"candidate_ids":list(refs),"note":"looked at the latest release"}
    REGQ={"nodes":[NODE],"trends":{"indicator_queue":[{"id":"a"},{"id":"b"},{"id":"c"},{"id":"d"}]}}
    def test_daily_run_must_work_the_queue(self):
        r=self.daily()
        with self.assertRaises(ValueError): validate(r,RADAR,self.REGQ)
        r["indicator_checks"]=[self.check("a"),self.check("b")]
        with self.assertRaises(ValueError): validate(r,RADAR,self.REGQ)
        r["indicator_checks"].append(self.check("c","找到数值",["c1"]))
        self.assertTrue(validate(r,RADAR,self.REGQ))
    def test_found_value_needs_candidate_and_pages(self):
        r=self.daily(); r["indicator_checks"]=[self.check("a"),self.check("b"),self.check("c","找到数值")]
        with self.assertRaises(ValueError): validate(r,RADAR,self.REGQ)
        r["indicator_checks"][2]=self.check("c"); r["indicator_checks"][1]["opened_urls"]=[]
        with self.assertRaises(ValueError): validate(r,RADAR,self.REGQ)
    def test_older_runs_unaffected(self):
        self.assertTrue(validate(fixture(),RADAR,self.REGQ))

class MarketLaneAndExpectations(unittest.TestCase):
    QREG={"nodes":[NODE],"trends":{"indicator_queue":[],"expectation_queue":[{"id":"prop:a"},{"id":"gap:b"},{"id":"stale:c"},{"id":"prop:d"}]}}
    def daily(self,market=True):
        r=fixture(); r["cadence"]="daily"; r["date"]="2026-12-28"; r["indicator_checks"]=[]
        for q in r["queries"]: q["to"]="2026-12-28"; q["from"]="2025-12-28" if q["lane"]=="historical" else "2026-11-28"
        if market:
            r["queries"].append({"id":"market","lane":"market","group":"optical","window_days":30,"from":"2026-11-28","to":"2026-12-28",
                "query":"optical acquisition OR delay OR exit 2026","status":"completed","opened_urls":[],"candidate_ids":[],"notes":"no new fact in sample"})
        return r
    def check(self,i,outcome="无新事实",refs=()):
        return {"item":i,"outcome":outcome,"opened_urls":["https://example.org/ir"],"candidate_ids":list(refs),"note":"looked at latest filings"}
    def test_daily_run_needs_market_lane_and_three_checks(self):
        r=self.daily(market=False); r["expectation_checks"]=[self.check("prop:a"),self.check("gap:b"),self.check("stale:c")]
        with self.assertRaises(ValueError): validate(r,RADAR,self.QREG)
        r=self.daily()
        with self.assertRaises(ValueError): validate(r,RADAR,self.QREG)
        r["expectation_checks"]=[self.check("prop:a"),self.check("gap:b")]
        with self.assertRaises(ValueError): validate(r,RADAR,self.QREG)
        r["expectation_checks"].append(self.check("stale:c","找到事实",["c1"]))
        self.assertTrue(validate(r,RADAR,self.QREG))
    def test_found_fact_needs_candidate_and_known_item(self):
        r=self.daily(); r["expectation_checks"]=[self.check("prop:a"),self.check("gap:b"),self.check("stale:c","找到事实")]
        with self.assertRaises(ValueError): validate(r,RADAR,self.QREG)
        r["expectation_checks"][2]=self.check("prop:zzz")
        with self.assertRaises(ValueError): validate(r,RADAR,self.QREG)
    def test_market_window_is_incremental(self):
        r=self.daily(); r["queries"][-1]["window_days"]=365; r["queries"][-1]["from"]="2025-12-28"
        r["expectation_checks"]=[self.check("prop:a"),self.check("gap:b"),self.check("stale:c")]
        with self.assertRaises(ValueError): validate(r,RADAR,self.QREG)
    def test_runs_before_start_unaffected(self):
        self.assertTrue(validate(fixture(),RADAR,self.QREG))

class StrictMarketAndFoundFacts(unittest.TestCase):
    """From 2027-01-01 the market lane and the expectation queue cannot be met with a token."""
    RADAR2={"version":1,"groups":[{"id":"optical","title":"Optical","seeds":["example.org"]},{"id":"wireless","title":"Wireless","seeds":["example.org"]}]}
    QREG=MarketLaneAndExpectations.QREG
    def make(self,groups=("optical","wireless"),opened=True):
        r=fixture(); r["cadence"]="daily"; r["date"]="2027-01-02"; r["indicator_checks"]=[]
        for q in r["queries"]: q["to"]="2027-01-02"; q["from"]="2026-01-02" if q["lane"]=="historical" else "2026-12-03"
        for i,g in enumerate(groups):
            r["queries"].append({"id":"market-"+g,"lane":"market","group":g,"window_days":30,"from":"2026-12-03","to":"2027-01-02",
                "query":g+" vendor delay OR exit OR acquisition","status":"completed","opened_urls":["https://example.org/ir"] if opened else [],
                "candidate_ids":[],"notes":"opened the investor page"})
        r["expectation_checks"]=[MarketLaneAndExpectations.check(self,"prop:a"),MarketLaneAndExpectations.check(self,"gap:b"),MarketLaneAndExpectations.check(self,"stale:c","找到事实",["c1"])]
        return r
    def test_two_market_queries_over_two_groups_with_pages(self):
        self.assertTrue(validate(self.make(),self.RADAR2,self.QREG))
        for bad in (self.make(groups=("optical",)),self.make(groups=("optical","optical")),self.make(opened=False)):
            with self.assertRaises(ValueError): validate(bad,self.RADAR2,self.QREG)
    def test_found_fact_must_be_new_in_this_run(self):
        r=self.make(); r["candidates"][0]["disposition"]="duplicate"
        with self.assertRaises(ValueError): validate(r,self.RADAR2,self.QREG)
        r=self.make(); r["candidates"][0]["disposition"]="held"; r["candidates"][0]["next_check"]="re-open filing next week"
        for k in ("node_id","upload_issue","merge_pr"): r["candidates"][0][k]=None
        self.assertTrue(validate(r,self.RADAR2,self.QREG))

if __name__=="__main__":
    unittest.main()
