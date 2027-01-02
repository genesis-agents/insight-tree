#!/usr/bin/env python3
"""Evidence-bound semantic relations, read-only knowledge retrieval and gap discovery."""
import sys as _sys, pathlib as _pl  # scripts/ is grouped into subfolders; make sibling groups importable
_sys.path[:0] = [str(_pl.Path(__file__).resolve().parents[1] / _d) for _d in ('core', 'guards', 'pipeline', 'tests')]
import argparse
import hashlib
import json
import os
import subprocess
import re
import sys
from datetime import date
from pathlib import Path
from research import page as research_page

ROOT = Path(__file__).resolve().parents[2]
FIELDS = {"id", "subject", "predicate", "object", "evidence_ids", "checked_date",
          "statement", "boundary", "verification", "claim_level"}

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def require(condition, message):
    if not condition:
        raise ValueError(message)

def relation_id(subject, predicate, obj):
    return "r-" + hashlib.sha256(f"{subject}|{predicate}|{obj}".encode()).hexdigest()[:24]

# Contextual endpoint roles are not inferred from names. They are source-specific
# and must also be compatible with the canonical endpoint's declared entity type.
ROLES={
    "organization":{"organization"}, "developer":{"organization"}, "research_contributor":{"organization"},
    "software":{"technology","project","product"}, "compute_platform":{"technology","product","concept"},
    "hardware":{"technology","product","concept"}, "technical_mechanism":{"technology","concept","project","product"},
    "information_state":{"technology","concept"}, "standard":{"standard","concept","technology"},
    "product":{"product"}, "research_artifact":{"project","technology","product","concept"},
    "evaluation_target":{"project","technology","product","concept"}, "evidence":{"evidence"}, "claim":{"trend","question"},
}
MODES={"development","research_prototype","documented_operation","experiment","production","publication","standardization","planned","patent","research_judgment"}
SEMANTICS_FIELDS={"subject_role","object_role","mode","source_locator","predicate_reason"}

def validate_semantics(semantics,predicate,types,subject_type,object_type,evidence_ids=None):
    """Validate declared roles, modality, source locators and predicate fit.
    No structural validator independently proves the meaning of an original source.
    """
    require(isinstance(semantics,dict) and set(semantics)==SEMANTICS_FIELDS,"missing/invalid semantic contract")
    sr,orr,mode=(semantics[k] for k in ("subject_role","object_role","mode"))
    require(all(isinstance(x,str) for x in (sr,orr,mode)) and sr in ROLES and orr in ROLES and mode in MODES,"unknown semantic role or assertion mode")
    require(subject_type in ROLES[sr] and object_type in ROLES[orr],"semantic role incompatible with canonical entity type")
    if predicate in types:
        t=types[predicate]
        require(sr in t.get("subject_roles",[]) and orr in t.get("object_roles",[]) and mode in t.get("modes",[]),"predicate-role/mode mismatch: use precise predicate or type_review")
    # A candidate identifies a section of its own source. A published relation
    # must identify the section of each of its evidence anchors separately.
    locator=semantics["source_locator"]
    def located(v):return isinstance(v,str) and 8<=len(v.strip())<=350
    if evidence_ids is None:
        require(located(locator),"source locator requires section/page/figure")
    else:
        require(isinstance(locator,dict) and set(locator)==set(evidence_ids) and all(located(v) for v in locator.values()),"one source locator required for every evidence anchor")
    reason=semantics["predicate_reason"]
    require(isinstance(reason,str) and 25<=len(reason.strip())<=1200,"predicate selection reason required (compare narrower roles)")
    return True

def validate(types, relations, nodes, entities):
    """Deterministic structural validation; source meaning requires independent Agent review."""
    by = {n["id"]: n for n in nodes}
    ent = {e["id"]: e for e in entities}
    require(not by.keys() & ent.keys(), "entity and node IDs overlap")
    scope = {**{i:n["kind"] for i,n in by.items()}, **{i:e["type"] for i,e in ent.items()}}
    seen = set()
    enriched = []
    for r in relations:
        require(isinstance(r, dict) and set(r) in (FIELDS,FIELDS|{"semantics"}), "invalid relation fields")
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
        if "semantics" in r:
            validate_semantics(r["semantics"],p,types,scope[s],scope[o],ids)
            require(len(r["verification"].strip())>=25,"structured relation requires detailed independent verification")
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
        enriched.append({**r,"sources":anchors,"semantic_contract":"structured" if "semantics" in r else "legacy_unreviewed"})
    return sorted(enriched,key=lambda r:r["id"])

