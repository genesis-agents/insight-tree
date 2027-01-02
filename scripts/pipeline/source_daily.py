"""Bounded daily source metadata checks; no AI, ChatGPT, browser session or API key.

Production writes only an isolated Git branch via a non-forced fast-forward.
Candidate metadata is never a verified evidence record. A source URL can be
blocked/partial; a daily attempt is not exhaustive historical coverage.
"""
from __future__ import annotations
import sys as _sys, pathlib as _pl  # scripts/ is grouped into subfolders; make sibling groups importable
_sys.path[:0] = [str(_pl.Path(__file__).resolve().parents[1] / _d) for _d in ('core', 'guards', 'pipeline', 'tests')]
import argparse, hashlib, ipaddress, json, os, re, socket, subprocess, time
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, urljoin, urlunsplit
from urllib.request import Request, build_opener, HTTPRedirectHandler, ProxyHandler
from urllib.error import HTTPError, URLError
from urllib.robotparser import RobotFileParser
from xml.etree import ElementTree as ET
from zoneinfo import ZoneInfo
from growth_policy import collector_lanes, collector_order

TZ=ZoneInfo("America/Toronto")
HOURS=(7,10,13,16)

def due_slot(now):
    """GitHub cron often fires 30+ minutes late or skips runs. A late run takes the most recent
    slot of the same Toronto day; admit() still refuses a slot that has already run."""
    past=[h for h in HOURS if h<=now.hour]
    return f"{past[-1]:02d}:00" if past else None
BATCH=57
DOMAIN_CAP=3
SLOT_CAP=BATCH*DOMAIN_CAP
DAILY_CAP=4*SLOT_CAP
GAP=5
MAX_BYTES=750_000
UA="InsightTreeSourceCheck/1.0"
class Hold(Exception): pass
class Limit(Exception):
    def __init__(self,domain,retry=""):
        self.domain,self.retry=domain,retry
        super().__init__("HTTP 429 from "+domain)
def iso(): return datetime.now(timezone.utc).isoformat().replace("+00:00","Z")
def initial():
    return {"version":1,"halted":False,"halt_reason":None,"lease":None,"day":None,
            "sources":{},"rounds":[],"updated_at":None}

def domains_from_radar(radar):
    domains=sorted({d.lower() for g in radar["groups"] for d in g["seeds"]})
    if not domains or any(not re.fullmatch(r"[a-z0-9][a-z0-9.-]*\.[a-z]{2,63}",d) or ".." in d for d in domains):
        raise Hold("invalid radar domain")
    return domains

def admit(state,domains,day,slot,owner,pilot=False,lane_by_domain=None):
    if state["halted"] or state["lease"] is not None: raise Hold("halted or occupied")
    # "manual" is an operator-triggered run (workflow_dispatch): recorded under its own name,
    # at most once per day, and it uses one of the same four daily slots and budget.
    if not pilot and slot!="manual" and (slot not in [f"{h:02d}:00" for h in HOURS]): raise Hold("not a scheduled slot")
    if not state["day"] or state["day"]["date"]!=day:
        state["day"]={"date":day,"targets":domains,"attempts":{},"slots":[],"reserved":0,
                      "lane_by_domain":dict(lane_by_domain or {})}
    d=state["day"]
    if d["targets"]!=domains: raise Hold("radar changed mid-day; retain original snapshot pending review")
    if slot in d["slots"] or len(d["slots"])>=4: raise Hold("slot exhausted")
    # Existing same-day ledgers may predate the policy; preserve denominator
    # and attempts, initializing their lane classification once only.
    if "lane_by_domain" not in d:d["lane_by_domain"]=dict(lane_by_domain or {})
    # Keep existing 171/slot, 684/day ceilings. Above 228, reserve a
    # minimum two-request sample (robots + route) per source and allocate
    # optional redirects only from the leftover pool. No hidden fan-out.
    # A domain that answered 429 is left alone until its cooldown ends (no retry).
    cooled={x:{"status":"cooldown"} for x in domains if (state["sources"].get(x) or {}).get("cooldown_until","")>day}
    seen={**cooled,**d["attempts"]}
    remaining=len(set(domains)-set(seen))
    flexible=len(domains)>4*BATCH and not pilot
    available_slots=4-len(d["slots"])
    n=1 if pilot else min(SLOT_CAP//2,(remaining+available_slots-1)//available_slots) if flexible else BATCH
    selected=collector_order(domains,seen,state["sources"],d["lane_by_domain"],n)
    if not selected: raise Hold("no remaining daily sources")
    cap=min(SLOT_CAP, len(selected)*DOMAIN_CAP)
    if d["reserved"]+cap>DAILY_CAP:raise Hold("daily HTTP budget")
    d["reserved"]+=cap;d["slots"].append(slot)
    state["lease"]={"owner":owner,"slot":slot,"started_at":iso(),"selected":selected,
                    "requests":0,"cap":cap,"cursor":selected[0]}
    state["updated_at"]=iso()
    return state

def safe_url(value,domain):
    try:
        u=urlsplit(value)
        if u.scheme!="https" or u.username or u.password or u.port not in (None,443):return None
        if u.hostname not in (domain,"www."+domain) or len(value)>1500:return None
        return urlunsplit(("https",u.hostname,u.path or "/","",""))
    except (ValueError,TypeError): return None

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kw): return None

