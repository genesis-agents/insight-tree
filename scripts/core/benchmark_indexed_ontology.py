"""Reproducible synthetic local read-model load (not live knowledge or production SLA)."""
import sys as _sys, pathlib as _pl  # scripts/ is grouped into subfolders; make sibling groups importable
_sys.path[:0] = [str(_pl.Path(__file__).resolve().parents[1] / _d) for _d in ('core', 'guards', 'pipeline', 'tests')]
import argparse
import json
from pathlib import Path
from statistics import median
import tempfile
import time
from indexed_ontology import build, Index

def dataset(n):
    nodes=[{"id":"synthetic-root","title":"synthetic root","kind":"domain"},
           {"id":"synthetic-anchor","title":"synthetic anchor","parent":"synthetic-root","kind":"evidence"}]
    nodes += [{"id":f"synthetic-{i:09d}","parent":"synthetic-root","kind":"evidence","title":f"Synthetic cache 缓存测试 {i:09d}","summary":"Artificial test payload; not evidence."} for i in range(n)]
    relations=[{"id":f"synthetic-rel-{i:09d}","subject":"synthetic-root","object":x["id"],"predicate":"test","statement":"Synthetic cache relation","evidence_ids":["synthetic-anchor"]} for i,x in enumerate(nodes[2:])]
    tasks=[{"id":f"synthetic-task-{i:09d}","kind":"test","priority":10,"target_id":x["id"],"reason":"Synthetic only"} for i,x in enumerate(relations)]
    return {"nodes":nodes,"entities":[],"ontology":{"relations":relations,"research":{"events":[],"assertions":[],"tasks":tasks,"feedback":[],"metrics":{"synthetic_only":True}}}}

def timing(fn,repeats=100):
    ms=[]
    for i in range(repeats):
        start=time.perf_counter();fn(i);ms.append((time.perf_counter()-start)*1000)
    return {"p50_ms":round(median(ms),3),"p95_ms":round(sorted(ms)[int(len(ms)*.95)-1],3)}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--rows",type=int,default=100_000);a=p.parse_args()
    if a.rows<100: p.error("rows must be at least 100")
    with tempfile.TemporaryDirectory() as directory:
        db=Path(directory)/"benchmark.sqlite"
        r=dataset(a.rows);start=time.perf_counter();meta=build(r,db,"synthetic-only");elapsed=time.perf_counter()-start
        with Index(db) as idx:
            cursor=None
            # Obtain a real deep cursor through keyset pages (no fabricated cursor).
            for _ in range(min(a.rows//80,1250)):
                page=idx.neighbors("synthetic-root",limit=40,cursor=cursor)
                cursor=page["next_cursor"]
                if not cursor:break
            assert cursor
            result={"synthetic_only":True,"resources":sum(meta["counts"].values()),"counts":meta["counts"],
                    "build_seconds":round(elapsed,3),"db_mib":round(db.stat().st_size/2**20,2),
                    "queries_100_repeats_warm_local": {
                        "get":timing(lambda i:idx.get(f"synthetic-{(7919*i)%a.rows:09d}")),
                        "text_first_20":timing(lambda i:idx.search("cache",kind="node",mode="text",limit=20)),
                        "cjk_first_20":timing(lambda i:idx.search("缓存",kind="node",mode="text",limit=20)),
                        "high_degree_neighbors_first_40":timing(lambda i:idx.neighbors("synthetic-root",limit=40)),
                        "high_degree_neighbors_deep_40":timing(lambda i:idx.neighbors("synthetic-root",limit=40,cursor=cursor)),
                        "tasks_first_20":timing(lambda i:idx.collection("tasks",limit=20)),
                    }}
        print(json.dumps(result,indent=2))
if __name__=="__main__":main()