def apply_revisions(types, records, nodes, entities, batches):
    """Apply append-only, predicate-only corrections; retain retired IDs for provenance."""
    active={r["id"]:r for r in validate(types,records,nodes,entities)}
    superseded={}
    for path,batch in batches:
        require(set(batch)=={"version","agent","base_sha","checked_date","records"} and batch["version"]==1 and isinstance(batch["agent"],str) and bool(batch["agent"].strip()) and isinstance(batch["base_sha"],str) and re.fullmatch(r"[a-f0-9]{40}",batch["base_sha"]) and isinstance(batch["records"],list) and 1<=len(batch["records"])<=15,"invalid revision batch")
        checked=date.fromisoformat(batch["checked_date"])
        require(checked.isoformat()==batch["checked_date"],"invalid revision check date")
        for item in batch["records"]:
            require(isinstance(item,dict) and set(item)=={"previous_id","reason","replacement"},"invalid revision item")
            prev=item["previous_id"];replacement=item["replacement"]
            require(isinstance(prev,str) and prev in active and prev not in superseded,"revision must target a currently active relation")
            reason=item["reason"];require(isinstance(reason,str) and 20<=len(reason.strip())<=2000,"revision reason required")
            prior=active[prev]
            require("semantics" in replacement,"revision requires structured semantic contract")
            r=validate(types,[replacement],nodes,entities)[0]
            require(r["subject"]==prior["subject"] and r["object"]==prior["object"] and set(r["evidence_ids"])==set(prior["evidence_ids"]),"predicate correction cannot change endpoints or source anchors")
            require(r["predicate"]!=prior["predicate"] and r["claim_level"]==prior["claim_level"] and r["id"] not in active and r["id"] not in superseded,"revision must replace predicate with a distinct valid claim of unchanged level")
            require(r["checked_date"]==batch["checked_date"] and checked>=date.fromisoformat(prior["checked_date"]),"revision date mismatch")
            r["revision"]={"previous_id":prev,"initial_checked_date":prior.get("revision",{}).get("initial_checked_date",prior["checked_date"]),"path":path}
            superseded[prev]={"previous_id":prev,"replacement_id":r["id"],"reason":reason,"checked_date":batch["checked_date"],"path":path,"original":prior}
            del active[prev];active[r["id"]]=r
    return sorted(active.values(),key=lambda r:r["id"]), list(superseded.values())

def current_relation_id(identifier, ontology):
    mapping={r["previous_id"]:r["replacement_id"] for r in ontology.get("superseded",[])}
    while identifier in mapping:identifier=mapping[identifier]
    return identifier

def apply_confirmations(types,relations,superseded,nodes,entities,batches):
    """Append a source-level precision attestation without rewriting any fact."""
    active={r["id"]:r for r in relations}
    archived={r["previous_id"]:r["original"] for r in superseded}
    scope={**{n["id"]:n["kind"] for n in nodes},**{e["id"]:e["type"] for e in entities}}
    seen=set();audit=[]
    for path,batch in batches:
        require(set(batch)=={"version","agent","base_sha","checked_date","records"} and batch["version"]==1 and isinstance(batch["agent"],str) and batch["agent"].strip() and isinstance(batch["base_sha"],str) and re.fullmatch(r"[a-f0-9]{40}",batch["base_sha"]) and isinstance(batch["records"],list) and 1<=len(batch["records"])<=15,"invalid precision confirmation batch")
        checked=date.fromisoformat(batch["checked_date"])
        require(checked.isoformat()==batch["checked_date"],"invalid confirmation check date")
        for item in batch["records"]:
            require(isinstance(item,dict) and set(item)=={"relation_id","semantics","verification"},"invalid confirmation item")
            i=item["relation_id"];r=active.get(i) or archived.get(i)
            require(isinstance(i,str) and i not in seen and r and r.get("semantic_contract")=="legacy_unreviewed" and r["claim_level"]=="source_documented","confirmation requires unreviewed source-documented relation")
            require(checked>=date.fromisoformat(r["checked_date"]),"confirmation predates relation")
            require(isinstance(item["verification"],str) and 25<=len(item["verification"].strip())<=2000,"confirmation requires independent source verification")
            validate_semantics(item["semantics"],r["predicate"],types,scope[r["subject"]],scope[r["object"]],r["evidence_ids"])
            record={**item,"checked_date":batch["checked_date"],"agent":batch["agent"],"path":path}
            seen.add(i);audit.append(record)
            if i in active:
                active[i]={**r,"semantics":item["semantics"],"semantic_contract":"structured","precision_confirmation":{"checked_date":batch["checked_date"],"verification":item["verification"],"path":path,"agent":batch["agent"]}}
    return sorted(active.values(),key=lambda r:r["id"]),audit

