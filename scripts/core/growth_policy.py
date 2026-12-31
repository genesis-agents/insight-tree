"""Deterministic, offline theme fairness and blocked-work isolation.

A theme's turn is an actual discovery attempt, never a new evidence quota.
Only the canonical scheduler state may admit/close these plans. This module
does not perform HTTP, acquire another lock, or publish knowledge.
"""
from urllib.parse import urlsplit
import re

LANES = ("open", "industry", "science", "historical", "market")
WINDOWS = (30, 90, 365)
THEME_GROUPS = {
    "communication": {"wireless", "optical-device", "optical-wan", "network"},
    "ai-infrastructure": {"compute", "facility", "demand"},
    "security": {"security"},
}
# Classify existing, already admitted domains; this is NOT source admission.
SECURITY_DOMAINS = {
    "cloudflare.com", "akamai.com", "fortinet.com", "paloaltonetworks.com",
    "airia.com", "arcticwolf.com", "nsa.gov", "nist.gov", "cisa.gov",
    "crowdstrike.com", "zscaler.com", "mitre.org", "checkpoint.com",
    "rapid7.com", "snyk.io", "enisa.europa.eu", "sans.org", "f5.com", "proofpoint.com", "aviatrix.ai",
}
SHA = re.compile(r"[0-9a-f]{40}")
WORK_ID = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9._:-]{2,159}")


def require(value, msg):
    if not value:
        raise ValueError(msg)


def nonempty(x):
    return isinstance(x, str) and bool(x.strip())


def valid_sha(x):
    return isinstance(x, str) and bool(SHA.fullmatch(x))


def ancestor(node, by, kind):
    seen = set()
    while node and node["id"] not in seen:
        if node["kind"] == kind:
            return node["id"]
        seen.add(node["id"])
        node = by.get(node.get("parent"))
    return None


def theme_of(node, by):
    return ancestor(node, by, "theme")


def catalog(registry, radar):
    """Use node ancestry and admitted seeds, never invent domains or themes."""
    by = {n["id"]: n for n in registry["nodes"]}
    rows = {n["id"]: {"title": n["title"], "verified": 0, "sources": set(), "domains": {}}
            for n in by.values() if n["kind"] == "theme"}
    require(rows and all(n.get("parent") == registry["root"] for n in by.values()
                         if n["kind"] == "theme"), "root theme catalog required")
    for n in by.values():
        if n["kind"]=="domain" and (k:=theme_of(n,by)) in rows:
            rows[k]["domains"][n["id"]]={"title":n["title"],"verified":0}
    groups = {g["id"]: set(g["seeds"]) for g in radar["groups"]}
    approved = set().union(*groups.values())
    for k, row in rows.items():
        row["sources"].update(set().union(*(groups.get(g, set()) for g in THEME_GROUPS.get(k, {k}))))
    if "security" in rows:
        rows["security"]["sources"].update(approved & SECURITY_DOMAINS)
    for n in by.values():
        if n["kind"] != "evidence" or n.get("status") != "已核实":
            continue
        k = theme_of(n, by)
        if k not in rows:
            continue
        rows[k]["verified"] += 1
        domain=ancestor(n,by,"domain")
        if domain in rows[k]["domains"]:rows[k]["domains"][domain]["verified"]+=1
        host = (urlsplit(n.get("source_url", "")).hostname or "").lower()
        rows[k]["sources"].update(d for d in approved if host == d or host.endswith("." + d))
    # Security-specific domains are classified independently even if their old
    # admission record lives under network/research. Shared sources remain usable.
    for row in rows.values():
        row["sources"] = sorted(row["sources"] & approved)
    return rows


def initial():
    return {"version": 1, "themes": {}, "deferred": {}, "discovery_attempts": 0,
            "last_maintenance_attempt": 0}


def load_growth(state, registry):
    from copy import deepcopy
    g = deepcopy(state.get("growth", initial()))
    require(g.get("version") == 1, "unsupported growth ledger")
    # Migrate only the documented blocking checkpoint, not inferred history.
    # Exact ID and status in the prior cursor are retained, never counted as a turn.
    cursor = state.get("next_cursor") or ""
    m = re.search(r"ontology:relation-ready:(e-[a-z0-9-]+):[^;]*?:(r-[a-z0-9-]+):base-([a-f0-9]{40}):[^;]*?blocked-full-rebuild", cursor)
    if m and m.group(2) not in g["deferred"]:
        n = next((n for n in registry["nodes"] if n["id"] == m.group(1)
                  and n["kind"] == "evidence" and n.get("status") == "已核实"), None)
        if n:
            k = theme_of(n, {n["id"]: n for n in registry["nodes"]})
            g["deferred"][m.group(2)] = {
                "theme": k, "reason": "Legacy checkpoint: full rebuild/write admission not executable",
                "unblock_condition": "Exact current-main full rebuild/quality result and feasible protected writer/PR budget",
                "evidence_id": m.group(1), "blocked_base": m.group(3),
                "status": "blocked", "last_proof": None,
                "blocked_at": state.get("updated_at")}
    return g


