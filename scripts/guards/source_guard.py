#!/usr/bin/env python3
"""Protected append-only source admission. Checks provenance and scope, never claims crawl completeness."""
import sys as _sys, pathlib as _pl  # scripts/ is grouped into subfolders; make sibling groups importable
_sys.path[:0] = [str(_pl.Path(__file__).resolve().parents[1] / _d) for _d in ('core', 'guards', 'pipeline', 'tests')]
import argparse, copy, datetime as dt, json, pathlib, re, subprocess
from urllib.parse import urlsplit
ROOT=pathlib.Path(__file__).resolve().parents[2]
DOMAIN=re.compile(r"^[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?\.[a-z]{2,}$")
SHA=re.compile(r"^[a-f0-9]{40}$")
NAME=re.compile(r"^\d{4}-\d{2}-\d{2}-[a-z0-9][a-z0-9-]{0,79}\.json$")
def req(x,m):
    if not x: raise ValueError(m)
def load(p): return json.loads(p.read_text(encoding="utf-8"))
def txt(x): return isinstance(x,str) and bool(x.strip())
def day(x):
    req(isinstance(x,str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}",x),"date required")
    return dt.date.fromisoformat(x)
def seeds(radar):
    req(radar.get("version")==1,"radar v1 required")
    groups=radar.get("groups",[])
    req(len({g["id"] for g in groups})==len(groups) and bool(groups),"unique groups required")
    result={}
    for g in groups:
        a=g["seeds"]
        req(isinstance(a,list) and len(set(a))==len(a),"duplicate group domain")
        for d in a: req(isinstance(d,str) and DOMAIN.fullmatch(d) and ".." not in d,"invalid domain")
        result[g["id"]]=a
    return result
def domains(radar): return set(d for a in seeds(radar).values() for d in a)
def validate(record, radar):
    g=seeds(radar)
    req(record.get("version")==1 and record.get("kind") in {"bootstrap","incremental"},"unsupported proposal")
    req(txt(record.get("agent")) and SHA.fullmatch(record.get("base_sha","")),"agent and actual base required")
    date=day(record.get("date"))
    req(txt(record.get("limitations")),"limitations required")
    rows=record.get("candidates")
    req(isinstance(rows,list) and 1<=len(rows)<=250,"bounded candidates required")
    seen=set(); admitted=[]
    for r in rows:
        d=r.get("domain")
        req(isinstance(d,str) and DOMAIN.fullmatch(d) and ".." not in d and d not in seen,"unique valid domain")
        seen.add(d)
        req(r.get("group") in g and txt(r.get("query")) and txt(r.get("verification")),"group/query/review required")
        req(day(r.get("checked_date"))<=date,"checked date after proposal")
        state=r.get("status")
        req(state in {"admitted","held","rejected"},"invalid disposition")
        if state=="admitted":
            req(txt(r.get("role")) and txt(r.get("title")) and d in g[r["group"]],"admission role/title/radar required")
            u=urlsplit(r.get("source_url",""))
            h=(u.hostname or "").lower()
            req(u.scheme=="https" and not u.username and not u.password and (h==d or h.endswith("."+d)),"opened HTTPS evidence must match proposed domain")
            admitted.append((r["group"],d))
        else:
            req(txt(r.get("next_check")),"unadmitted candidate needs follow-up")
    if record["kind"]=="incremental":req(len(admitted)<=20,"incremental cap is 20")
    return admitted
def check_delta(old,new,proposal):
    ad=validate(proposal,new); known=domains(old)
    req(all(d not in known for _,d in ad),"existing domain cannot be admitted again")
    expected=copy.deepcopy(old)
    groups={g["id"]:g for g in expected["groups"]}
    for group,d in ad: groups[group]["seeds"].append(d)
    req(expected==new,"radar may only append reviewed domains to existing groups")
    if proposal["kind"]=="bootstrap":
        req(len(known)<200 and len(domains(new))>200,"bootstrap only from under 200 to over 200 unique domains")
    return ad
def check_all(root):
    radar=load(root/"discovery"/"radar.json")
    seen=set()
    for p in sorted((root/"discovery"/"sources").glob("*.json")):
        req(NAME.fullmatch(p.name),"invalid source audit filename")
        rec=load(p)
        req(p.name.startswith(rec.get("date","?")+"-"),"date mismatch")
        for g,d in validate(rec,radar):
            req(d not in seen,"canonical domain admitted multiple times")
            seen.add(d)
    return len(domains(radar)),len(seen)
def git(*a): return subprocess.check_output(["git",*a],cwd=ROOT,text=True).strip()
def guard():
    base=git("rev-parse","refs/remotes/origin/main")
    req(git("merge-base",base,"HEAD")==base,"latest main required")
    diff=[tuple(l.split("\t")) for l in git("diff","--name-status",base+"...HEAD").splitlines()]
    props=[p for s,p in diff if s=="A" and p.startswith("discovery/sources/") and NAME.fullmatch(pathlib.PurePosixPath(p).name)]
    req(len(props)==1,"exactly one new source audit required")
    old=json.loads(git("show",base+":discovery/radar.json"))
    new=load(ROOT/"discovery"/"radar.json");p=load(ROOT/props[0])
    req(p.get("base_sha")==base,"proposal base differs from main")
    ad=check_delta(old,new,p)
    expected={("A",props[0])} | ({("M","discovery/radar.json")} if ad else set())
    req(set(diff)==expected,"source branch may only add audit and append radar domains")
    print(f"Source gate: {len(ad)} admitted, {len(domains(new))} unique seeds; no knowledge or rule edits")
def main():
    p=argparse.ArgumentParser();p.add_argument("--guard",action="store_true");a=p.parse_args()
    count,admitted=check_all(ROOT); print(f"Source audits valid: {count} unique seeds, {admitted} admitted with review records")
    if a.guard:guard()
if __name__=="__main__":main()