def build(root, nodes, entities):
    source = load(root/"ontology/relation-types.json")
    require(source.get("version")==1 and isinstance(source.get("types"),dict), "invalid ontology types")
    types = source["types"]
    for name,t in types.items():
        require(all(isinstance(t.get(k),list) and t[k] for k in ("subject_roles","object_roles","modes")) and set(t["subject_roles"])<=ROLES.keys() and set(t["object_roles"])<=ROLES.keys() and set(t["modes"])<=MODES,"incomplete predicate semantic contract "+name)
        require(all(isinstance(t.get(k),str) and t[k].strip() for k in ("definition","excludes")),"missing predicate definition/exclusions "+name)
    records = []
    batches = []
    for path in sorted((root/"ontology/relations").glob("*.json")):
        batch = load(path)
        require(set(batch) in ({"version","agent","records"},{"version","agent","base_sha","records"}) and batch["version"]==1 and isinstance(batch["agent"],str) and bool(batch["agent"].strip()) and isinstance(batch["records"],list) and 1<=len(batch["records"])<=15, f"invalid relation batch {path.name}")
        if "base_sha" in batch:require(isinstance(batch["base_sha"],str) and re.fullmatch(r"[a-f0-9]{40}",batch["base_sha"]), "invalid relation base SHA")
        records.extend(batch["records"])
        batches.append({"path":str(path.relative_to(root)),"agent":batch["agent"],"checked_date":max(r["checked_date"] for r in batch["records"]),"relation_ids":[r["id"] for r in batch["records"]]})
    revisions=[(str(path.relative_to(root)),load(path)) for path in sorted((root/"ontology/revisions").glob("*.json"))]
    relations,superseded=apply_revisions(types,records,nodes,entities,revisions)
    confirmations=[(str(path.relative_to(root)),load(path)) for path in sorted((root/"ontology/confirmations").glob("*.json"))]
    relations,confirmed=apply_confirmations(types,relations,superseded,nodes,entities,confirmations)
    out={"version":1,"relation_types":types,"relations":relations,"batches":batches,"precision_confirmations":confirmed}
    if superseded:
        out["superseded"]=superseded
        for b in batches:b["relation_ids"]=[current_relation_id(i,out) for i in b["relation_ids"]]
    out["precision_queue"]=[{"id":r["id"],"state":"legacy_unreviewed","predicate":r["predicate"],"evidence_ids":r["evidence_ids"]} for r in relations if r["semantic_contract"]=="legacy_unreviewed"]
    return out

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
    if os.environ.get("GITHUB_ACTIONS")!="true":return
    branch=os.environ.get("GITHUB_REF_NAME","")
    if not branch.startswith(("ontology/relations-","ontology/precision-","ontology/confirm-")):return
    def git(*args):
        return subprocess.check_output(["git","-C",str(root),*args],text=True).strip()
    subprocess.run(["git","-C",str(root),"fetch","--no-tags","origin","main:refs/remotes/origin/main"],check=True)
    base=git("rev-parse","origin/main")
    require(git("merge-base","HEAD","origin/main")==base,"stale relation PR")
    changes=[tuple(line.split("\t")) for line in git("diff","--no-renames","--name-status","origin/main","HEAD").splitlines()]
    if branch.startswith("ontology/confirm-"):
        added=[p for st,p in changes if st=="A" and re.fullmatch(r"ontology/confirmations/[a-z0-9_-]+\.json",p)]
        require(len(added)==1 and all((st=="A" and p==added[0]) or (st=="M" and p in {"registry.json","tree.html"}) for st,p in changes),"confirmation PR must be pure additive")
        batch=load(root/added[0])
        require(batch.get("base_sha")==base,"stale confirmation base")
        # New confirmations must target active legacy relations on main, not retired IDs.
        from derived import registry_at
        prior=registry_at(base)["ontology"]
        active={r["id"] for r in prior["relations"] if r.get("semantic_contract")=="legacy_unreviewed" and r["claim_level"]=="source_documented"}
        require(all(r.get("relation_id") in active for r in batch["records"]),"confirmation needs active legacy source-documented relation")
        return
    if branch.startswith("ontology/precision-"):
        paths=[p for st,p in changes if st=="A" and re.fullmatch(r"ontology/revisions/[a-z0-9_-]+\.json",p)]
        require(len(paths)==1 and load(root/paths[0]).get("base_sha")==base,"precision review requires fresh revision batch")
        # This is a manual-review branch, never the pure-additive auto-merge channel.
        return
    path=additive_paths(changes)
    batch=load(root/path)
    require(batch.get("base_sha")==base,"relation batch base SHA mismatch")
    require(all(r.get("claim_level")=="source_documented" for r in batch.get("records",[])),"research judgment requires separate manual-review PR")
    require(all("semantics" in r for r in batch.get("records",[])),"new relations require structured semantic contracts")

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

