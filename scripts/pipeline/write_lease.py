"""Per-lane gate for main-write admission.

Lanes write disjoint paths, so each has its own lease on its own control branch:
research (synthesis/, trends/), discovery (discovery/, source admission) and
evidence (everything else: nodes, entities, ontology, structure, maintenance).
A lane is stale only when main changed a path that lane owns since admission.

Persistence is a compare-and-swap on a dedicated Git control branch. No
expiration-based takeover. Required quality must check this state against
live origin/main; the coordinator must recheck it immediately before merge.
"""
from __future__ import annotations
import sys as _sys, pathlib as _pl  # scripts/ is grouped into subfolders; make sibling groups importable
_sys.path[:0] = [str(_pl.Path(__file__).resolve().parents[1] / _d) for _d in ('core', 'guards', 'pipeline', 'tests')]
from copy import deepcopy
import re
import argparse, json, subprocess, time
from datetime import datetime, timezone

class Hold(ValueError): pass
class Race(ValueError): pass

def valid(ok, msg):
    if not ok: raise Hold(msg)

def sha(x):
    return isinstance(x,str) and re.fullmatch(r"[0-9a-f]{40}",x) is not None

def branch(x):
    return isinstance(x,str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._/-]{1,200}",x) and not any(y in x for y in ("..","//","@{")) and not x.endswith(("/",".")) and not x.startswith("control/") and x!="main"

def initial():
    return {"version":1,"lease":None,"last_release":None}

# lane -> (control branch, branch prefixes, owned paths). Unlisted branches are "evidence",
# which owns every path the other lanes do not. A PARALLEL lane admits several writers at
# once: server intake proposals only add new leaves, and the finish step re-runs hard
# dedup on the merged result, so two Agents' evidence can be processed side by side.
LANES = {
    "intake": ("control/insight-write-intake", ("intake/issue-",), ("nodes/", "intake/")),
    "research": ("control/insight-write-research", ("synthesis/", "trends/"), ("synthesis/", "trends/")),
    "discovery": ("control/insight-write-discovery", ("discovery/", "source-admission/", "source-group/"), ("discovery/",)),
}
PARALLEL = {"intake": 8}
EVIDENCE_CONTROL = "control/insight-write"

def lane_of(ref):
    return next((n for n,(_,prefixes,_) in LANES.items() if ref.startswith(prefixes)),"evidence")

def owned(lane,path):
    if lane!="evidence":
        return path.startswith(LANES[lane][2])
    return not any(path.startswith(p) for _,_,paths in LANES.values() for p in paths)

def holders(state):
    return ([state["lease"]] if state.get("lease") else [])+list(state.get("leases") or [])

def acquire(state,*,owner,ref,base,live_main,acquired_at):
    s=deepcopy(state)
    valid(s.get("version")==1,"unknown control state")
    valid(isinstance(owner,str) and re.fullmatch(r"[A-Za-z0-9_-]{8,128}",owner),"invalid owner")
    valid(branch(ref),"invalid write branch")
    valid(sha(base) and base==live_main,"stale main before admission")
    lease={"owner":owner,"branch":ref,"base_sha":base,"acquired_at":acquired_at}
    cap=PARALLEL.get(lane_of(ref))
    if cap:
        cur=list(s.get("leases") or [])
        valid(s.get("lease") is None and len(cur)<cap,"lane at parallel capacity")
        valid(all(l["branch"]!=ref for l in cur),"branch already admitted")
        s["leases"]=cur+[lease]
    else:
        valid(s.get("lease") is None,"lane writer occupied")
        s["lease"]=lease
    return s

def check(state,*,ref,live_main,head,merge_base,changed_since_base=None):
    """changed_since_base=None keeps the exact-base rule; a list of paths changed on main
    since admission allows other lanes' merges in between, never this lane's own paths.
    Parallel lanes also accept their own lane's additive merges (verified at finish)."""
    valid(state.get("version")==1,"unknown control state")
    mine=[l for l in holders(state) if l["branch"]==ref]
    valid(len(mine)==1,"branch is not an admitted writer of its lane")
    l=mine[0]
    valid(sha(head) and sha(l["base_sha"]) and l["base_sha"]==merge_base,"non-descendant branch")
    if changed_since_base is None:
        valid(l["base_sha"]==live_main,"stale main")
    else:
        lane=lane_of(ref)
        guard="evidence" if lane in PARALLEL else lane
        stale=[p for p in changed_since_base if owned(guard,p)]
        valid(not stale,"main changed paths this proposal depends on since admission: "+", ".join(stale[:5]))
    return True