def http(url,headers):
    # Reject private/loopback/link-local addresses and implicit redirects.
    host=urlsplit(url).hostname
    for item in socket.getaddrinfo(host,443,type=socket.SOCK_STREAM):
        if not ipaddress.ip_address(item[4][0]).is_global: raise ValueError("non-public DNS address")
    op=build_opener(ProxyHandler({}),NoRedirect())
    req=Request(url,headers={"User-Agent":UA,"Accept":"application/rss+xml, application/atom+xml, text/html, application/xml, text/plain;q=0.8",**headers})
    try:
        with op.open(req,timeout=8) as z:
            body=z.read(MAX_BYTES+1)
            return z.status,dict(z.headers.items()),body[:MAX_BYTES],len(body)>MAX_BYTES
    except HTTPError as e:
        return e.code,dict(e.headers.items()),b"",False

class Budget:
    def __init__(self,cap,fetch=http,gap=GAP,deadline=None):
        self.cap=cap;self.count=0;self.fetch=fetch;self.gap=gap;self.last=None
        self.deadline=deadline
    def get(self,url,domain,headers=None):
        if self.count>=self.cap:raise Hold("slot HTTP budget")
        if self.deadline and time.monotonic()>self.deadline:raise Hold("slot deadline")
        if not safe_url(url,domain):raise ValueError("source URL out of scope")
        if self.last is not None:
            time.sleep(max(0,self.gap-(time.monotonic()-self.last)))
        self.count+=1
        try:
            status,h,body,truncated=self.fetch(url,headers or {})
        finally:self.last=time.monotonic()
        h={str(k).lower():str(v)[:256] for k,v in h.items()}
        if status==429: raise Limit(domain,h.get("retry-after",""))
        return status,h,body,truncated

class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True);self.items=[];self.feed_link=None;self.link=None;self.words=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="link" and "alternate" in (a.get("rel") or "").lower() and ("rss" in (a.get("type") or "") or "atom" in (a.get("type") or "")):self.feed_link=a.get("href")
        if tag=="a":self.link=a.get("href");self.words=[]
    def handle_data(self,text):
        if self.link:self.words.append(text)
    def handle_endtag(self,tag):
        if tag=="a" and self.link:
            if len(self.items)<400:self.items.append((self.link," ".join(" ".join(self.words).split())[:180],""))
            self.link=None;self.words=[]

# A homepage lists navigation (products, careers, legal) far more than events. Page links
# become candidates only when the URL looks like a dated article or a news/press/blog
# post; feed items are always articles. A newsroom link found on a homepage becomes the
# next route, so later scans read the news index instead of the navigation.
ARTICLE=re.compile(r"/(news|newsroom|press|press-?releases?|media-?center|media|blogs?|insights|articles?|stories|announcements?|updates|research/publications)/[^/?#]+|/20\d\d[/-](0[1-9]|1[0-2])|/20\d\d/",re.I)
LISTING=re.compile(r"/(page|category|categories|tag|tags|author|topics?|archive)(/|$)|[?&](page|tag|category)=",re.I)
NEWS_INDEX=re.compile(r"^/((company|about|corporate|en|en-us|us)/)?(news|newsroom|news-?room|press|press-?releases?|press-?room|media-?center|media|blog)/?$",re.I)

GENERIC=re.compile(r"^(read|learn|view|see|explore|discover|watch|download|visit|go to|more)\b|^(press releases?|news(room)?|blogs?|media|all news|latest news|events?)$",re.I)
DATED=re.compile(r"/(20\d\d)[/-]")

