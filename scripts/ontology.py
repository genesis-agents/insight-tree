#!/usr/bin/env python3
"""Evidence-bound semantic relations, read-only knowledge retrieval and gap discovery."""
import argparse
import hashlib
import json
import os
import subprocess
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIELDS = {"id", "subject", "predicate", "object", "evidence_ids", "checked_date",
          "statement", "boundary", "verification", "claim_level"}

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def require(condition, message):
    if not condition:
        raise ValueError(message)

def relation_id(subject, predicate, obj):
    return "r-" + hashlib.sha256(f"{subject}|{predicate}|{obj}".encode()).hexdigest()[:24]

def validate(types, relations, nodes, entities):
    """Deterministic structural validation; source meaning requires independent Agent review."""
    by = {n["id"]: n for n in nodes}
    ent = {e["id"]: e for e in entities}
    require(not by.keys() & ent.keys(), "entity and node IDs overlap")
    scope = {**{i:n["kind"] for i,n in by.items()}, **{i:e["type"] for i,e in ent.items()}}
    seen = set()
    enriched = []
    for r in relations:
        require(isinstance(r, dict) and set(r) == FIELDS, "invalid relation fields")
        s, p, o = (r[k] for k in ("subject", "predicate", "object"))
        require(all(isinstance(x, str) for x in (s,p,o)), "invalid relation endpoints")
        require(s in scope and o in scope and s != o and p in types, "unknown/self relation endpoint or predicate")
        t = types[p]
        require(scope[s] in t["from"] and scope[o] in t["to"], "predicate domain/range mismatch")
        require(r["claim_level"] == t["level"], "claim level mismatch")
        require(r["id"] == relation_id(s,p,o) and r["id"] not in seen, "invalid or duplicate relation ID")
        seen.add(r["id"])
        for key in ("statement","boundary","verification"):
            require(isinstance(r[key], str) and 8 <= len(r[key].strip()) <= 2000, f"invalid {key}")
        checked = date.fromisoformat(r["checked_date"])
        require(checked.isoformat() == r["checked_date"], "invalid checked_date")
        ids = r["evidence_ids"]
        require(isinstance(ids,list) and 1 <= len(ids) <= 12 and all(isinstance(x,str) for x in ids) and len(set(ids)) == len(ids), "invalid evidence_ids")
        anchors = []
        for i in ids:
            n = by.get(i,{})
            require(n.get("kind") == "evidence" and n.get("status") == "已核实" and n.get("source_url","").startswith("https://"), "unverified/unknown evidence anchor")
            # Evidence used for a relation must contain all entity endpoints in a single anchor,
            # not just two entities seen in unrelated documents.
            actual = {e["id"] for e in n.get("resolved_entities",[])}
            require({v for v in (s,o) if v in ent} <= actual, "entity endpoints not anchored in evidence")
            if n.get("event_date") and re.fullmatch(r"\d{4}-\d{2}-\d{2}",n["event_date"]):
                require(checked >= date.fromisoformat(n["event_date"]), "checked_date precedes evidence")
            anchors.append({"id":i,"source_url":n["source_url"],"event_date":n.get("event_date") or None})
        if scope[s] == "evidence":
            require(s in ids, "evidence subject must be an anchor")
        enriched.append({**r,"sources":anchors})
    return sorted(enriched,key=lambda r:r["id"])

def build(root, nodes, entities):
    source = load(root/"ontology/relation-types.json")
    require(source.get("version")==1 and isinstance(source.get("types"),dict), "invalid ontology types")
    types = source["types"]
    records = []
    for path in sorted((root/"ontology/relations").glob("*.json")):
        batch = load(path)
        require(set(batch) in ({"version","agent","records"},{"version","agent","base_sha","records"}) and batch["version"]==1 and isinstance(batch["agent"],str) and bool(batch["agent"].strip()) and isinstance(batch["records"],list) and 1<=len(batch["records"])<=15, f"invalid relation batch {path.name}")
        if "base_sha" in batch:require(isinstance(batch["base_sha"],str) and re.fullmatch(r"[a-f0-9]{40}",batch["base_sha"]), "invalid relation base SHA")
        records.extend(batch["records"])
    return {"version":1,"relation_types":types,"relations":validate(types,records,nodes,entities)}

def additive_paths(changes):
    added = []
    for status,path in changes:
        if status=="A" and re.fullmatch(r"ontology/relations/[a-z0-9_-]+\.json",path):
            added.append(path)
        elif status=="M" and path in {"registry.json","tree.html"}:
            continue
        else:raise ValueError("non-additive relation PR: "+status+" "+path)
    require(len(added)==1,"exactly one new relation batch required")
    return added[0]

def guard_ci(root):
    """Existing required quality calls rebuild; relation PRs additionally enforce a fresh, additive diff."""
    if os.environ.get("GITHUB_ACTIONS")!="true" or not os.environ.get("GITHUB_REF_NAME","").startswith("ontology/relations-"):
        return
    def git(*args):
        return subprocess.check_output(["git","-C",str(root),*args],text=True).strip()
    subprocess.run(["git","-C",str(root),"fetch","--no-tags","origin","main:refs/remotes/origin/main"],check=True)
    base=git("rev-parse","origin/main")
    require(git("merge-base","HEAD","origin/main")==base,"stale relation PR")
    changes=[tuple(line.split("\t")) for line in git("diff","--no-renames","--name-status","origin/main","HEAD").splitlines()]
    path=additive_paths(changes)
    batch=load(root/path)
    require(batch.get("base_sha")==base,"relation batch base SHA mismatch")
    require(all(r.get("claim_level")=="source_documented" for r in batch.get("records",[])),"research judgment requires separate manual-review PR")