def release(state,*,owner,pr_ref,pr_state,merged,merge_commit,merged_is_ancestor,closed_at):
    s=deepcopy(state)
    mine=[l for l in holders(s) if l["owner"]==owner and l["branch"]==pr_ref]
    valid(len(mine)==1,"not lease owner / wrong PR")
    valid(pr_state=="closed","open proposal cannot release lease")
    if merged:
        valid(sha(merge_commit) and merged_is_ancestor,"merge not verified on main")
    else:
        valid(merge_commit is None,"unmerged closure inconsistent")
    if s.get("lease") and s["lease"]["branch"]==pr_ref:
        s["lease"]=None
    else:
        s["leases"]=[l for l in s["leases"] if l["branch"]!=pr_ref]
    s["last_release"]={"owner":owner,"branch":pr_ref,"merged":merged,"merge_commit":merge_commit,"closed_at":closed_at}
    return s

# Control is an isolated single-file Git branch. Non-fast-forward push is an
# atomic admission failure, never a reason to force-push or retry.
def control_ref(ref):
    name=LANES[lane_of(ref)][0] if lane_of(ref)!="evidence" else EVIDENCE_CONTROL
    return "refs/heads/"+name,"refs/remotes/origin/"+name
TRACK_MAIN = "refs/remotes/origin/main"
STATE = "writer-state.json"

def git(*args, input=None):
    p=subprocess.run(["git",*args],input=input,capture_output=True,text=True)
    if p.returncode:
        raise Hold("Git operation failed; stop without retry: "+p.stderr.strip()[:240])
    return p.stdout.strip()

def read_control(ref):
    CONTROL,TRACK_CONTROL=control_ref(ref)
    git("fetch","--no-tags","origin","+refs/heads/main:"+TRACK_MAIN,
        "+"+CONTROL+":"+TRACK_CONTROL)
    live=git("rev-parse",TRACK_MAIN)
    old=git("rev-parse",TRACK_CONTROL)
    valid(git("ls-tree","--name-only",old)==STATE,"unexpected control tree")
    return live,old,json.loads(git("show",old+":"+STATE))

def acquire_git(*,owner,ref,base):
    # Parallel lanes: two admissions racing on the ledger is expected, not a busy lock.
    # Re-read and try again (bounded); capacity, stale base or any other hold still stops.
    tries=3 if lane_of(ref) in PARALLEL else 1
    for attempt in range(tries):
        try:
            return _acquire_once(owner=owner,ref=ref,base=base)
        except Race:
            if attempt==tries-1:raise Hold("control ledger race persisted; stop without further retry")
            time.sleep(2+3*attempt)


def _acquire_once(*,owner,ref,base):
    live,old,state=read_control(ref)
    CONTROL,_=control_ref(ref)
    now=datetime.now(timezone.utc).isoformat()
    next_state=acquire(state,owner=owner,ref=ref,base=base,live_main=live,acquired_at=now)
    payload=json.dumps(next_state,ensure_ascii=False,indent=2)+"\n"
    blob=git("hash-object","-w","--stdin",input=payload)
    tree=git("mktree",input=f"100644 blob {blob}\t{STATE}\n")
    commit=git("commit-tree",tree,"-p",old,"-m","control: admit "+ref)
    p=subprocess.run(["git","push","--porcelain","origin",commit+":"+CONTROL],capture_output=True,text=True)
    if p.returncode:
        if "rejected" in p.stdout+p.stderr or "non-fast-forward" in p.stdout+p.stderr or "fetch first" in p.stdout+p.stderr:
            raise Race("control ledger moved during admission")
        raise Hold("Git operation failed; stop without retry: "+p.stderr.strip()[:240])
    # A writer is never allowed to proceed after its live base changed.
    live2,old2,state2=read_control(ref)
    if lane_of(ref) in PARALLEL:
        # Later admissions may already sit on top of ours; ours must still be recorded.
        mine=[l for l in holders(state2) if l["branch"]==ref and l["owner"]==owner]
        valid(subprocess.run(["git","merge-base","--is-ancestor",commit,old2]).returncode==0 and len(mine)==1
              and live2==base,"lease/base changed after admission")
    else:
        valid(old2==commit and live2==base and state2==next_state,"lease/base changed after admission")
    return commit