def is_article(url,title,kind,today=None):
    dated=DATED.search(urlsplit(url).path)
    if dated and int(dated.group(1))<(today or datetime.now(timezone.utc).date()).year-1:return False
    if kind=="feed":return True
    path=urlsplit(url).path+("?"+urlsplit(url).query if urlsplit(url).query else "")
    return (bool(ARTICLE.search(path)) and not LISTING.search(path) and len(title.split())>=2
            and not GENERIC.search(title.strip()))

def news_index(items,url,domain):
    for href,title,_ in items:
        x=safe_url(urljoin(url,href),domain) if href else None
        if x and urlsplit(x).hostname==urlsplit(url).hostname and NEWS_INDEX.match(urlsplit(x).path):return x
    return None

def extract(body,content_type,url,domain):
    items=[];feed=None;kind="page";limited=False
    if "xml" in content_type or b"<rss" in body[:300] or b"<feed" in body[:300]:
        try:
            root=ET.fromstring(body)
            for node in root.iter():
                if node.tag.split("}")[-1] not in ("item","entry"):continue
                title=link=published=""
                for child in node:
                    key=child.tag.split("}")[-1]
                    if key=="title":title=" ".join((child.text or "").split())[:180]
                    elif key=="link" and (child.get("rel") in (None,"alternate")):link=child.get("href") or (child.text or "").strip()
                    elif key in ("pubDate","published","updated","date"):published=(child.text or "")[:80]
                items.append((link,title,published))
            kind="feed"
        except ET.ParseError:pass
    if kind=="page":
        parser=Page();parser.feed(body.decode("utf-8","replace"));items=parser.items
        feed=safe_url(urljoin(url,parser.feed_link),domain) if parser.feed_link else None
        if not feed and urlsplit(url).path in ("","/"):feed=news_index(items,url,domain)
    out=[];seen=set()
    for href,title,published in items:
        x=safe_url(urljoin(url,href),domain) if href else None
        if not x or x in seen or x==url or not title or not is_article(x,title,kind):continue
        seen.add(x)
        if len(out)>=80:limited=True;break
        out.append({"url":x,"title":title,"published_hint":published})
    return kind,feed,out,limited

