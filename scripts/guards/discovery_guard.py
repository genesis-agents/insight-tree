#!/usr/bin/env python3
"""Append-only discovery audit: validates records, never asserts factual truth/recall."""
import sys as _sys, pathlib as _pl  # scripts/ is grouped into subfolders; make sibling groups importable
_sys.path[:0] = [str(_pl.Path(__file__).resolve().parents[1] / _d) for _d in ('core', 'guards', 'pipeline', 'tests')]
import argparse
import collections
import datetime as dt
import json
import pathlib
import re
import subprocess
from urllib.parse import urlsplit

ROOT = pathlib.Path(__file__).resolve().parents[2]
LANES = {"open","industry","science","historical","market"}
# From this date every daily/manual run must also search market facts (exits, delays,
# acquisitions, regulation, results) and work the expectation queue (TRENDS.md).
EXPECT_FROM = dt.date(2026,12,28)
EXPECT_OUTCOMES = {"找到事实","无新事实","来源不可达"}
MARKET_WINDOW = 90
# From this date a run cannot satisfy the market lane or the expectation queue with a token:
# market facts need >=2 queries over >=2 radar groups that each opened a page, and a
# "找到事实" check must carry a fact found in THIS run (not a duplicate already in the tree).
STRICT_FROM = dt.date(2027,1,1)
MARKET_MIN_QUERIES = 2
FOUND_DISPOSITIONS = {"published","submitted","held"}
DERIVED = {"registry.json","TREE.md","tree.html"}
# From this date every daily run must work the indicator collection queue (TRENDS.md).
INDICATOR_FROM = dt.date(2026,12,27)
INDICATOR_OUTCOMES = {"找到数值","无新数值","来源不可达"}
STATES = {"published","submitted","duplicate","held","rejected"}
SHA = re.compile(r"^[0-9a-f]{40}$")
IDENT = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9_-]{0,79}$")
FILE = re.compile(r"^\d{4}-\d{2}-\d{2}-[a-z0-9][a-z0-9-]{0,79}\.json$")