def discovery_plan(state, registry, radar, base_sha):
    require(valid_sha(base_sha), "exact main SHA required")
    rows = catalog(registry, radar)
    g = load_growth(state, registry)
    def rank(k):
        rec = g["themes"].get(k, {})
        last = rec.get("last_attempt_at")
        # Unserved themes first; then chronological fair rotation. Density is
        # only a tie-breaker, not an incentive for fabricated evidence.
        return (bool(last), last or "", rows[k]["verified"], k)
    theme = min(rows, key=rank)
    entry=g["themes"].get(theme,{})
    count=entry.get("attempts",0)
    domains=rows[theme]["domains"]
    def domain_rank(k):
        last=entry.get("domains",{}).get(k,{}).get("last_attempt_at")
        return (bool(last),last or "",domains[k]["verified"],k)
    domain=min(domains,key=domain_rank) if domains else None
    lane = LANES[count % len(LANES)]
    window = WINDOWS[(count // len(LANES)) % len(WINDOWS)] if lane == "historical" else (90 if lane == "market" else 7)
    # All security lanes use the independent security audit group when present.
    # Keep the legacy fallback for pre-deployment snapshots.
    groups={x["id"] for x in radar["groups"]}
    require(groups,"at least one formal radar group required")
    wanted=("security" if theme=="security" and "security" in groups else
            "research" if lane=="science" else
            {"wireless":"wireless","optical":"optical-device","network":"network",
             "ai-compute-memory":"compute","ai-facility-energy":"facility",
             "sec-connectivity":"network","sec-ai-native":"network"}.get(domain,theme))
    audit_group=wanted if wanted in groups else ("research" if "research" in groups else sorted(groups)[0])
    return g, {"kind": "discovery", "theme": theme, "title": rows[theme]["title"],
               "base_sha": base_sha, "domain": domain, "domain_title": domains[domain]["title"] if domain else None, "lane": lane, "audit_group": audit_group, "window_days": window,
               "approved_sources": rows[theme]["sources"],
               "excluded_work_ids": sorted(k for k, v in g["deferred"].items() if v["status"] == "blocked")}


def maintenance_plan(state, registry, base_sha, work_id, proof):
    """A deferred item is NOT automatically retried merely because main/date changed.

    The caller must independently verify the changed prerequisite, describe
    a real artifact and hold the ordinary scheduler + writer leases. A proof
    is a receipt, not an automatic assertion that quality passed.
    """
    require(valid_sha(base_sha), "exact main SHA required")
    g = load_growth(state, registry)
    row = g["deferred"].get(work_id)
    require(row and row["status"] == "blocked", "not a blocked work item")
    require(g["discovery_attempts"] - g["last_maintenance_attempt"] >= 3,
            "maintenance must not starve fresh discovery: three actual discovery attempts first")
    require(isinstance(proof, dict) and set(proof) == {"artifact", "verification", "condition", "base_sha"}
            and all(nonempty(x) for x in proof.values()) and proof["base_sha"] == base_sha
            and proof["condition"] == row["unblock_condition"], "verified prerequisite receipt required")
    require(proof["artifact"] != row.get("last_proof"), "same prerequisite proof may not be retried")
    return g, {"kind": "maintenance", "theme": row["theme"], "work_id": work_id,
               "base_sha": base_sha, "proof": proof}


def close_growth(g, plan, receipt, now):
    """Validate actor receipt before updating the ledger; no fake growth."""
    require(isinstance(receipt, dict), "growth receipt required")
    if plan["kind"] == "maintenance":
        require(set(receipt) == {"status", "reason"} and receipt["status"] in ("resolved", "still_blocked", "not_attempted")
                and nonempty(receipt["reason"]), "invalid maintenance receipt")
        row = g["deferred"][plan["work_id"]]
        # Charge a maintenance admission even if nothing advanced, to prevent
        # re-entry loops; a distinct proof is required for later attempts.
        g["last_maintenance_attempt"] = g["discovery_attempts"]
        row.update(last_proof=plan["proof"]["artifact"], status="resolved" if receipt["status"] == "resolved" else "blocked",
                   last_review=now, last_reason=receipt["reason"])
        return
    require(set(receipt) == {"theme", "domain", "lane", "audit_group", "window_days", "status", "query", "opened_urls", "reason", "work_ids", "deferred"},
            "invalid discovery receipt fields")
    require(all(receipt[k]==plan[k] for k in ("theme","domain","lane","audit_group","window_days")) and isinstance(receipt["query"],str),
            "receipt must match the admitted theme/lane/window")
    status = receipt["status"]
    require(status in ("attempted", "partial", "blocked", "not_attempted") and nonempty(receipt["reason"]),
            "discovery receipt status/reason required")
    urls = receipt["opened_urls"]
    require(isinstance(urls, list) and len(urls) == len(set(urls)) and all(isinstance(u, str) and
            urlsplit(u).scheme == "https" and urlsplit(u).hostname and not urlsplit(u).username for u in urls),
            "actual opened HTTPS URL list required")
    require(isinstance(receipt["work_ids"], list) and all(isinstance(x, str) and WORK_ID.fullmatch(x) for x in receipt["work_ids"])
            and len(receipt["work_ids"]) == len(set(receipt["work_ids"]))
            and not set(receipt["work_ids"]) & set(plan["excluded_work_ids"]), "blocked item cannot consume a fresh discovery turn")
    require(isinstance(receipt["deferred"], list), "deferred queue must be a list")
    if status == "not_attempted":
        require(not urls and not receipt["query"] and not receipt["work_ids"] and not receipt["deferred"],
                "not_attempted cannot advance or invent work")
        return
    require(nonempty(receipt["query"]) or urls, "actual query or original source attempt required")
    require(status != "attempted" or urls, "complete sample requires original source access")
    for item in receipt["deferred"]:
        require(isinstance(item, dict) and set(item) == {"id", "reason", "unblock_condition", "evidence_id"}
                and isinstance(item["id"], str) and WORK_ID.fullmatch(item["id"]) and
                item["id"] in receipt["work_ids"] and nonempty(item["reason"]) and nonempty(item["unblock_condition"])
                and isinstance(item["evidence_id"], str), "deferred item requires stable identity and actionable prerequisite")
        require(item["id"] not in g["deferred"], "deferred IDs are immutable; use maintenance route")
        g["deferred"][item["id"]] = {**{k:v for k,v in item.items() if k!="id"}, "theme": plan["theme"],
             "blocked_base": plan["base_sha"], "blocked_at": now, "status": "blocked", "last_proof": None}
    entry = g["themes"].setdefault(plan["theme"], {"attempts": 0})
    entry.update(attempts=entry["attempts"] + 1, last_attempt_at=now, last_status=status,
                 last_lane=plan["lane"], last_base=plan["base_sha"], last_reason=receipt["reason"])
    if plan["domain"]:
        row=entry.setdefault("domains",{}).setdefault(plan["domain"],{"attempts":0})
        row.update(attempts=row["attempts"]+1,last_attempt_at=now,last_status=status)
    entry["last_domain"]=plan["domain"]
    g["discovery_attempts"] += 1


def collector_lanes(registry, radar):
    """Assign admitted domains once for fair batch selection; shared security
    sources use the independent security lane. Unassigned sources are retained.
    """
    rows = catalog(registry, radar)
    known = set().union(*(set(g["seeds"]) for g in radar["groups"]))
    security_seeds = {d for group in radar["groups"] if group["id"]=="security" for d in group["seeds"]}
    result = {}
    for d in sorted(known):
        matches = [k for k, row in rows.items() if d in row["sources"]]
        if "security" in matches and d in (SECURITY_DOMAINS | security_seeds):
            result[d] = "security"
        elif len(matches)==1:
            result[d] = matches[0]
        else:
            result[d] = "shared"
    return result


def collector_order(domains, attempts, sources, lane_by_domain, limit):
    """Round-robin responsibility lanes and oldest attempted domains first.
    Existing frozen target/attempt ledger remains authoritative.
    """
    remaining = {}
    prior = {}
    for d in domains:
        lane = lane_by_domain.get(d, "shared")
        if d in attempts:
            prior[lane] = prior.get(lane, 0) + 1
        else:
            remaining.setdefault(lane, []).append(d)
    for q in remaining.values():
        q.sort(key=lambda d: (sources.get(d, {}).get("last_attempt_day", ""), d))
    picked = []
    while len(picked) < limit and any(remaining.values()):
        lane = min((k for k, q in remaining.items() if q), key=lambda k: (prior.get(k, 0), k))
        picked.append(remaining[lane].pop(0))
        prior[lane] = prior.get(lane, 0) + 1
    return picked
