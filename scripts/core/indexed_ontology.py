"""Read-only SQLite serving projection. The protected registry remains canonical."""
import sys as _sys, pathlib as _pl  # scripts/ is grouped into subfolders; make sibling groups importable
_sys.path[:0] = [str(_pl.Path(__file__).resolve().parents[1] / _d) for _d in ('core', 'guards', 'pipeline', 'tests')]
import argparse
import base64
import hashlib
import json
import os
import re
from pathlib import Path
import sqlite3
import tempfile
import unicodedata

ROOT = Path(__file__).resolve().parents[2]
KINDS = ("entity", "node", "relation", "event", "assertion", "task", "feedback")
COLLECTIONS = {"events": "event", "assertions": "assertion", "tasks": "task", "feedback": "feedback"}
SCHEMA_VERSION = 1

SCHEMA = """
CREATE TABLE meta(key TEXT PRIMARY KEY, value TEXT NOT NULL) WITHOUT ROWID;
CREATE TABLE resource(rowid INTEGER PRIMARY KEY, id TEXT NOT NULL UNIQUE, kind TEXT NOT NULL, payload TEXT NOT NULL, summary TEXT NOT NULL);
CREATE TABLE term(kind TEXT NOT NULL, term TEXT NOT NULL, id TEXT NOT NULL,
                  PRIMARY KEY(kind, term, id)) WITHOUT ROWID;
CREATE TABLE short_term(kind TEXT NOT NULL, term TEXT NOT NULL, rowid INTEGER NOT NULL,
                        PRIMARY KEY(kind,term,rowid)) WITHOUT ROWID;
CREATE VIRTUAL TABLE search USING fts5(kind, body, tokenize='trigram');
CREATE TABLE adjacency(owner TEXT NOT NULL, direction TEXT NOT NULL, predicate TEXT NOT NULL,
                       id TEXT NOT NULL, PRIMARY KEY(owner,direction,predicate,id)) WITHOUT ROWID;
CREATE TABLE listing(collection TEXT NOT NULL,target TEXT NOT NULL,state TEXT NOT NULL,
                     priority INTEGER NOT NULL,id TEXT NOT NULL,
                     PRIMARY KEY(collection,target,state,priority,id)) WITHOUT ROWID;
"""