def evidence_links(registry, identifier):
    """Find navigational evidence links. These are NOT assertions that evidence supports a claim."""
    by={n["id"]:n for n in registry["nodes"]}
    target=by.get(identifier,{})
    found=[]
    for n in registry["nodes"]:
        if n.get("kind")!="evidence" or n.get("status")!="已核实":continue
        reasons=[]
        if n["id"]==identifier:reasons.append("self")
        if n.get("parent")==identifier:reasons.append("parent")
        if identifier in n.get("related",[]) or n["id"] in target.get("related",[]):reasons.append("related")
        if identifier in {e["id"] for e in n.get("resolved_entities",[])}:reasons.append("entity_reference")
        if reasons:
            found.append({"id":n["id"],"title":n["title"],"source_url":n["source_url"],"source_type":n.get("source_type"),"event_date":n.get("event_date") or None,"reasons":reasons})
    return sorted(found,key=lambda n:(n["event_date"] or "",n["id"]),reverse=True)

def review_queue(registry):
    """Prioritize actual related evidence for pending trend review, never infer new support."""
    supported={r["object"] for r in registry.get("ontology",{}).get("relations",[]) if r["predicate"] in ("supports","validates")}
    queue=[]
    for n in registry["nodes"]:
        if n["kind"]!="trend" or n["id"] in supported:continue
        links=evidence_links(registry,n["id"])
        # Distinct event keys, not counts of URLs or navigation edges.
        by={e["id"]:e for e in registry["nodes"]}
        events={by[e["id"]].get("event_key") for e in links}
        events.discard(None);events.discard("")
        queue.append({"id":n["id"],"title":n["title"],"related_verified_events":len(events),
                      "candidate_evidence":links,"state":"review_existing" if links else "research_gap"})
    return sorted(queue,key=lambda x:(-x["related_verified_events"],x["id"]))

def health(registry):
    relations=registry.get("ontology",{}).get("relations",[])
    verified=[n for n in registry["nodes"] if n["kind"]=="evidence" and n.get("status")=="已核实"]
    anchored={i for r in relations for i in r["evidence_ids"]}
    endpoints={i for r in relations for i in (r["subject"],r["object"])}
    queues=review_queue(registry)
    return {"verified_evidence":len(verified),"evidence_with_relations":len(anchored),
            "entities_with_relations":sum(e["id"] in endpoints for e in registry["entities"]),
            "trends_with_related_evidence_pending_review":sum(bool(q["candidate_evidence"]) for q in queues),
            "trends_without_direct_evidence_links":sum(not q["candidate_evidence"] for q in queues)}

