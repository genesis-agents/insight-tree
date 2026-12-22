#!/usr/bin/env python3
"""Enforce an additive, source-backed structure-only change on structure/* branches."""
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path
from urllib.parse import urlparse
from rebuild import read_node, ROOT

GENERATED = {"registry.json", "TREE.md", "tree.html"}
PROPOSAL = re.compile(r"proposals/structure-\d{4}-\d{2}-\d{2}-[a-z0-9_-]+\.json")
PARENT = {"theme": "root", "domain": "theme", "branch": "domain"}

def require(ok, message):
    if not ok:
        raise ValueError(message)

def normalized(s):
    return "".join(c for c in unicodedata.normalize("NFKC", s).casefold() if c.isalnum())

def text_field(obj, field):
    value = obj.get(field)
    require(isinstance(value, str) and bool(value.strip()), f"Missing {field}")
    return value

def changed_paths(changes):
    node_paths, proposals = [], []
    for status, path in changes:
        if status == "A" and re.fullmatch(r"nodes/[a-z0-9][a-z0-9_-]*\.md", path):
            node_paths.append(path)
        elif status == "A" and PROPOSAL.fullmatch(path):
            proposals.append(path)
        elif status == "M" and path in GENERATED:
            continue
        else:
            raise ValueError(f"Not an additive structure change: {status} {path}")
    require(bool(node_paths) and len(proposals) == 1, "Require new nodes and exactly one new proposal")
    return node_paths, proposals[0]

def validate(base, added, proposal, base_sha):
    require(proposal.get("version") == 1 and proposal.get("agent") == "weekly-structure", "Invalid structure proposal author/version")
    require(proposal.get("base_sha") == base_sha, "Stale proposal base")
    require(bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", text_field(proposal, "date"))), "Invalid date")
    text_field(proposal, "title")
    base_by = {n["id"]: n for n in base}
    new_by = {n["id"]: n for n in added}
    require(len(new_by) == len(added) and not set(base_by) & set(new_by), "Duplicate existing or new ID")
    by = {**base_by, **new_by}
    records = proposal.get("nodes", [])
    require(isinstance(records, list) and len(records) == len(new_by), "Proposal must describe every new node")
    require({r.get("id") for r in records} == set(new_by), "Proposal IDs differ from added nodes")
    names = {(n["kind"], normalized(n["title"])) for n in base}
    for n in added:
        k = n["kind"]
        require(k in PARENT and n["status"] == "结构", "Only new theme/domain/branch structural nodes allowed")
        require(by.get(n["parent"], {}).get("kind") == PARENT.get(k), f"Invalid parent kind for {n['id']}")
        text_field(n, "summary")
        name = (k, normalized(n["title"]))
        require(bool(name[1]) and name not in names, f"Duplicate normalized structural title: {n['title']}")
        names.add(name)
        if k == "theme":
            require(sum(c["kind"] == "domain" and c["parent"] == n["id"] for c in added) >= 2,
                    f"New theme must have at least two new domains: {n['id']}")
    for r in records:
        n = new_by[r["id"]]
        require(r.get("parent") == n["parent"] and r.get("kind") == n["kind"], f"Proposal hierarchy mismatch: {n['id']}")
        for f in ("definition", "why_new", "boundaries"):
            text_field(r, f)
        questions = r.get("research_questions")
        require(isinstance(questions, list) and questions and all(isinstance(q, str) and q.strip() for q in questions), "Missing research questions")
        sources = r.get("sources")
        require(isinstance(sources, list) and len(sources) >= 2, "At least two independent primary sources per node")
        hosts, orgs, urls = set(), set(), set()
        for s in sources:
            url = text_field(s, "url")
            parsed = urlparse(url)
            require(parsed.scheme == "https" and parsed.hostname and not parsed.username and not parsed.password, "Source must be public HTTPS")
            urls.add(url)
            hosts.add(parsed.hostname.removeprefix("www.").casefold())
            orgs.add(normalized(text_field(s, "organization")))
            text_field(s, "title")
            text_field(s, "fact")
        require(min(len(urls), len(hosts), len(orgs)) >= 2 and all(orgs), "Sources must span independent organizations and hostnames")
    return len(added)

def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()

def main():
    # CI receives an exact fresh main ref; a stale base must not pass.
    base_sha = git("rev-parse", "refs/remotes/origin/main")
    changes = [line.split("\t", 1) for line in git("diff", "--name-status", "--no-renames", base_sha, "HEAD").splitlines()]
    paths, prop_path = changed_paths(changes)
    base = json.loads(git("show", f"{base_sha}:registry.json"))["nodes"]
    new = [read_node(ROOT / path)[0] for path in paths]
    prop = json.loads((ROOT / prop_path).read_text(encoding="utf-8"))
    count = validate(base, new, prop, base_sha)
    print(f"Structure gate: {count} pure-additive nodes; exact base {base_sha}; no existing node edited.")

if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Structure gate failed: {exc}")