def scan(domain,previous,budget,domain_cap=DOMAIN_CAP):
    start=budget.count;source=dict(previous or {});candidates=[]
    route=safe_url(source.get("preferred_url") or source.get("route_url") or "https://"+domain+"/",domain)
    if not route: return source,{"status":"blocked","reason":"invalid route","requests":0},[]
    def remaining():return budget.count-start<domain_cap
    try:
        host=urlsplit(route).hostname
        robots="https://"+host+"/robots.txt"
        status,h,body,cut=budget.get(robots,domain)
        if status in (301,302,303,307,308):
            nxt=safe_url(urljoin(robots,h.get("location","")),domain)
            if not nxt or not remaining():return source,{"status":"partial","reason":"robots redirect pending","requests":budget.count-start},[]
            robots=nxt;status,h,body,cut=budget.get(robots,domain)
            if urlsplit(robots).hostname!=host:
                route=urlunsplit(("https",urlsplit(robots).hostname,urlsplit(route).path or "/","",""))
        if status not in (200,404,410) or cut:
            return source,{"status":"blocked","reason":"robots HTTP "+str(status),"requests":budget.count-start},[]
        rp=RobotFileParser()
        if status==200:rp.parse(body.decode("utf-8","replace").splitlines())
        else:rp.parse([])
        if not rp.can_fetch(UA,route):
            return source,{"status":"blocked","reason":"robots disallow","requests":budget.count-start},[]
        # A robots site-specific crawl delay can exceed global pacing.
        delay=rp.crawl_delay(UA) or rp.crawl_delay("*") or 0
        rate=rp.request_rate(UA) or rp.request_rate("*")
        if delay>GAP or (rate and (rate.requests<=0 or rate.seconds/rate.requests>GAP)):
            return source,{"status":"partial","reason":"crawl delay exceeds slot policy","requests":budget.count-start},[]
        if not remaining():return source,{"status":"partial","reason":"domain budget used by robots","requests":budget.count-start},[]
        headers={}
        if source.get("route_url")==route and source.get("digest"):
            if source.get("etag"):headers["If-None-Match"]=source["etag"]
            if source.get("modified"):headers["If-Modified-Since"]=source["modified"]
        status,h,body,cut=budget.get(route,domain,headers)
        if status in (301,302,303,307,308):
            nxt=safe_url(urljoin(route,h.get("location","")),domain)
            if nxt:
                source["preferred_url"]=nxt
            # Different host needs fresh robots policy; defer instead of fan-out.
            if not nxt or urlsplit(nxt).hostname!=urlsplit(route).hostname or not remaining() or not rp.can_fetch(UA,nxt):
                return source,{"status":"partial","reason":"content redirect pending next daily check","requests":budget.count-start},[]
            route=nxt;status,h,body,cut=budget.get(route,domain)
        if status==304 and source.get("digest"):
            return source,{"status":"unchanged","reason":"conditional response","requests":budget.count-start,"route":source.get("route_kind","page")},[]
        if status!=200:return source,{"status":"blocked" if status in (401,403,404,410) else "partial","reason":"content HTTP "+str(status),"requests":budget.count-start},[]
        kind,feed,items,limited=extract(body,h.get("content-type",""),route,domain)
        digest=hashlib.sha256(body).hexdigest()
        old=set(source.get("seen",[]));new=[]
        for item in items:
            key=hashlib.sha256(item["url"].encode()).hexdigest()
            if key not in old:new.append({**item,"domain":domain,"key":key,"disposition":"unreviewed"})
            old.add(key)
        recent=list(dict.fromkeys(source.get("seen",[])+[hashlib.sha256(i["url"].encode()).hexdigest() for i in items]))[-512:]
        changed=source.get("digest")!=digest
        source.update(route_url=route,preferred_url=feed or route,route_kind=kind,digest=digest,
                      etag=h.get("etag"),modified=h.get("last-modified"),seen=recent)
        # Only metadata, never full text. An HTML homepage is not a complete feed.
        return source,{"status":"accessed" if changed else "unchanged","reason":"metadata sample"+("; truncated" if cut or limited else ""),"requests":budget.count-start,"route":kind},new
    except Limit:raise
    except Hold:raise
    except (OSError,ValueError,URLError) as e:
        return source,{"status":"partial","reason":type(e).__name__,"requests":budget.count-start},[]

HALT_AFTER_429=2
COOLDOWN_DAYS=7

