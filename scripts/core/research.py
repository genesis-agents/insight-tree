"""Research Ontology: deterministic event/assertion projections and review tasks.

This is a public, local snapshot read model, not an independent fact verifier.
Events, source anchors, statements, and research judgments are distinct.
"""
import sys as _sys, pathlib as _pl  # scripts/ is grouped into subfolders; make sibling groups importable
_sys.path[:0] = [str(_pl.Path(__file__).resolve().parents[1] / _d) for _d in ('core', 'guards', 'pipeline', 'tests')]
import argparse
import base64
import hashlib
import json
import os
import re
import subprocess
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]
KINDS = ("events", "assertions", "tasks", "feedback")
FEEDBACK_KINDS = {"gap", "conflict", "stale", "useful"}
FEEDBACK_FIELDS = {"issue", "kind", "query", "referenced_ids", "rationale", "source_urls", "checked_date"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def stable_id(prefix, *parts):
    return prefix + "-" + hashlib.sha256(json.dumps(parts, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()[:32]


def exact_date(value):
    if isinstance(value, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return date.fromisoformat(value).isoformat()
    return None


def public_https(value):
    if not isinstance(value, str):
        return False
    p = urlsplit(value)
    return p.scheme == "https" and bool(p.hostname) and not (p.username or p.password)


def feedback_records(root, known):
    """Only post-triage public, reviewed feedback committed through a separate PR.
    Feedback is NOT a new fact, independent source, or usage telemetry.
    """
    out = {}
    for path in sorted((root / "ontology/feedback").glob("*.json")):
        require(path.stat().st_size <= 60_000, "feedback batch exceeds 60 KB")
        batch = json.loads(path.read_text(encoding="utf-8"))
        require(set(batch) == {"version", "agent", "base_sha", "records"} and batch["version"] == 1, "invalid feedback batch")
        require(isinstance(batch["agent"], str) and re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", batch["agent"]), "invalid feedback agent")
        require(isinstance(batch["base_sha"], str) and re.fullmatch(r"[a-f0-9]{40}", batch["base_sha"]), "invalid feedback base")
        rows = batch["records"]
        require(isinstance(rows, list) and 1 <= len(rows) <= 15, "invalid feedback batch size")
        for r in rows:
            require(isinstance(r, dict) and set(r) == FEEDBACK_FIELDS, "invalid feedback fields")
            i = r["issue"]
            require(type(i) is int and i > 0 and i not in out, "invalid or duplicate feedback Issue")
            require(r["kind"] in FEEDBACK_KINDS, "invalid feedback kind")
            for k, minimum, maximum in (("query", 3, 400), ("rationale", 20, 1200)):
                require(isinstance(r[k], str) and minimum <= len(r[k].strip()) <= maximum, "invalid feedback " + k)
            ids = r["referenced_ids"]
            require(isinstance(ids, list) and len(ids) <= 15 and all(isinstance(x, str) and x in known for x in ids) and len(ids) == len(set(ids)), "unknown or duplicate feedback reference")
            require(ids or r["kind"] == "gap", "feedback requires a published reference")
            urls = r["source_urls"]
            require(isinstance(urls, list) and len(urls) <= 8 and all(public_https(x) for x in urls) and len(urls) == len(set(urls)), "invalid feedback sources")
            require(exact_date(r["checked_date"]) == r["checked_date"] and r["checked_date"] is not None, "invalid feedback date")
            out[i] = {**r, "id": "feedback-" + str(i), "issue_url": f"https://github.com/genesis-agents/insight-tree/issues/{i}", "review_agent": batch["agent"], "receipt_path": str(path.relative_to(root)), "state": "recorded_feedback_not_fact"}
    resolved = set()
    for path in sorted((root / "ontology/feedback-resolutions").glob("*.json")):
        require(path.stat().st_size <= 60_000, "resolution batch exceeds 60 KB")
        batch=json.loads(path.read_text(encoding="utf-8"))
        require(set(batch)=={"version","agent","base_sha","records"} and batch["version"]==1 and isinstance(batch["agent"],str) and re.fullmatch(r"[a-zA-Z0-9_-]{1,64}",batch["agent"]) and isinstance(batch["base_sha"],str) and re.fullmatch(r"[a-f0-9]{40}",batch["base_sha"]), "invalid resolution batch")
        require(isinstance(batch["records"],list) and 1<=len(batch["records"])<=15,"invalid resolution size")
        for r in batch["records"]:
            require(isinstance(r,dict) and set(r)=={"issue","disposition","rationale","referenced_ids","checked_date"},"invalid resolution fields")
            i=r["issue"]
            require(type(i) is int and i in out and i not in resolved and out[i]["kind"]!="useful","resolution must target one existing unresolved feedback")
            require(r["disposition"] in {"addressed","duplicate","no_action"},"invalid resolution disposition")
            require(isinstance(r["rationale"],str) and 20<=len(r["rationale"].strip())<=1200,"resolution requires rationale")
            ids=r["referenced_ids"]
            require(isinstance(ids,list) and len(ids)<=15 and all(isinstance(x,str) and x in known for x in ids) and len(ids)==len(set(ids)),"unknown resolution reference")
            require(ids or r["disposition"]!="addressed","addressed requires a published outcome reference")
            require(exact_date(r["checked_date"])==r["checked_date"] and r["checked_date"] is not None and r["checked_date"]>=out[i]["checked_date"],"invalid resolution date")
            out[i]={**out[i],"state":"review_closed_not_truth","resolution":{**r,"review_agent":batch["agent"],"receipt_path":str(path.relative_to(root))}}
            resolved.add(i)
    return sorted(out.values(), key=lambda r: r["id"])


def build(root, registry):
    ont = registry["ontology"]
    nodes = {n["id"]: n for n in registry["nodes"]}
    events = []
    by_evidence = {}
    seen = set()
    for n in registry["nodes"]:
        if n["kind"] != "evidence" or n.get("status") != "已核实":
            continue
        key = n.get("event_key")
        require(isinstance(key, str) and bool(key.strip()), "event identity required")
        identifier = stable_id("evt", key)
        require(identifier not in seen, "duplicate event identity")
        seen.add(identifier)
        by_evidence[n["id"]] = identifier
        events.append({"id": identifier, "event_key": key, "evidence_id": n["id"], "title": n["title"], "event_date": n.get("event_date") or None,
                       "date_precision": "day" if exact_date(n.get("event_date")) else "unspecified_or_partial", "source_url": n["source_url"], "source_type": n.get("source_type"),
                       "checked_date": n.get("checked_date"), "parent": n["parent"]})
    assertions = []
    current = {r["id"]: r for r in ont["relations"]}
    # The relationship is a view of the accepted statement, not an independently
    # true edge. Each assertion is a source-anchor association; it does not
    # count as another relation or independently verified corroboration.
    all_relations = [(r, "active", None) for r in current.values()]
    all_relations += [(x["original"], "superseded", x["replacement_id"]) for x in ont.get("superseded", [])]
    for r, status, replacement in all_relations:
        semantics = r.get("semantics") or {}
        locators = semantics.get("source_locator") or {}
        for a in r["sources"]:
            evidence = a["id"]
            require(evidence in by_evidence, "assertion requires an event anchor")
            assertions.append({"id": stable_id("ast", r["id"], evidence), "relation_id": r["id"], "event_id": by_evidence[evidence], "evidence_id": evidence,
                               "subject": r["subject"], "predicate": r["predicate"], "object": r["object"], "claim_level": r["claim_level"], "state": status,
                               "semantic_contract": r.get("semantic_contract", "legacy_unreviewed"), "mode": semantics.get("mode"),
                               "source_locator": locators.get(evidence), "source_url": a["source_url"], "source_event_date": a.get("event_date"),
                               "checked_date": r.get("precision_confirmation", {}).get("checked_date", r["checked_date"]), "valid_from": None, "valid_to": None,
                               "replacement_relation_id": replacement})
    require(len({a["id"] for a in assertions}) == len(assertions), "duplicate assertion anchor")
    known = set(nodes) | {e["id"] for e in registry["entities"]} | {r["id"] for r, _, _ in all_relations} | seen | {a["id"] for a in assertions}
    feedback = feedback_records(root, known)
    tasks = {}
    def task(kind, identifier, priority, reason, refs=()):
        i = stable_id("task", kind, identifier)
        tasks[i] = {"id": i, "kind": kind, "target_id": identifier, "priority": priority, "reason": reason, "referenced_ids": list(dict.fromkeys(refs))[:15]}
    for q in ont.get("precision_queue", [{"id":r["id"],"evidence_ids":r["evidence_ids"]} for r in current.values() if r.get("semantic_contract")!="structured"]):
        task("relation_precision", q["id"], 10, "重新阅读原始来源，确认角色、状态、定位及谓词；不是事实错误判定。", q["evidence_ids"])
    for q in ont.get("enrichment", {}).get("items", []):
        if q["state"] == "legacy_unreviewed":
            task("source_review", q["id"], 20, "历史证据缺少完整语义审查清单。")
        elif q["state"] != "closed":
            task("semantic_enrichment", q["id"], 15, "按实体、关系、研究判断顺序完成语义清单；歧义继续待审。")
    for q in ont.get("review_queue", []):
        task("trend_review" if q["state"] == "review_existing" else "research_gap", q["id"], 30 if q["state"] == "review_existing" else 40,
             "复核现有导航证据，不等于支持命题。" if q["state"] == "review_existing" else "寻找真实独立证据，不因缺少证据认定命题错误。",
             [x["id"] for x in q.get("candidate_evidence", [])])
    # Feedback is a durable signal. The issue conversation tracks follow-up;
    # never invent closure or individual tool-use counts from these receipts.
    for f in feedback:
        if f["kind"] != "useful" and f["state"] != "review_closed_not_truth":
            task("feedback_review", f["id"], 5, "核对原 Issue 的后续审查状态；反馈本身不是事实。", f["referenced_ids"])
    for id_ in ont.get("gaps", {}).get("unresolved_entity_nodes", []):
        task("entity_resolution", id_, 12, "重新核实规范身份或别名，不进行模糊自动合并。")
    out = {"version": 1, "events": sorted(events, key=lambda r:r["id"]), "assertions": sorted(assertions, key=lambda r:r["id"]),
           "tasks": sorted(tasks.values(), key=lambda r:(r["priority"], r["id"])), "feedback": feedback}
    out["metrics"] = {"events": len(events), "active_assertion_anchors": sum(a["state"] == "active" for a in assertions),
                      "superseded_assertion_anchors": sum(a["state"] == "superseded" for a in assertions),
                      "structured_active_anchors": sum(a["state"] == "active" and a["semantic_contract"] == "structured" for a in assertions),
                      "tasks": len(tasks), "feedback_receipts": len(feedback), "feedback_closed": sum(f["state"]=="review_closed_not_truth" for f in feedback)}
    out["snapshot"] = hashlib.sha256(json.dumps(out, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return out


def page(research, kind, *, target=None, state=None, cursor=None, limit=20):
    """Snapshot-bound keyset pagination. Local snapshot, not remote index."""
    require(kind in KINDS, "unknown research collection")
    require(type(limit) is int and 1 <= limit <= 50, "limit must be 1–50")
    require(target is None or isinstance(target, str) and 1 <= len(target) <= 128, "invalid target")
    require(state is None or isinstance(state, str) and 1 <= len(state) <= 64, "invalid state")
    bind = [research["snapshot"], kind, target, state]
    after = None
    if cursor:
        require(isinstance(cursor, str) and len(cursor) <= 2048, "invalid cursor")
        try:
            data = json.loads(base64.urlsafe_b64decode(cursor.encode()))
            require(isinstance(data, list) and len(data) == 2 and data[0] == bind and isinstance(data[1], str), "stale or mismatched cursor")
            after = data[1]
        except (ValueError, TypeError, UnicodeError) as exc:
            raise ValueError("invalid, stale, or mismatched cursor") from exc
    def matches(r):
        refs = [r["id"], r.get("target_id"), r.get("evidence_id"), r.get("event_id"), r.get("relation_id"), r.get("subject"), r.get("object"), *r.get("referenced_ids", [])]
        return (target is None or target in refs) and (state is None or state in {r.get("state"), r.get("kind"), r.get("semantic_contract")})
    rows = [r for r in research[kind] if matches(r)]
    # Stable priority+ID for tasks; ID for other collections.
    def key(r):return f'{r.get("priority", 0):04d}:{r["id"]}'
    rows.sort(key=key)
    result = [r for r in rows if after is None or key(r) > after][:limit+1]
    next_cursor = base64.urlsafe_b64encode(json.dumps([bind, key(result[limit-1])], separators=(",", ":")).encode()).decode() if len(result)>limit else None
    return {"snapshot": research["snapshot"], "kind": kind, "total": len(rows), "items": result[:limit], "next_cursor": next_cursor}


def guard_feedback(root):
    if os.environ.get("GITHUB_ACTIONS") != "true" or not os.environ.get("GITHUB_REF_NAME", "").startswith("research/feedback-"):
        return
    def git(*args):return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()
    subprocess.run(["git", "-C", str(root), "fetch", "--no-tags", "origin", "main:refs/remotes/origin/main"], check=True)
    base = git("rev-parse", "origin/main")
    require(git("merge-base", "HEAD", "origin/main") == base, "stale feedback base")
    changes = [tuple(line.split("\t")) for line in git("diff", "--no-renames", "--name-status", base, "HEAD").splitlines()]
    added = [p for s,p in changes if s=="A" and re.fullmatch(r"ontology/feedback(?:-resolutions)?/[a-z0-9_-]+\.json", p)]
    require(len(added)==1 and all((s=="A" and p==added[0]) or (s=="M" and p in {"registry.json","tree.html"}) for s,p in changes), "feedback PR must only add one receipt batch and derived views")
    require(json.loads((root/added[0]).read_text())["base_sha"]==base, "feedback receipt base mismatch")


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("kind",choices=KINDS)
    parser.add_argument("--target")
    parser.add_argument("--state")
    parser.add_argument("--cursor")
    parser.add_argument("--limit",type=int,default=20)
    args=parser.parse_args()
    research=json.loads((ROOT/"registry.json").read_text())["ontology"]["research"]
    print(json.dumps(page(research,args.kind,target=args.target,state=args.state,cursor=args.cursor,limit=args.limit),ensure_ascii=False,indent=2))

if __name__=="__main__": main()
