import sys as _sys, pathlib as _pl  # scripts/ is grouped into subfolders; make sibling groups importable
_sys.path[:0] = [str(_pl.Path(__file__).resolve().parents[1] / _d) for _d in ('core', 'guards', 'pipeline', 'tests')]
import copy, json, unittest
from source_daily import *

ROBOTS=b"User-agent: *\nAllow: /\n"
PAGE=b'<link rel="alternate" type="application/rss+xml" href="/feed.xml"><a href="/news/a">New report</a>'
RSS=b'<rss><channel><item><title>New report</title><link>/news/a</link></item><item><title>Second report</title><link>/news/b</link></item></channel></rss>'
class DailyTest(unittest.TestCase):
    def test_full_227_four_rounds_and_resume(self):
        domains=[f"s{i:03}.example.com" for i in range(227)]
        s=initial();calls=[];saved=[]
        def fetch(url,headers):
            self.assertIsNotNone(saved[-1][0]["lease"])
            calls.append(url)
            return (200,{},ROBOTS,False) if url.endswith("robots.txt") else (200,{"Content-Type":"text/html"},PAGE,False)
        def save(st,path,q):saved.append((copy.deepcopy(st),path,copy.deepcopy(q)))
        for slot,n in zip(("07:00","10:00","13:00","16:00"),(57,57,57,56)):
            s=run_batch(s,domains,"2026-12-25",slot,slot,save,fetch,gap=0)
            s=json.loads(json.dumps(s)) # restart from durable JSON
            self.assertEqual(s["rounds"][-1]["attempted"],n)
            self.assertEqual(s["rounds"][-1]["candidates"],n)
            self.assertEqual(s["rounds"][-1]["requests"],n*2)
            self.assertIsNone(s["lease"])
        self.assertEqual(len(s["day"]["attempts"]),227)
        self.assertEqual(len(calls),454);self.assertEqual(len(set(calls)),454)
        self.assertEqual(s["day"]["reserved"],681)
        self.assertEqual(len(projection(s)["day"]["attempts"]),227)
        self.assertNotIn("sources",projection(s))
        self.assertTrue(all(x["disposition"]=="unreviewed" for _,_,q in saved for x in q["candidates"]))
        with self.assertRaises(Hold):admit(s,domains,"2026-12-25","16:00","duplicate")
    def test_incremental_feed_and_304(self):
        urls=[]
        def first(url,h):
            urls.append(url)
            return (200,{},ROBOTS,False) if url.endswith("robots.txt") else (200,{"Content-Type":"text/html"},PAGE,False)
        def second(url,h):
            urls.append(url)
            return (200,{},ROBOTS,False) if url.endswith("robots.txt") else (200,{"Content-Type":"application/rss+xml","ETag":"e1"},RSS,False)
        def third(url,h):
            if url.endswith("robots.txt"):return 200,{},ROBOTS,False
            self.assertEqual(h.get("If-None-Match"),"e1")
            return 304,{},b"",False
        d="example.com"
        source,a,items=scan(d,None,Budget(3,first,0))
        self.assertEqual(len(items),1);self.assertEqual(source["preferred_url"],"https://example.com/feed.xml")
        source,a,items=scan(d,source,Budget(3,second,0))
        self.assertEqual(a["route"],"feed");self.assertEqual(len(items),1);self.assertTrue(items[0]["url"].endswith("/news/b"))
        source,a,items=scan(d,source,Budget(3,third,0))
        self.assertEqual(a["status"],"unchanged");self.assertFalse(items)
    def test_navigation_is_not_a_candidate_and_newsroom_becomes_route(self):
        from datetime import date
        today=date(2027,1,2)
        self.assertTrue(is_article("https://x.com/press-releases/acme-selects-ribbon","Acme selects Ribbon","page",today))
        self.assertTrue(is_article("https://x.com/2026/12/17/launch/","Launch of new optics","page",today))
        for u,t in (("https://x.com/contact-us","Contact Us"),("https://x.com/products/foo","Foo platform for AI"),
                    ("https://x.com/blog/category/ai","AI posts here"),("https://x.com/news/media-hub","Press Releases"),
                    ("https://x.com/blog/why-x","Read the Blog"),("https://x.com/2023/09/18/old.html","An old announcement")):
            self.assertFalse(is_article(u,t,"page",today),u)
        home=b'<a href="/products">Products</a><a href="/careers">Careers</a><a href="/newsroom">Newsroom</a>'
        def fetch(url,h):
            return (200,{},ROBOTS,False) if url.endswith("robots.txt") else (200,{"Content-Type":"text/html"},home,False)
        source,a,items=scan("example.com",None,Budget(3,fetch,0))
        self.assertEqual(items,[]);self.assertEqual(source["preferred_url"],"https://example.com/newsroom")
    def test_429_is_sticky_and_no_retry(self):
        calls=[];saved=[]
        def fetch(url,h):
            calls.append(url)
            return (200,{},ROBOTS,False) if url.endswith("robots.txt") else (429,{"Retry-After":"60"},b"",False)
        def save(s,path,q):saved.append(copy.deepcopy(s))
        s=run_batch(initial(),["a.example.com","b.example.com"],"2026-12-25","07:00","a",save,fetch,gap=0)
        # Two different sites throttling in one run halts everything (runner-level limit).
        self.assertEqual(len(calls),4);self.assertTrue(s["halted"])
        self.assertEqual(s["halt_reason"],"source_429");self.assertEqual(s["rounds"][-1]["requests"],4)
        # No external checkpoint AFTER 429. The committed admission lease is
        # intentionally retained, blocking another process until reconciled.
        self.assertFalse(saved[-1]["halted"])
        self.assertIsNotNone(saved[-1]["lease"])
        self.assertEqual(len(saved),1)
        self.assertIsNotNone(s["lease"])
        with self.assertRaises(Hold):run_batch(saved[-1],["a.example.com","b.example.com"],"2026-12-26","07:00","b",save,fetch,gap=0)
        with self.assertRaises(Hold):run_batch(s,["a.example.com","b.example.com"],"2026-12-26","07:00","b",save,fetch,gap=0)
        self.assertEqual(len(calls),4)
    def test_single_site_429_cools_that_site_and_continues(self):
        calls=[];saved=[]
        def fetch(url,h):
            calls.append(url)
            if url.endswith("robots.txt"):return 200,{},ROBOTS,False
            if "a.example.com" in url:return 429,{"Retry-After":"60"},b"",False
            return 200,{"Content-Type":"text/html"},PAGE,False
        def save(st,path,q):saved.append(copy.deepcopy(st))
        doms=["a.example.com","b.example.com","c.example.com"]
        s=run_batch(initial(),doms,"2026-12-25","07:00","a",save,fetch,gap=0)
        self.assertFalse(s["halted"]);self.assertIsNone(s["lease"])
        self.assertEqual(s["sources"]["a.example.com"]["cooldown_until"],"2027-01-01")
        self.assertEqual([c for c in calls if "a.example.com" in c and not c.endswith("robots.txt")],["https://a.example.com/"])
        self.assertIn("b.example.com",s["sources"]);self.assertIn("c.example.com",s["sources"])
        calls.clear()
        s=run_batch(s,doms,"2026-12-26","07:00","b",save,fetch,gap=0)
        self.assertFalse(any("a.example.com" in c for c in calls))
        self.assertEqual(cooldown_end("2026-12-25","1209600"),"2027-01-08")
    def test_robots_block_and_rate(self):
        for content,status in [(b"User-agent: *\nDisallow: /\n","blocked"),(b"User-agent: *\nRequest-rate: 1/60\n","partial")]:
            b=Budget(3,lambda u,h:(200,{},content,False),0)
            _,a,q=scan("example.com",None,b)
            self.assertEqual(a["status"],status);self.assertEqual(b.count,1);self.assertFalse(q)
    def test_lock_and_failed_persist(self):
        domains=["example.com"];s=initial()
        admit(s,domains,"2026-12-25","07:00","1")
        with self.assertRaises(Hold):admit(s,domains,"2026-12-25","10:00","2")
        def no_http(*a):self.fail("source HTTP before committed lease")
        def crash(*a):raise OSError("Git push failed")
        with self.assertRaises(OSError):run_batch(initial(),domains,"2026-12-25","07:00","2",crash,no_http,gap=0)
    def test_same_origin_only(self):
        self.assertIsNone(safe_url("https://example.com.evil.net/a","example.com"))
        self.assertIsNone(safe_url("https://x@example.com/a","example.com"))
        self.assertIsNone(safe_url("http://example.com/a","example.com"))
        self.assertEqual(safe_url("https://www.example.com/a?x=1#y","example.com"),"https://www.example.com/a")
class LateCron(unittest.TestCase):
    def test_late_run_takes_latest_slot_of_the_day(self):
        from datetime import datetime
        from source_daily import due_slot, TZ
        t=lambda h,m=0:datetime(2026,12,25,h,m,tzinfo=TZ)
        self.assertIsNone(due_slot(t(6,59)))
        self.assertEqual([due_slot(t(7,44)),due_slot(t(12,44)),due_slot(t(17,52)),due_slot(t(23,10))],["07:00","10:00","16:00","16:00"])
class ManualRun(unittest.TestCase):
    def test_manual_slot_once_per_day_within_daily_cap(self):
        from source_daily import admit, initial, Hold
        domains=["a.org","b.org","c.org"]
        s=initial();admit(s,domains,"2026-12-26","manual","m1");s["lease"]=None
        with self.assertRaises(Hold):admit(s,domains,"2026-12-26","manual","m2")
        self.assertEqual(s["day"]["slots"],["manual"])
if __name__=="__main__":unittest.main()