def cooldown_end(day,retry_after=""):
    """Skip a throttled domain for COOLDOWN_DAYS, or longer if Retry-After asks for it."""
    from datetime import date,timedelta
    days=COOLDOWN_DAYS
    if str(retry_after).strip().isdigit():days=max(days,-(-int(retry_after)//86400))
    return (date.fromisoformat(day)+timedelta(days=days)).isoformat()

def run_batch(state,domains,day,slot,owner,persist,fetch=http,gap=GAP,pilot=False,seconds=35*60,lane_by_domain=None):
    admit(state,domains,day,slot,owner,pilot=pilot,lane_by_domain=lane_by_domain)
    rows=[];candidates=[];lease=state["lease"]
    queue_path=f"candidates/{day}/{slot.replace(':','')}-{'pilot' if pilot else 'daily'}.json"
    def save():
        state["updated_at"]=iso()
        persist(state,queue_path,{"version":1,"date":day,"slot":slot,"role":"source-collector","candidates":candidates,"attempts":rows})
    save() # true lease commit must succeed before ANY source HTTP.
    budget=Budget(lease["cap"],fetch,gap,time.monotonic()+seconds)
    outcome="completed";limited=[]
    for idx,domain in enumerate(lease["selected"]):
        lease["cursor"]=domain
        try:
            remain=len(lease["selected"])-idx
            # Protect a two-request attempt for every still-selected domain.
            # A third request is permitted only from unused slack.
            domain_cap=min(DOMAIN_CAP,budget.cap-budget.count-2*(remain-1))
            if domain_cap<2:raise Hold("minimum source sample budget")
            src,result,new=scan(domain,state["sources"].get(domain),budget,domain_cap)
        except Limit as e:
            result={"status":"blocked","reason":"HTTP 429","retry_after":e.retry,"requests":budget.count-lease["requests"]}
            state["day"]["attempts"][domain]=result;rows.append({"domain":domain,**result})
            limited.append(domain)
            if len(limited)>=HALT_AFTER_429:
                # Several sites throttling in one run points at the runner, not one site.
                state["halted"]=True;state["halt_reason"]="source_429";outcome="429";break
            # One site's 429: never contact it again this run, cool it down, continue.
            src=dict(state["sources"].get(domain) or {})
            src["cooldown_until"]=cooldown_end(day,e.retry)
            src["last_attempt_day"]=day;state["sources"][domain]=src
            lease["requests"]=budget.count
            continue
        except Hold:
            outcome="budget";break
        src["last_attempt_day"]=day
        state["sources"][domain]=src
        state["day"]["attempts"][domain]=result;rows.append({"domain":domain,**result});candidates.extend(new)
        lease["requests"]=budget.count
        if len(rows)%5==0:save()
    state["rounds"].append({"date":day,"slot":slot,"owner":owner,"started_at":lease["started_at"],"ended_at":iso(),"outcome":outcome,"requests":budget.count,"target":len(lease["selected"]),"attempted":len(rows),"candidates":len(candidates),"queue_path":queue_path})
    state["rounds"]=state["rounds"][-120:] # older receipts remain in Git history and per-slot files
    if outcome=="429":
        # Never issue another external call, including GitHub persistence.
        # Last committed lease remains occupied. Operator must verify actual
        # termination and reconcile; local result is not a remote checkpoint.
        return state
    state["lease"]=None
    save()
    return state

def save_json(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value,ensure_ascii=False,indent=2)+"\n",encoding="utf-8");tmp.replace(path)

def projection(state):
    # Compact public UI snapshot: private working hashes are kept in state only.
    return {k:state[k] for k in ("version","halted","halt_reason","lease","day","rounds","updated_at")}

def git_persist(root,state,queue_path,queue):
    save_json(root/"collector-state.json",state);save_json(root/"collector-progress.json",projection(state));save_json(root/queue_path,queue)
    def g(*args):subprocess.run(["git","-C",str(root),*args],check=True)
    g("add","collector-state.json","collector-progress.json",queue_path);g("commit","-m","source collector checkpoint")
    # No force, retries or updates to main; a stale competing commit is rejected.
    g("push","origin","HEAD:refs/heads/control/source-crawl")

def main():
    p=argparse.ArgumentParser();p.add_argument("--radar",required=True);p.add_argument("--state-dir",required=True)
    p.add_argument("--pilot");p.add_argument("--manual",action="store_true");args=p.parse_args()
    radar_doc=json.loads(Path(args.radar).read_text())
    radar=domains_from_radar(radar_doc);root=Path(args.state_dir)
    # Radar remains unchanged; classify already admitted sources from current
    # main's registry, no new source admission and no outbound query.
    registry_path=Path(args.radar).resolve().parent.parent/"registry.json"
    lanes=collector_lanes(json.loads(registry_path.read_text()),radar_doc)
    now=datetime.now(TZ);day=now.date().isoformat();slot=due_slot(now)
    if args.pilot:
        if args.pilot not in radar:raise Hold("pilot not in formal radar")
        s=initial();domain=args.pilot
        def save(st,path,queue):save_json(root/"collector-state.json",st);save_json(root/"collector-progress.json",projection(st));save_json(root/path,queue)
        s=run_batch(s,[domain],day,"pilot","pilot",save,pilot=True,seconds=60)
        print(json.dumps({"pilot":domain,"round":s["rounds"][-1],"attempt":s["day"]["attempts"].get(domain)},ensure_ascii=False))
        if s["halted"] or s["rounds"][-1]["attempted"]!=1 or s["day"]["attempts"][domain]["status"] not in ("accessed","unchanged"):raise SystemExit(1)
        return
    if args.manual:slot="manual"
    if slot is None:print("before the first Toronto source collection slot; no source HTTP");return
    state=json.loads((root/"collector-state.json").read_text())
    # Freeze the day's target set; new admitted domains enter the next day.
    if state.get("day") and state["day"]["date"]==day:radar=state["day"]["targets"]
    try:run_batch(state,radar,day,slot,"gh-"+os.getenv("GITHUB_RUN_ID","unknown")+"-"+os.getenv("GITHUB_RUN_ATTEMPT","1"),lambda st,path,q:git_persist(root,st,path,q),lane_by_domain=lanes)
    except Hold as e: print("Skipped without source requests: "+str(e));return
    print(json.dumps(state["rounds"][-1],ensure_ascii=False))
    if state["halted"]:raise SystemExit(1)
if __name__=="__main__":main()