def trace(registry, identifier, depth=2, limit=40):
    """Bounded exploration of published directed relation paths; no transitive inference."""
    require(type(depth) is int and 1<=depth<=3,"depth must be 1–3")
    require(type(limit) is int and 1<=limit<=100,"limit must be 1–100")
    require(isinstance(identifier,str),"invalid ID")
    items={n["id"]:n for n in registry["nodes"]}
    items.update({e["id"]:e for e in registry["entities"]})
    relations=registry.get("ontology",{}).get("relations",[])
    rel_by={r["id"]:r for r in relations}
    requested=identifier
    identifier=current_relation_id(identifier,registry.get("ontology",{}))
    if identifier not in items and identifier not in rel_by:return {"item":None,"paths":[],"relations":[],"candidate_evidence":[],"anchors":[]}
    root=rel_by.get(identifier,items.get(identifier))
    selected={}
    frontier=[(identifier,[identifier],[])]
    seen={identifier}
    paths=[]
    if identifier in rel_by:
        r=rel_by[identifier];selected[identifier]=r
        frontier=[(i,[i],[]) for i in (r["subject"],r["object"])]
        seen.update((r["subject"],r["object"]))
    # Reachable neighborhood across actual relation edges. Traversal may go against
    # direction, but each edge retains its original subject/predicate/object.
    for hop in range(depth):
        nxt=[]
        for current,path,edge_ids in frontier:
            for r in sorted(relations,key=lambda x:x["id"]):
                if current not in (r["subject"],r["object"]):continue
                if len(selected)>=limit and r["id"] not in selected:continue
                selected[r["id"]]=r
                other=r["object"] if r["subject"]==current else r["subject"]
                if other in seen:continue
                seen.add(other)
                new_path=path+[other];new_edges=edge_ids+[r["id"]]
                paths.append({"ids":new_path,"relation_ids":new_edges})
                nxt.append((other,new_path,new_edges))
        frontier=nxt
        if not frontier:break
    # Evidence node may anchor entity-to-entity relations without being an endpoint.
    for r in relations:
        if identifier in r["evidence_ids"] and len(selected)<limit:selected[r["id"]]=r
    anchors={a["id"]:a for r in selected.values() for a in r["sources"]}
    return {"item":root,"superseded_from":requested if requested!=identifier else None,"paths":paths,"relations":list(selected.values()),"anchors":list(anchors.values()),
            "candidate_evidence":evidence_links(registry,identifier)[:limit],
            "notice":"Paths show explicit relations only; navigation links are candidates for review, not proof of support. No inferred edges."}