def release_git(*,owner,ref,pr):
    """Release after the PR is closed; a merge must be verified on live main."""
    info=json.loads(subprocess.run(["gh","pr","view",str(pr),"--json","state,closedAt,mergeCommit,headRefName"],
                                   capture_output=True,text=True,check=True).stdout)
    valid(info["headRefName"]==ref and info["state"] in ("MERGED","CLOSED"),"PR not closed for this branch")
    merged=info["state"]=="MERGED"
    mc=info["mergeCommit"]["oid"] if merged else None
    tries=3 if lane_of(ref) in PARALLEL else 1
    for attempt in range(tries):
        try:
            return _release_once(owner=owner,ref=ref,info=info,merged=merged,mc=mc)
        except Race:
            if attempt==tries-1:raise Hold("control ledger race persisted; lease kept, stop without further retry")
            time.sleep(2+3*attempt)

def _release_once(*,owner,ref,info,merged,mc):
    live,old,state=read_control(ref)
    CONTROL,_=control_ref(ref)
    anc=merged and subprocess.run(["git","merge-base","--is-ancestor",mc,TRACK_MAIN]).returncode==0
    next_state=release(state,owner=owner,pr_ref=ref,pr_state="closed",merged=merged,merge_commit=mc,
                       merged_is_ancestor=anc,closed_at=info["closedAt"])
    payload=json.dumps(next_state,ensure_ascii=False,indent=2)+"\n"
    blob=git("hash-object","-w","--stdin",input=payload)
    tree=git("mktree",input=f"100644 blob {blob}\t{STATE}\n")
    commit=git("commit-tree",tree,"-p",old,"-m","control: release "+ref)
    p=subprocess.run(["git","push","--porcelain","origin",commit+":"+CONTROL],capture_output=True,text=True)
    if p.returncode:
        if any(k in p.stdout+p.stderr for k in ("rejected","non-fast-forward","fetch first")):
            raise Race("control ledger moved during release")
        raise Hold("Git operation failed; stop without retry: "+p.stderr.strip()[:240])
    _,old2,state2=read_control(ref)
    if lane_of(ref) in PARALLEL:
        valid(subprocess.run(["git","merge-base","--is-ancestor",commit,old2]).returncode==0
              and not any(l["branch"]==ref for l in holders(state2)),"control changed after release")
    else:
        valid(old2==commit and state2==next_state,"control changed after release")
    return commit

def changed_since(base,live):
    if base==live:return []
    valid(subprocess.run(["git","merge-base","--is-ancestor",base,live]).returncode==0,"admitted base is not on main")
    return git("diff","--name-only","--no-renames",base,live).splitlines()

def check_git(ref,head="HEAD"):
    live,control,state=read_control(ref)
    head=git("rev-parse",head)
    base=next((l["base_sha"] for l in holders(state) if l["branch"]==ref),None) or live
    return check(state,ref=ref,live_main=live,head=head,merge_base=git("merge-base",head,base),
                 changed_since_base=changed_since(base,live))

if __name__=="__main__":
    ap=argparse.ArgumentParser(description="Single protected-main write gate")
    ap.add_argument("command",choices=["acquire","check","release","show"])
    ap.add_argument("--head",default="HEAD")
    ap.add_argument("--ref",required=True)
    ap.add_argument("--owner")
    ap.add_argument("--base")
    ap.add_argument("--pr")
    args=ap.parse_args()
    try:
        if args.command=="check":
            check_git(args.ref,args.head)
        elif args.command=="show":
            print(json.dumps(next((l for l in holders(read_control(args.ref)[2]) if l["branch"]==args.ref),None)))
        elif args.command=="release":
            print(release_git(owner=args.owner,ref=args.ref,pr=args.pr))
        else:
            print(acquire_git(owner=args.owner,ref=args.ref,base=args.base))
    except (Hold,ValueError,KeyError,TypeError) as exc:
        ap.exit(1,"Write gate held: "+str(exc)+"\n")