def gaps(registry):
    nodes, entities = registry["nodes"],registry["entities"]
    verified = [n for n in nodes if n["kind"]=="evidence" and n["status"]=="已核实"]
    supported = {r["object"] for r in registry.get("ontology",{}).get("relations",[]) if r["predicate"] in ("supports","validates")}
    covered = {e["id"] for n in verified for e in n.get("resolved_entities",[])}
    return {
        "evidence_without_entities":[n["id"] for n in verified if not n.get("resolved_entities")],
        "trends_without_explicit_support":[n["id"] for n in nodes if n["kind"]=="trend" and n["id"] not in supported],
        "entities_without_verified_evidence":[e["id"] for e in entities if e["id"] not in covered],
        "unresolved_entity_nodes":[n["id"] for n in nodes if n.get("entity_issues")],
    }

def retrieve(registry, query="", id=None, limit=20):
    require(isinstance(limit,int) and 1<=limit<=100,"limit must be 1–100")
    require(isinstance(query,str) and len(query)<=500,"invalid query")
    all_items = [{"category":"node",**n} for n in registry["nodes"]] + [{"category":"entity",**e} for e in registry["entities"]]
    labels = {x["id"]:x.get("name",x.get("title","")) for x in all_items}
    relations = registry.get("ontology",{}).get("relations",[])
    all_items += [{"category":"relation",**r,"subject_name":labels.get(r["subject"],""),"object_name":labels.get(r["object"],"")} for r in relations]
    if id is not None:
        require(isinstance(id,str),"invalid ID")
        matches=[x for x in all_items if x["id"]==id]
        if not matches:return {"item":None,"relations":[]}
        return {"item":matches[0],"relations":[r for r in relations if id in (r["subject"],r["object"],*r["evidence_ids"])]}
    tokens=query.casefold().split()
    ranked=[]
    for item in all_items:
        hay=json.dumps(item,ensure_ascii=False).casefold()
        if all(t in hay for t in tokens):
            head=" ".join(str(item.get(k,"")) for k in ("id","title","name","subject_name","object_name")).casefold()
            ranked.append((sum(t in head for t in tokens),item))
    ranked.sort(key=lambda pair:(-pair[0],pair[1]["id"]))
    return {"total":len(ranked),"items":[x for _,x in ranked[:limit]]}

TOOLS = [
    {"name":"ontology_search","description":"Search published public knowledge nodes, entities and evidence-backed relations.","inputSchema":{"type":"object","properties":{"query":{"type":"string"},"limit":{"type":"integer","minimum":1,"maximum":100}},"required":["query"],"additionalProperties":False}},
    {"name":"ontology_get","description":"Retrieve a canonical ID and associated semantic relations with source anchors.","inputSchema":{"type":"object","properties":{"id":{"type":"string"}},"required":["id"],"additionalProperties":False}},
    {"name":"ontology_gaps","description":"Identify deterministic knowledge gaps; absence does not prove a claim false.","inputSchema":{"type":"object","properties":{},"additionalProperties":False}},
]

def call_tool(registry,name,args):
    if name=="ontology_search":
        require(set(args)<= {"query","limit"} and "query" in args,"invalid search args")
        return retrieve(registry,query=args["query"],limit=args.get("limit",20))
    if name=="ontology_get":
        require(set(args)=={"id"},"invalid get args")
        return retrieve(registry,id=args["id"])
    if name=="ontology_gaps":
        require(not args,"invalid gaps args")
        return gaps(registry)
    raise ValueError("unknown tool")

def mcp(registry):
    """Minimal read-only local stdio MCP server; no writes, networking, tokens or side effects."""
    for line in sys.stdin:
        request=None
        try:
            request=json.loads(line)
            if "id" not in request:continue
            method=request["method"];params=request.get("params",{})
            if method=="initialize":
                result={"protocolVersion":"2025-06-18","capabilities":{"tools":{}},"serverInfo":{"name":"insight-tree-ontology","version":"1.0.0"}}
            elif method=="ping":result={}
            elif method=="tools/list":result={"tools":TOOLS}
            elif method=="tools/call":
                try:
                    output=call_tool(registry,params["name"],params.get("arguments",{}))
                    result={"content":[{"type":"text","text":json.dumps(output,ensure_ascii=False)}]}
                except (ValueError,TypeError,KeyError) as exc:
                    result={"isError":True,"content":[{"type":"text","text":str(exc)}]}
            else:
                print(json.dumps({"jsonrpc":"2.0","id":request["id"],"error":{"code":-32601,"message":"Method not found"}}),flush=True)
                continue
            response={"jsonrpc":"2.0","id":request["id"],"result":result}
        except (ValueError,TypeError,KeyError,AttributeError):
            response={"jsonrpc":"2.0","id":request.get("id") if isinstance(request,dict) else None,"error":{"code":-32600,"message":"Invalid request"}}
        print(json.dumps(response,ensure_ascii=False),flush=True)

def main():
    parser=argparse.ArgumentParser()
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--search");mode.add_argument("--get");mode.add_argument("--gaps",action="store_true");mode.add_argument("--mcp",action="store_true")
    parser.add_argument("--limit",type=int,default=20)
    args=parser.parse_args()
    registry=load(ROOT/"registry.json")
    if args.mcp:mcp(registry);return
    result=gaps(registry) if args.gaps else retrieve(registry,query=args.search or "",id=args.get,limit=args.limit)
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=="__main__":main()