def require(cond, msg):
    if not cond:
        raise ValueError(msg)

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def date(value):
    require(isinstance(value,str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}",value), f"invalid date: {value}")
    return dt.date.fromisoformat(value)

def nonempty(value):
    return isinstance(value,str) and bool(value.strip())

def url(value):
    require(isinstance(value,str), "URL must be string")
    parsed=urlsplit(value)
    require(parsed.scheme=="https" and bool(parsed.hostname) and not parsed.username and not parsed.password,
            f"public HTTPS URL required: {value}")
    return parsed.hostname.lower().removeprefix("www.")

def posint(value):
    return type(value) is int and value > 0

def radar_groups(radar):
    require(radar.get("version")==1, "unsupported radar version")
    groups=radar.get("groups")
    require(isinstance(groups,list) and groups,"radar groups required")
    ids=set()
    for group in groups:
        ident=group.get("id")
        require(isinstance(ident,str) and IDENT.fullmatch(ident) and ident not in ids,"duplicate/invalid group")
        ids.add(ident)
        require(nonempty(group.get("title")) and isinstance(group.get("seeds"),list) and group["seeds"],
                "group title/seeds required")
        require(all(isinstance(x,str) and re.fullmatch(r"[a-z0-9.-]+\.[a-z]{2,}",x) for x in group["seeds"]),
                "seed must be a domain")
    return ids

def validate(run, radar, registry=None, root=None):
    """Historical logs can be checked structurally; new run also checks current registry and receipt."""
    groups=radar_groups(radar)
    require(run.get("version")==1,"unsupported discovery version")
    require(nonempty(run.get("agent")),"agent required")
    cadence=run.get("cadence")
    require(cadence in {"daily","manual","audit"},"invalid cadence")
    day=date(run.get("date"))
    for k in ("scan_base_sha","base_sha"):
        require(isinstance(run.get(k),str) and SHA.fullmatch(run[k]),f"actual {k} required")
    require(nonempty(run.get("limitations")),"limitations required")
    qs=run.get("queries")
    cs=run.get("candidates")
    require(isinstance(qs,list) and 1<=len(qs)<=80,"queries must have 1–80 entries")
    require(isinstance(cs,list) and len(cs)<=200,"candidates must be a bounded array")
    ids=set()
    keys=set()
    bynode={n["id"]:n for n in (registry or {}).get("nodes",[]) if n.get("kind")=="evidence" and n.get("status")=="已核实"}
    for c in cs:
        ident=c.get("id")
        require(isinstance(ident,str) and IDENT.fullmatch(ident) and ident not in ids,"duplicate/invalid candidate id")
        ids.add(ident)
        require(nonempty(c.get("title")) and nonempty(c.get("reason")),"candidate title/reason required")
        src=c.get("source_url"); url(src)
        key=(src,c.get("event_key",""))
        require(key not in keys,"duplicate source/event in audit")
        keys.add(key)
        when=c.get("event_date","")
        if when:
            require(date(when)<=day,"future event date")
        state=c.get("disposition")
        require(state in STATES,"invalid disposition")
        for k in ("upload_issue","merge_pr","gap_issue"):
            require(c.get(k) is None or posint(c[k]),f"invalid {k}")
        if state in {"published","duplicate"}:
            require(nonempty(c.get("node_id")),"published/duplicate requires evidence node")
            if registry is not None:
                require(c["node_id"] in bynode,"evidence node must be verified in registry")
        if state=="published":
            require(nonempty(c.get("event_key")) and bool(when) and posint(c.get("upload_issue"))
                    and posint(c.get("merge_pr")),"published requires dated event, upload and merge references")
            if registry is not None:
                n=bynode[c["node_id"]]
                require((n.get("event_key"),n.get("source_url"),n.get("event_date"))==(c["event_key"],src,when),
                       "published event/source/date must match current evidence")
                if root is not None:
                    rc=load(root/"intake"/f"issue-{c['upload_issue']}.json")
                    require(any(x.get("candidate_id")==c["node_id"] and x.get("event_key")==c["event_key"]
                        and x.get("decision")=="accepted_candidate" for x in rc.get("results",[])),
                        "published claim must have accepted intake receipt")
        if state=="submitted":
            require(posint(c.get("upload_issue")) and nonempty(c.get("next_check")),"submitted needs issue and follow-up")
        if state=="held":
            require(nonempty(c.get("next_check")),"held requires follow-up")
        if c.get("gap_issue"):
            require(nonempty(c.get("next_check")),"gap needs follow-up")
    qids=set(); used=set(); lanes=set(); market=[]
    for q in qs:
        ident=q.get("id")
        require(isinstance(ident,str) and IDENT.fullmatch(ident) and ident not in qids,"duplicate/invalid query id")
        qids.add(ident)
        lane=q.get("lane"); require(lane in LANES,"invalid search lane")
        lanes.add(lane)
        require(q.get("group") in groups,"unknown radar group")
        require(nonempty(q.get("query")) and nonempty(q.get("notes")),"actual query and sample/limitation notes required")
        require(q.get("status") in {"completed","partial","blocked"},"invalid query status")
        days=q.get("window_days")
        require(type(days) is int and 1<=days<=3650,"window_days required")
        if lane=="historical":
            require(days in {30,90,365},"historical query must select a rotation bucket")
        if lane=="market":
            require(days<=MARKET_WINDOW,f"market query window must be at most {MARKET_WINDOW} days (incremental, not a re-sweep)")
            market.append(q)
        start,end=date(q.get("from")),date(q.get("to"))
        require(start<=end<=day and (day-start).days<=days+1,"query interval incompatible with bucket")
        opened=q.get("opened_urls")
        require(isinstance(opened,list) and len(opened)<=80,"opened_urls must be bounded list")
        for link in opened: url(link)
        refs=q.get("candidate_ids")
        require(isinstance(refs,list) and len(refs)==len(set(refs)) and all(x in ids for x in refs),"invalid query candidate references")
        require(q.get("status")!="blocked" or not refs,"blocked query cannot report reviewed candidates")
        used.update(refs)
    require(used==ids,"every candidate must link to actual query")
    base_lanes=LANES-{"market"}
    required=(LANES if day>=EXPECT_FROM else base_lanes) if cadence in {"daily","manual"} else {"open","industry"}
    require(required<=lanes,"missing independent search lanes")
    strict=cadence in {"daily","manual"} and day>=STRICT_FROM
    if strict:
        require(len(market)>=MARKET_MIN_QUERIES and len({q["group"] for q in market})>=2,
                "market lane needs at least 2 queries over at least 2 radar groups (wireless/optical/network/...)")
        require(all(q["opened_urls"] for q in market if q["status"]!="blocked"),"every market query that ran must open at least one original page")
    checks=run.get("indicator_checks")
    if checks is not None or (cadence=="daily" and day>=INDICATOR_FROM):
        queue=((registry or {}).get("trends") or {}).get("indicator_queue")
        catalog=None
        if root is not None and (root/"metrics"/"indicators.json").exists():
            catalog={i["id"] for i in load(root/"metrics"/"indicators.json")["indicators"]}
        validate_indicator_checks(checks,ids,queue,catalog)
    expect=run.get("expectation_checks")
    if expect is not None or (cadence=="daily" and day>=EXPECT_FROM):
        queue=((registry or {}).get("trends") or {}).get("expectation_queue")
        disp={c["id"]:c.get("disposition") for c in cs} if strict else None
        validate_expectation_checks(expect,ids,queue,disp)
    return True

def validate_expectation_checks(checks,candidate_ids,queue=None,dispositions=None):
    """Each daily run looks for new public facts on queued expectation items (proposition
    criteria, report hype gaps, stale market positions). "Nothing new" is a valid outcome."""
    require(isinstance(checks,list) and len(checks)<=30,"expectation_checks must be a bounded list")
    seen=set()
    for c in checks:
        require(isinstance(c,dict) and set(c)=={"item","outcome","opened_urls","candidate_ids","note"},"expectation check fields: item,outcome,opened_urls,candidate_ids,note")
        require(isinstance(c["item"],str) and c["item"].strip() and c["item"] not in seen,"duplicate or invalid expectation item")
        seen.add(c["item"])
        require(c["outcome"] in EXPECT_OUTCOMES,"expectation outcome must be 找到事实/无新事实/来源不可达")
        require(isinstance(c["opened_urls"],list) and 1<=len(c["opened_urls"])<=20,"expectation check must list the pages actually opened")
        for link in c["opened_urls"]: url(link)
        refs=c["candidate_ids"]
        require(isinstance(refs,list) and all(x in candidate_ids for x in refs),"expectation check references unknown candidates")
        require(c["outcome"]!="找到事实" or refs,"a found fact must link to the evidence candidate that carries it")
        if dispositions is not None and c["outcome"]=="找到事实":
            require(any(dispositions.get(x) in FOUND_DISPOSITIONS for x in refs),
                    "找到事实 must link a fact found in this run (published/submitted/held); a duplicate already in the tree is 无新事实")
        require(nonempty(c["note"]),"expectation check note required")
    if queue is not None:
        due={q["id"] for q in queue}
        require(seen<=due,"expectation checks must name items from registry.trends.expectation_queue")
        need=min(3,len(due))
        require(len(seen)>=need,f"daily run must check at least {need} items from registry.trends.expectation_queue")

def validate_indicator_checks(checks,candidate_ids,queue=None,catalog=None):
    """Each daily run records which queued indicators it actually looked for, the pages it
    opened and the outcome. "Nothing new" is a valid, recorded outcome; skipping is not."""
    require(isinstance(checks,list) and len(checks)<=30,"indicator_checks must be a bounded list")
    seen=set()
    for c in checks:
        require(isinstance(c,dict) and set(c)=={"indicator","outcome","opened_urls","candidate_ids","note"},"indicator check fields: indicator,outcome,opened_urls,candidate_ids,note")
        require(isinstance(c["indicator"],str) and c["indicator"] not in seen,"duplicate or invalid indicator check")
        seen.add(c["indicator"])
        if catalog is not None: require(c["indicator"] in catalog,f"unknown indicator {c['indicator']}")
        require(c["outcome"] in INDICATOR_OUTCOMES,"indicator outcome must be 找到数值/无新数值/来源不可达")
        require(isinstance(c["opened_urls"],list) and 1<=len(c["opened_urls"])<=20,"indicator check must list the pages actually opened")
        for link in c["opened_urls"]: url(link)
        refs=c["candidate_ids"]
        require(isinstance(refs,list) and all(x in candidate_ids for x in refs),"indicator check references unknown candidates")
        require(c["outcome"]!="找到数值" or refs,"a found value must link to the evidence candidate that carries it")
        require(nonempty(c["note"]),"indicator check note required")
    if queue is not None:
        due={q["id"] for q in queue}
        need=min(3,len(due))
        require(len(seen&due)>=need,f"daily run must check at least {need} indicators from registry.trends.indicator_queue")

def read_runs(root):
    radar=load(root/"discovery"/"radar.json")
    runs=[]
    for p in sorted((root/"discovery"/"runs").glob("*.json")):
        require(FILE.fullmatch(p.name),f"invalid discovery filename {p}")
        r=load(p)
        require(p.name.startswith(r.get("date","?")+"-"),"filename date mismatch")
        validate(r,radar)
        runs.append((p,r))
    return radar,runs

def coverage(radar,runs,as_of):
    day=date(as_of)
    recent_domains={}
    history={}
    statuses=collections.Counter()
    latest={}
    for p,r in sorted(runs,key=lambda t:(t[1]["date"],str(t[0]))):
        rd=date(r["date"])
        if rd>day: continue
        for q in r["queries"]:
            for link in q["opened_urls"]:
                host=url(link)
                recent_domains[host]=max(rd,recent_domains.get(host,rd))
            if q["lane"]=="historical" and q["status"]=="completed":
                key=(q["group"],q["window_days"])
                history[key]=max(rd,history.get(key,rd))
        for c in r["candidates"]:
            statuses[c["disposition"]]+=1
            key=c.get("event_key") or c["source_url"]
            latest[key]=c
    groups=[]
    for g in radar["groups"]:
        seeds=g["seeds"]
        visits={}
        for seed in seeds:
            dates=[v for host,v in recent_domains.items() if host==seed or host.endswith("."+seed)]
            visits[seed]=max(dates).isoformat() if dates else None
        fresh=[seed for seed,v in visits.items() if v and (day-date(v)).days<7]
        groups.append({"group":g["id"],"seed_domains":len(seeds),"visited_last_7d":len(fresh),
                       "due_or_unseen":[s for s in seeds if s not in fresh],
                       "history_completed_samples":{str(w):history[(g["id"],w)].isoformat() if (g["id"],w) in history else None
                                                for w in (30,90,365)}})
    pending=[{"event_key":k,"title":c["title"],"state":c["disposition"],"next_check":c.get("next_check","")}
             for k,c in latest.items() if c["disposition"] in {"held","submitted"}]
    return {"as_of":as_of,"run_count":sum(date(r["date"])<=day for _,r in runs),
            "reviewed_candidate_observations":sum(statuses.values()),"dispositions":dict(statuses),
            "groups":groups,"pending_sample_candidates":pending,
            "boundary":"Recorded query samples and actually opened seed domains only; not global recall or proof of exhaustive historical coverage."}

def git(*args):
    return subprocess.check_output(["git",*args],cwd=ROOT,text=True).strip()

def append_guard():
    base=git("rev-parse","refs/remotes/origin/main")
    changes=[c.split("\t") for c in git("diff","--name-status","--no-renames",base+"...HEAD").splitlines()]
    # A run adds exactly one audit file. Its indicator/expectation checks feed the queues in the
    # generated registry, so the regenerated registry.json / TREE.md / tree.html may change too;
    # the quality gate rebuilds them and fails on any difference, so they cannot carry hand edits.
    added=[c for c in changes if len(c)==2 and c[0]=="A"]
    rest=[c for c in changes if c not in added]
    require(len(added)==1,"discovery run must add exactly one audit file")
    require(all(len(c)==2 and c[0]=="M" and c[1] in DERIVED for c in rest),"discovery run may otherwise only update the generated registry.json, TREE.md and tree.html")
    path=pathlib.PurePosixPath(added[0][1])
    require(str(path.parent)=="discovery/runs" and FILE.fullmatch(path.name),"invalid run path")
    require(git("merge-base",base,"HEAD")==base,"discovery branch must derive from latest main")
    run=load(ROOT/path)
    # Snapshot rule (derived.snapshot_base): other lanes may merge while the audit is written.
    from derived import snapshot_base
    require(run["base_sha"]==snapshot_base(run["base_sha"],base,("discovery",)),"audit base must be current main or a recent snapshot with no discovery change since")
    require(path.name.startswith(run["date"]+"-"),"filename date mismatch")
    validate(run,load(ROOT/"discovery"/"radar.json"),load(ROOT/"registry.json"),ROOT)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--coverage",action="store_true")
    p.add_argument("--as-of")
    p.add_argument("--append-guard",action="store_true")
    a=p.parse_args()
    radar,runs=read_runs(ROOT)
    if a.append_guard: append_guard()
    if a.coverage:
        require(a.as_of,"--coverage requires --as-of Toronto calendar date")
        print(json.dumps(coverage(radar,runs,a.as_of),ensure_ascii=False,indent=2))
    else:
        print(f"Discovery audit validated: {len(runs)} immutable run(s)")

if __name__=="__main__":
    main()