def dump(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def normalized(value):
    return unicodedata.normalize("NFKC", value).casefold().strip()


def require(test, message):
    if not test:
        raise ValueError(message)


def cjk_bigrams(text):
    # SQLite trigram MATCH cannot retrieve two-character Chinese terms.
    # Index consecutive CJK codepoints separately, without scanning on reads.
    return {run[i:i+2] for run in re.findall(r"[\u3400-\u9fff]+", text)
            for i in range(len(run)-1)}


def summary(kind, item):
    fields = {
        "entity": ("id","name","type","aliases"),
        "node": ("id","kind","title","status","parent","summary","event_date"),
        "relation": ("id","subject","object","predicate","statement","semantic_contract","state","replacement_id"),
        "event": ("id","title","event_date","evidence_id","source_type"),
        "assertion": ("id","relation_id","evidence_id","subject","predicate","object","state","semantic_contract"),
        "task": ("id","kind","priority","target_id","reason"),
        "feedback": ("id","kind","state","query"),
    }
    return {k:item[k] for k in fields[kind] if k in item}


def values(*items):
    return {x for x in items if isinstance(x, str) and x}


def build(registry, destination, snapshot):
    """Build into a temporary file, then atomically replace only the local projection."""
    destination = Path(destination).resolve()
    require(not destination.exists() or destination.is_file(), "invalid database path")
    require(destination.suffix in {".sqlite", ".sqlite3", ".db"}, "database extension required")
    fd, temp = tempfile.mkstemp(prefix=".ontology-", suffix=".sqlite", dir=destination.parent)
    os.close(fd)
    conn = None
    try:
        conn = sqlite3.connect(temp)
        conn.executescript(SCHEMA)
        counts = dict.fromkeys(KINDS, 0)

        def resource(kind, item, names=(), body=()):
            identifier = item["id"]
            row = conn.execute("INSERT INTO resource(id,kind,payload,summary) VALUES(?,?,?,?)",
                               (identifier, kind, dump(item),dump(summary(kind,item)))).lastrowid
            terms = {normalized(x) for x in [identifier, *names] if isinstance(x, str) and x.strip()}
            conn.executemany("INSERT INTO term VALUES(?,?,?)",
                             [(k, t, identifier) for t in sorted(terms) for k in ("", kind)])
            text = normalized(" ".join(str(x) for x in [identifier, *names, *body] if x))
            conn.execute("INSERT INTO search(rowid,kind,body) VALUES(?,?,?)", (row, kind, text))
            conn.executemany("INSERT INTO short_term VALUES(?,?,?)",
                             [(k,t,row) for t in sorted(cjk_bigrams(text)) for k in ("",kind)])
            counts[kind] += 1

        def listing(collection, item, targets=(), states=(), priority=0):
            rows = [(collection, t, s, priority, item["id"])
                    for t in sorted({"", *targets}) for s in sorted({"", *states})]
            conn.executemany("INSERT INTO listing VALUES(?,?,?,?,?)", rows)

        for e in registry["entities"]:
            resource("entity", e, [e["name"], *e.get("aliases", [])], [e.get("type")])
        for n in registry["nodes"]:
            resource("node", n, [n["title"]], [n.get("summary"), *n.get("tags", [])])
            if n.get("parent"):
                listing("children", n, [n["parent"]])
        ont = registry["ontology"]
        for relation in ont["relations"]:
            resource("relation", relation, body=[relation["subject"], relation["predicate"], relation["object"], relation["statement"]])
            pairs = [(relation["subject"], "out"), (relation["object"], "in")]
            pairs += [(eid, "anchor") for eid in relation["evidence_ids"]]
            rows = {(owner, d, p, relation["id"])
                    for owner, direction in pairs
                    for d in (direction, "all") for p in ("", relation["predicate"])}
            conn.executemany("INSERT INTO adjacency VALUES(?,?,?,?)", sorted(rows))
        for old in ont.get("superseded", []):
            original = old["original"]
            resource("relation", {**original, "state": "superseded", "replacement_id": old["replacement_id"]},
                     body=[original["subject"], original["predicate"], original["object"], original["statement"]])
        research = ont["research"]
        for collection, kind in COLLECTIONS.items():
            for item in research[collection]:
                resource(kind, item, values(item.get("title"), item.get("event_key"), item.get("query")),
                         [item.get("reason"), item.get("source_url"), item.get("predicate")])
                refs = values(*(item.get(k) for k in ("target_id","relation_id","evidence_id","event_id","subject","object","replacement_relation_id","parent")))
                refs.update(values(*item.get("referenced_ids", [])))
                states = values(item.get("state"), item.get("kind"), item.get("semantic_contract"))
                listing(collection, item, refs, states, item.get("priority", 0))
        meta = {"schema_version": SCHEMA_VERSION, "snapshot": snapshot, "counts": counts,
                "research": research["metrics"], "quality": registry.get("quality", {})}
        conn.executemany("INSERT INTO meta VALUES(?,?)", [(k, dump(v)) for k,v in meta.items()])
        conn.commit()
        conn.close()
        conn = None
        os.replace(temp, destination)
        return meta
    finally:
        if conn is not None:
            conn.close()
        if os.path.exists(temp):
            os.unlink(temp)


def build_file(registry_path, destination):
    raw = Path(registry_path).read_bytes()
    return build(json.loads(raw), destination, hashlib.sha256(raw).hexdigest())


class Index:
    def __init__(self, path, expected_snapshot=None):
        self.db = sqlite3.connect(Path(path).resolve().as_uri()+"?mode=ro", uri=True)
        try:
            self.meta = {k: json.loads(v) for k,v in self.db.execute("SELECT key,value FROM meta")}
            require(self.meta["schema_version"] == SCHEMA_VERSION, "unsupported index version; rebuild")
            require(expected_snapshot is None or self.meta["snapshot"] == expected_snapshot, "stale index; rebuild from current registry")
        except BaseException:
            self.db.close()
            raise

    def close(self):
        self.db.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()

    def get(self, identifier):
        row = self.db.execute("SELECT payload FROM resource WHERE id=?", (identifier,)).fetchone()
        return {"snapshot": self.meta["snapshot"], "item": json.loads(row[0]) if row else None}

    def _page(self, bind, cursor, limit, sql, params, start, key_count):
        require(type(limit) is int and 1 <= limit <= 50, "limit must be 1–50")
        binding = [SCHEMA_VERSION, self.meta["snapshot"], *bind]
        after = start
        if cursor:
            try:
                require(isinstance(cursor,str) and len(cursor) <= 4096, "invalid cursor")
                token = json.loads(base64.urlsafe_b64decode(cursor.encode()))
                require(isinstance(token,list) and len(token)==2 and token[0]==binding, "stale or mismatched cursor")
                after = token[1]
                require(isinstance(after,list) and len(after)==key_count and all(type(x)==type(y) for x,y in zip(after,start)), "invalid cursor key")
            except (ValueError, TypeError, UnicodeError) as exc:
                raise ValueError("invalid, stale, or mismatched cursor") from exc
        rows = self.db.execute(sql, (*params,*after,limit+1)).fetchall()
        page = rows[:limit]
        next_cursor = None
        if len(rows) > limit:
            next_cursor = base64.urlsafe_b64encode(dump([binding,list(page[-1][:key_count])]).encode()).decode()
        return {"snapshot":self.meta["snapshot"],"items":[json.loads(r[-1]) for r in page],
                "next_cursor":next_cursor,"has_more":len(rows)>limit}

    def search(self, q, kind="", mode="auto", cursor=None, limit=20):
        require(isinstance(q,str) and 1 <= len(q.strip()) <= 200, "query must contain 1–200 characters")
        require(kind in ("",*KINDS), "unknown kind")
        require(mode in {"auto","exact","text"}, "unknown search mode")
        term = normalized(q)
        require(bool(term), "empty normalized query")
        if mode=="auto":
            mode = "exact" if self.db.execute(
                "SELECT 1 FROM term WHERE kind=? AND term=? LIMIT 1",(kind,term)).fetchone() else "text"
            if len(term)<3 and not cjk_bigrams(term):
                mode = "exact"
        if mode=="exact":
            result = self._page(["search",term,kind,mode],cursor,limit,
                """SELECT t.id,r.summary FROM term t JOIN resource r ON r.id=t.id
                   WHERE t.kind=? AND t.term=? AND t.id>? ORDER BY t.id LIMIT ?""",
                (kind,term),[""],1)
        elif len(term)==2 and term in cjk_bigrams(term):
            result = self._page(["search",term,kind,mode],cursor,limit,
                """SELECT t.rowid,r.summary FROM short_term t JOIN resource r ON r.rowid=t.rowid
                   WHERE t.kind=? AND t.term=? AND t.rowid>? ORDER BY t.rowid LIMIT ?""",
                (kind,term),[0],1)
        else:
            require(len(term)>=3, "text search requires three characters or two CJK characters; use exact name or alias")
            phrase = '"' + term.replace('"','""') + '"'
            match = "body:"+phrase + (f' AND kind:"{kind}"' if kind else "")
            result = self._page(["search",term,kind,mode],cursor,limit,
                """SELECT s.rowid,r.summary FROM search s JOIN resource r ON r.rowid=s.rowid
                   WHERE search MATCH ? AND s.rowid>? ORDER BY s.rowid LIMIT ?""",
                (match,),[0],1)
        result["mode"] = mode
        return result

    def neighbors(self, identifier, direction="all", predicate="", cursor=None, limit=20):
        require(direction in {"all","out","in","anchor"}, "unknown direction")
        require(isinstance(predicate,str) and len(predicate)<=100, "invalid predicate")
        require(type(limit) is int and 1 <= limit <= 40, "neighbor limit must be 1–40")
        return self._page(["neighbors",identifier,direction,predicate],cursor,limit,
            """SELECT a.id,r.payload FROM adjacency a JOIN resource r ON a.id=r.id
               WHERE a.owner=? AND a.direction=? AND a.predicate=? AND a.id>? ORDER BY a.id LIMIT ?""",
            (identifier,direction,predicate),[""],1)

    def collection(self, collection, target="", state="", cursor=None, limit=20):
        require(collection in (*COLLECTIONS,"children"),"unknown collection")
        require(collection!="children" or (bool(target) and not state),"children requires parent id only")
        return self._page(["collection",collection,target,state],cursor,limit,
            """SELECT l.priority,l.id,r.payload FROM listing l JOIN resource r ON r.id=l.id
               WHERE l.collection=? AND l.target=? AND l.state=? AND (l.priority,l.id)>(?,?)
               ORDER BY l.priority,l.id LIMIT ?""",
            (collection,target,state),[-1,""],2)

    def metrics(self):
        return self.meta


def tool(name, description, required=(), **properties):
    return {"name":"indexed_ontology_"+name,"description":description,
            "inputSchema":{"type":"object","properties":properties,"required":list(required),"additionalProperties":False}}


STRING={"type":"string"}
PAGE={"cursor":STRING,"limit":{"type":"integer","minimum":1,"maximum":50}}
TOOLS=[
    tool("search","Indexed exact name/alias or literal text search; results are summaries.",["q"],q=STRING,kind={"enum":["",*KINDS]},mode={"enum":["auto","exact","text"]},**PAGE),
    tool("get","Fetch one stable resource by ID.",["identifier"],identifier=STRING),
    tool("neighbors","One-hop active explicit relations with original source anchors; no inferred relations.",["identifier"],identifier=STRING,direction={"enum":["all","out","in","anchor"]},predicate=STRING,cursor=STRING,limit={"type":"integer","minimum":1,"maximum":40}),
    tool("collection","Page by collection/filter and stable priority/ID.",["collection"],collection={"enum":[*COLLECTIONS,"children"]},target=STRING,state=STRING,**PAGE),
    tool("metrics","Precomputed counts for this database snapshot."),
]


def call_tool(index,name,args):
    spec=next((t for t in TOOLS if t["name"]==name),None)
    require(spec is not None,"unknown indexed tool")
    schema=spec["inputSchema"]
    require(isinstance(args,dict) and set(schema["required"])<=set(args)<=set(schema["properties"]),"invalid indexed tool arguments")
    require(all(isinstance(v,str) for k,v in args.items() if k!="limit"),"invalid indexed tool value")
    fn={"indexed_ontology_search":index.search,"indexed_ontology_get":index.get,"indexed_ontology_neighbors":index.neighbors,
        "indexed_ontology_collection":index.collection,"indexed_ontology_metrics":index.metrics}[name]
    return fn(**args)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db", required=True)
    p.add_argument("--expect-snapshot")
    sub=p.add_subparsers(dest="command",required=True)
    b=sub.add_parser("build");b.add_argument("--registry",default=str(ROOT/"registry.json"))
    sub.add_parser("metrics");sub.add_parser("mcp")
    g=sub.add_parser("get");g.add_argument("id")
    for name in ("search","neighbors","collection"):
        s=sub.add_parser(name)
        s.add_argument("value");s.add_argument("--cursor");s.add_argument("--limit",type=int,default=20)
        if name=="search":
            s.add_argument("--kind",choices=KINDS,default="");s.add_argument("--mode",choices=("auto","exact","text"),default="auto")
        elif name=="neighbors":
            s.add_argument("--direction",choices=("all","in","out","anchor"),default="all");s.add_argument("--predicate",default="")
        else:
            s.add_argument("--target",default="");s.add_argument("--state",default="")
    a=p.parse_args()
    try:
        if a.command=="build":
            result=build_file(a.registry,a.db)
        else:
            with Index(a.db,a.expect_snapshot) as i:
                if a.command=="mcp":
                    from ontology import mcp
                    mcp(i,catalog=TOOLS,handler=call_tool,server_name="insight-tree-indexed")
                    return
                if a.command=="metrics": result=i.metrics()
                elif a.command=="get": result=i.get(a.id)
                elif a.command=="search": result=i.search(a.value,a.kind,a.mode,a.cursor,a.limit)
                elif a.command=="neighbors": result=i.neighbors(a.value,a.direction,a.predicate,a.cursor,a.limit)
                else: result=i.collection(a.value,a.target,a.state,a.cursor,a.limit)
        print(json.dumps(result,ensure_ascii=False,indent=2))
    except (ValueError,sqlite3.Error,OSError) as exc:
        p.exit(2,f"{exc}\n")


if __name__=="__main__":
    main()