def retrieve(registry, query="", id=None, limit=20):
    require(type(limit) is int and 1<=limit<=100,"limit must be 1–100")
    require(isinstance(query,str) and len(query)<=500,"invalid query")
    all_items=[{"category":"node",**n} for n in registry["nodes"]]+[{"category":"entity",**e} for e in registry["entities"]]
    labels={x["id"]:x.get("name",x.get("title","")) for x in all_items}
    relations=registry.get("ontology",{}).get("relations",[])
    all_items += [{"category":"relation",**r,"subject_name":labels.get(r["subject"],""),"object_name":labels.get(r["object"],"")} for r in relations]
    if id is not None:
        require(isinstance(id,str),"invalid ID")
        requested=id
        id=current_relation_id(id,registry.get("ontology",{}))
        matches=[x for x in all_items if x["id"]==id]
        if not matches:return {"item":None,"relations":[]}
        return {"item":matches[0],"superseded_from":requested if requested!=id else None,"relations":[r for r in relations if id in (r["id"],r["subject"],r["object"],*r["evidence_ids"])]}
    query=query.casefold().strip()
    tokens=query.split()
    ranked=[]
    for item in all_items:
        names=[str(item.get(k,"")) for k in ("id","title","name","subject_name","object_name")]+item.get("aliases",[])
        head=" ".join(names).casefold()
        hay=" ".join([head]+[str(item.get(k,"")) for k in ("summary","tags","source_url","source_type","statement","predicate","boundary","verification","resolved_entities")]).casefold()
        if not all(t in hay for t in tokens):continue
        exact=int(bool(query) and query in {n.casefold() for n in names})
        title_hits=sum(t in head for t in tokens)
        kind=item.get("kind")
        if item["category"]=="relation":
            provenance="explicit_source_relation" if item["claim_level"]=="source_documented" else "research_judgment"
            anchor_ids=item["evidence_ids"]
            event_dates=[x.get("event_date") for x in item["sources"]]
        elif kind=="evidence" and item.get("status")=="已核实":
            provenance="verified_source_record";anchor_ids=[item["id"]];event_dates=[item.get("event_date")]
        elif item["category"]=="entity":
            provenance="canonical_entity";links=evidence_links(registry,item["id"]);anchor_ids=[e["id"] for e in links];event_dates=[e["event_date"] for e in links]
        else:
            provenance="research_or_structure";anchor_ids=[];event_dates=[]
        # Source/date are tie breakers after textual relevance; they are not truth scores.
        dates=[d for d in event_dates if isinstance(d,str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}",d)]
        latest=max(dates,default=None)
        priority={"verified_source_record":3,"explicit_source_relation":3,"canonical_entity":2,"research_judgment":1,"research_or_structure":0}[provenance]
        date_rank=int(latest.replace("-","")) if latest else 0
        explanation={"exact_name_match":bool(exact),"name_token_matches":title_hits,"provenance":provenance,
                     "anchor_ids":anchor_ids,"latest_precise_event_date":latest}
        ranked.append(((-exact,-title_hits,-priority,-date_rank,item["id"]),{**item,"retrieval":explanation}))
    ranked.sort(key=lambda x:x[0])
    return {"total":len(ranked),"items":[x for _,x in ranked[:limit]],
            "ranking":"exact name/alias, name-token relevance, source-backed record class, precise event-date tie-breaker, stable ID; not a factual confidence score"}

TOOLS = [
    {"name":"ontology_research_query","description":"Page through research events, source assertion anchors, evidence gaps and reviewed public feedback. Not a factual confidence score.","inputSchema":{"type":"object","properties":{"kind":{"enum":["events","assertions","tasks","feedback"]},"target":{"type":"string"},"state":{"type":"string"},"cursor":{"type":"string"},"limit":{"type":"integer","minimum":1,"maximum":50}},"required":["kind"],"additionalProperties":False}},
    {"name":"ontology_search","description":"Search published public knowledge nodes, entities and evidence-backed relations.","inputSchema":{"type":"object","properties":{"query":{"type":"string"},"limit":{"type":"integer","minimum":1,"maximum":100}},"required":["query"],"additionalProperties":False}},
    {"name":"ontology_get","description":"Retrieve a canonical ID and associated semantic relations with source anchors.","inputSchema":{"type":"object","properties":{"id":{"type":"string"}},"required":["id"],"additionalProperties":False}},
    {"name":"ontology_gaps","description":"Identify deterministic knowledge gaps; absence does not prove a claim false.","inputSchema":{"type":"object","properties":{},"additionalProperties":False}},
    {"name":"ontology_trace","description":"Explore at most three hops of published relationships and their sources; navigational evidence is not support.","inputSchema":{"type":"object","properties":{"id":{"type":"string"},"depth":{"type":"integer","minimum":1,"maximum":3},"limit":{"type":"integer","minimum":1,"maximum":100}},"required":["id"],"additionalProperties":False}},
    {"name":"ontology_review_queue","description":"Prioritize unreviewed trends using real distinct events linked by navigation; no inferred support.","inputSchema":{"type":"object","properties":{},"additionalProperties":False}},
]

def call_tool(registry,name,args):
    if name=="ontology_research_query":
        require(set(args)<={"kind","target","state","cursor","limit"} and "kind" in args,"invalid research query args")
        return research_page(registry["ontology"]["research"],**args)
    if name=="ontology_search":
        require(set(args)<= {"query","limit"} and "query" in args,"invalid search args")
        return retrieve(registry,query=args["query"],limit=args.get("limit",20))
    if name=="ontology_get":
        require(set(args)=={"id"},"invalid get args")
        return retrieve(registry,id=args["id"])
    if name=="ontology_gaps":
        require(not args,"invalid gaps args")
        return gaps(registry)
    if name=="ontology_trace":
        require(set(args)<= {"id","depth","limit"} and "id" in args,"invalid trace args")
        return trace(registry,args["id"],args.get("depth",2),args.get("limit",40))
    if name=="ontology_review_queue":
        require(not args,"invalid review queue args")
        return {"queue":review_queue(registry),"health":health(registry)}
    raise ValueError("unknown tool")

def mcp(registry, *, catalog=TOOLS, handler=call_tool, server_name="insight-tree-ontology"):
    """Minimal read-only local stdio MCP server; no writes, networking, tokens or side effects."""
    for line in sys.stdin:
        request=None
        try:
            request=json.loads(line)
            if "id" not in request:continue
            method=request["method"];params=request.get("params",{})
            if method=="initialize":
                result={"protocolVersion":"2025-06-18","capabilities":{"tools":{}},"serverInfo":{"name":server_name,"version":"1.2.0"}}
            elif method=="ping":result={}
            elif method=="tools/list":result={"tools":catalog}
            elif method=="tools/call":
                try:
                    output=handler(registry,params["name"],params.get("arguments",{}))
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
    mode.add_argument("--search");mode.add_argument("--get");mode.add_argument("--trace");mode.add_argument("--review-queue",action="store_true");mode.add_argument("--gaps",action="store_true");mode.add_argument("--mcp",action="store_true")
    parser.add_argument("--limit",type=int,default=20)
    parser.add_argument("--depth",type=int,default=2)
    args=parser.parse_args()
    registry=load(ROOT/"registry.json")
    if args.mcp:mcp(registry);return
    result=gaps(registry) if args.gaps else ({"queue":review_queue(registry),"health":health(registry)} if args.review_queue else (trace(registry,args.trace,args.depth,args.limit) if args.trace else retrieve(registry,query=args.search or "",id=args.get,limit=args.limit)))
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=="__main__":main()
