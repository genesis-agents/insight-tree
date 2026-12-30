"""Deterministic scheduler state transitions. Transport must commit via Git ref CAS.

No external requests are issued by this module. A GitHub-hosted dispatcher must
count requests including admission and checkpoint writes and use a fresh head
for each transition. A timeout does NOT authorize takeover.
"""
import sys as _sys, pathlib as _pl  # scripts/ is grouped into subfolders; make sibling groups importable
_sys.path[:0] = [str(_pl.Path(__file__).resolve().parents[1] / _d) for _d in ('core', 'guards', 'pipeline', 'tests')]
from copy import deepcopy
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo
import argparse, json, re, sys

TZ=ZoneInfo("America/Toronto")
HOURS=(7,10,13,16)
WINDOWS=(0,30,90,365)
ROLES=("discovery","structure","trend","synthesis","maintenance")
LIMIT=20
MAX_DAILY=80

from growth_policy import discovery_plan, maintenance_plan, close_growth
from synthesis_cycle import validate_unit, record_close
from layer_growth import validate_unit as validate_layer_unit, close_layer, choose as choose_layer, tasks as layer_tasks

class Hold(ValueError): pass

def dt(s):
    d=datetime.fromisoformat(s.replace("Z","+00:00"))
    if d.tzinfo is None: raise Hold("timestamp must have timezone")
    return d.astimezone(timezone.utc)

def iso(d): return d.astimezone(timezone.utc).isoformat().replace("+00:00","Z")
def initial(as_of):
    date.fromisoformat(as_of)
    return dict(version=1, as_of=as_of, mode="backfill", lease=None, days={},
                cooldown_until=None, consecutive_429=0, halted=False, halt_reason=None,
                updated_at=None, rounds=[], coverage={}, next_cursor=None,
                checkpoint_issue="https://github.com/genesis-agents/insight-tree/issues/129")

def reserve(s, *, slot, owner, role, now, growth_context=None, synthesis_context=None, layer_context=None):
    s=deepcopy(s); t=dt(now)
    if s["version"]!=1 or s["halted"] or s["lease"]: raise Hold("held or active lease")
    if s["cooldown_until"] and t<dt(s["cooldown_until"]): raise Hold("cooldown")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}",slot): raise Hold("invalid slot timestamp")
    planned=datetime.fromisoformat(slot).replace(tzinfo=TZ)
    trial=s.get("trial")
    manual=False
    if trial is not None:
        if trial.get("status")!="armed" or trial.get("allowed_slot")!=slot or trial.get("auto_retry") is not False:
            raise Hold("trial not armed for this exact slot")
        manual=trial.get("kind")=="manual"
        if manual and not re.fullmatch(r"manual-[a-z0-9-]{8,80}",trial.get("authorization","")):
            raise Hold("missing one-time manual authorization")
    if not manual and (planned.hour not in HOURS or planned.minute or planned.second or planned.microsecond):
        raise Hold("not a scheduled slot")
    if abs((t-planned.astimezone(timezone.utc)).total_seconds())>900: raise Hold("outside authorized slot")
    if role not in ROLES or not re.fullmatch(r"[A-Za-z0-9_-]{8,128}",owner): raise Hold("invalid owner/role")
    day=planned.date().isoformat()
    b=s["days"].setdefault(day,{"reserved":0,"slots":[]})
    transfer=None
    if manual and trial.get("maintenance_transfer") is not None:
        x=trial["maintenance_transfer"]
        if not isinstance(x,dict) or set(x)!={"source_at","used_before_conversion","reserved"} or x["reserved"]!=LIMIT:
            raise Hold("invalid maintenance transfer")
        if role!="trend" or trial.get("theme")!="security" or t.astimezone(TZ).date().isoformat()!=day:
            raise Hold("converted trial only permits current-day security trend validation")
        matches=[r for r in b.get("maintenance_reservations",[]) if r.get("at")==x["source_at"] and r.get("kind")=="operator-cleanup"]
        if len(matches)!=1 or type(x["used_before_conversion"]) is not int or not 0<=x["used_before_conversion"]<=matches[0].get("reserved",0)-LIMIT:
            raise Hold("insufficient unused authorized maintenance reservation")
        if b["reserved"]<matches[0]["reserved"] or any(y.get("source_at")==x["source_at"] or y.get("authorization")==trial["authorization"] for v in s["days"].values() for y in v.get("trial_transfers",[])):
            raise Hold("maintenance reservation already converted or inconsistent")
        transfer={**x,"authorization":trial["authorization"],"slot":slot,"owner":owner,"role":role,"theme":"security"}
    if slot in b["slots"] or (transfer is None and b["reserved"]+LIMIT>MAX_DAILY): raise Hold("slot or daily limit exhausted")
    if any(x["owner"]==owner for x in s["rounds"]): raise Hold("duplicate owner")
    # Reserve at least two of the four ordinary turns for fresh discovery
    # if all slots run; non-discovery roles share the remaining two.
    if transfer is None and role!="discovery" and sum(r.get("slot","")[:10]==day and r.get("role")!="discovery"
                                for r in s["rounds"])>=2:
        raise Hold("two non-discovery turns already used; preserve fresh discovery")
    plan=None
    if role in ("discovery","maintenance"):
        if not isinstance(growth_context,dict): raise Hold("exact main growth context required")
        try:
            if role=="discovery":
                if set(growth_context)!={"registry","radar","base_sha"}:raise ValueError("invalid growth context")
                s["growth"],plan=discovery_plan(s,**growth_context)
            else:
                if set(growth_context)!={"registry","base_sha","work_id","proof"}:raise ValueError("invalid maintenance context")
                s["growth"],plan=maintenance_plan(s,**growth_context)
                # Consume the proof and maintenance turn atomically at admission,
                # not just normal close. A crash/429 cannot reopen the same proof.
                s["growth"]["last_maintenance_attempt"]=s["growth"]["discovery_attempts"]
                s["growth"]["deferred"][plan["work_id"]]["last_proof"]=plan["proof"]["artifact"]
        except (ValueError,KeyError,TypeError) as e: raise Hold(str(e)) from e
    synth=None
    if role=="synthesis":
        try:synth=validate_unit(synthesis_context,planned.date())
        except (ValueError,KeyError,TypeError) as e:raise Hold(str(e)) from e
    elif synthesis_context is not None:raise Hold("synthesis plan requires synthesis role")
    layer=None
    if role in ("structure","trend"):
        try:
            if not isinstance(layer_context,dict) or set(layer_context)!={"registry","base_sha","unit"}:raise ValueError("exact layer context required")
            layer=validate_layer_unit(layer_context["unit"],layer_context["registry"],layer_context["base_sha"],s,role)
        except (ValueError,KeyError,TypeError) as e:raise Hold(str(e)) from e
    elif layer_context is not None:raise Hold("layer context requires structure or trend role")
    if transfer is not None and (layer is None or layer.get("theme")!="security"):
        raise Hold("trial must use exact security trend work unit")
    b["slots"].append(slot)
    if transfer is None:b["reserved"]+=LIMIT
    else:b.setdefault("trial_transfers",[]).append(transfer) # already reserved: no double charge, no refund
    s["lease"]={"slot":slot,"owner":owner,"role":role,"started_at":iso(t),
                "deadline":iso(t+timedelta(minutes=10)),"requests":None,"phase":"admitted",
                "cursor":s["next_cursor"]}
    if plan is not None:s["lease"]["growth_plan"]=plan
    if synth is not None:s["lease"]["synthesis_plan"]=synth
    if layer is not None:s["lease"]["layer_plan"]=layer
    if transfer is not None:s["lease"]["maintenance_transfer"]=transfer
    if trial is not None:
        trial.update(status="in_progress",owner=owner)
    s["updated_at"]=iso(t)
    return s

def dispatch(s,*,slot,owner,now,registry,radar,base_sha,synthesis_units):
    """The sole ordinary entrance derives role and exact unit; no manual role preference."""
    if s.get("lease") or s.get("halted"):raise Hold("held or active lease")
    try:selection=choose_layer(s,registry,base_sha,synthesis_units,slot[:10])
    except (ValueError,KeyError,TypeError) as e:raise Hold(str(e)) from e
    role=selection["role"];unit=selection["unit"]
    kw={}
    if role=="discovery":kw["growth_context"]={"registry":registry,"radar":radar,"base_sha":base_sha}
    elif role=="synthesis":kw["synthesis_context"]=unit
    else:kw["layer_context"]={"registry":registry,"base_sha":base_sha,"unit":unit}
    return reserve(s,slot=slot,owner=owner,role=role,now=now,**kw)

def reserve_converted_trial(s,*,slot,owner,now,registry,base_sha,authorization,source_at,used_before_conversion):
    """One exact security trend trial using 20 already-reserved maintenance calls.
    The only state transition creates both the trial authorization and its lease;
    commit the result using normal control-ref CAS before any research.
    Ordinary dispatch and its 80/day limit are unchanged.
    """
    if s.get("trial") is not None or s.get("lease") or s.get("halted"):
        raise Hold("existing trial, active lease or halt")
    try:units=layer_tasks(registry,base_sha,s,"trend")
    except (ValueError,KeyError,TypeError) as e:raise Hold(str(e)) from e
    if not units or units[0]["theme"]!="security":raise Hold("no exact next security trend unit")
    x=deepcopy(s)
    x["trial"]={"kind":"manual","status":"armed","auto_retry":False,"allowed_slot":slot,
                "authorization":authorization,"theme":"security","maintenance_transfer":{
                   "source_at":source_at,"used_before_conversion":used_before_conversion,"reserved":LIMIT}}
    return reserve(x,slot=slot,owner=owner,role="trend",now=now,
                   layer_context={"registry":registry,"base_sha":base_sha,"unit":units[0]})


def progress(s, *, owner, now, requests, phase, cursor=None, units=()):
    s=deepcopy(s); t=dt(now); l=s["lease"]
    if not l or l["owner"]!=owner: raise Hold("stale owner")
    if t<dt(l["started_at"]): raise Hold("time reversed")
    if type(requests) is not int or not 0<=requests<=LIMIT or (l["requests"] is not None and requests<l["requests"]): raise Hold("bad request count")
    if phase not in ("admitted","scan","historical","intake","structure","trend","synthesis","checkpoint","verify"):
        raise Hold("unknown phase")
    if cursor is not None and (not isinstance(cursor,str) or len(cursor)>512): raise Hold("bad cursor")
    # A late checkpoint is allowed, but not new active research past the deadline.
    if t>dt(l["deadline"]) and phase not in ("checkpoint","verify"): raise Hold("deadline")
    for u in units:
        domain=u["domain"]; w=u["window"]; status=u["status"]
        if not re.fullmatch(r"[a-z0-9.-]+\.[a-z]{2,63}",domain) or w not in WINDOWS or status not in ("partial","blocked","complete"): raise Hold("bad coverage unit")
        if not isinstance(u.get("note"),str) or not u["note"].strip(): raise Hold("coverage lacks scope/limits")
        if w:
            end=date.fromisoformat(s["as_of"]); start=end-timedelta(days=w)
            if u.get("from")!=start.isoformat() or u.get("to")!=end.isoformat(): raise Hold("incorrect frozen window")
        if status=="complete":
            if not u.get("enumeration_exhausted") or not re.fullmatch(r"discovery/runs/\d{4}-\d{2}-\d{2}-[a-z0-9-]+\.json",u.get("audit_path","")):
                raise Hold("complete requires exhausted accessible enumeration and published audit path")
        key=domain+"|"+str(w)
        # Never downgrade already verified completion in the same frozen campaign.
        if s["coverage"].get(key,{}).get("status")=="complete" and status!="complete": continue
        s["coverage"][key]={**u,"updated_at":iso(t)}
    l.update(requests=requests,phase=phase,cursor=cursor)
    s["next_cursor"]=cursor; s["updated_at"]=iso(t)
    return s

def close(s, *, owner, now, requests, outcome, note, cursor=None, retry_after_seconds=0, previous_terminated=False, growth_receipt=None, synthesis_receipt=None, layer_receipt=None):
    s=deepcopy(s); t=dt(now); l=s["lease"]
    if not l or l["owner"]!=owner: raise Hold("stale owner")
    if t<dt(l["started_at"]): raise Hold("time reversed")
    if requests is not None and (type(requests) is not int or not 0<=requests<=LIMIT or (l["requests"] is not None and requests<l["requests"])): raise Hold("bad request count")
    if outcome not in ("completed","budget","paused","429","uncertain"): raise Hold("bad outcome")
    if not isinstance(note,str) or not note.strip(): raise Hold("missing outcome detail")
    if outcome in ("429","uncertain") and not previous_terminated: raise Hold("must confirm previous run terminated before recovery")
    if outcome=="429":
        n=s["consecutive_429"]+1; s["consecutive_429"]=n
        if type(retry_after_seconds) is not int or retry_after_seconds<0: raise Hold("bad retry-after")
        min_seconds=(1800,3600,7200)[min(n-1,2)]
        s["cooldown_until"]=iso(t+timedelta(seconds=max(min_seconds,retry_after_seconds)))
        if n>=3: s["halted"]=True; s["halt_reason"]="429"
    elif outcome=="uncertain": s["halted"]=True; s["halt_reason"]="uncertain"
    else: s["consecutive_429"]=0; s["cooldown_until"]=None
    plan=l.get("growth_plan")
    if plan is not None and outcome not in ("429","uncertain"):
        if isinstance(growth_receipt,dict) and growth_receipt.get("status")!="not_attempted" and not requests:
            raise Hold("no recorded requests for claimed actual work")
        try:close_growth(s["growth"],plan,growth_receipt,iso(t))
        except (ValueError,KeyError,TypeError) as e: raise Hold(str(e)) from e
    elif growth_receipt is not None: raise Hold("no usable growth plan or uncertain outcome")
    sp=l.get("synthesis_plan")
    if sp is not None and outcome not in ("429","uncertain"):
        if isinstance(synthesis_receipt,dict) and synthesis_receipt.get("status")!="not_attempted" and not requests:raise Hold("no recorded requests for actual synthesis work")
        try:record_close(s,sp,synthesis_receipt,iso(t))
        except (ValueError,KeyError,TypeError) as e:raise Hold(str(e)) from e
    elif synthesis_receipt is not None:raise Hold("no usable synthesis plan")
    lp=l.get("layer_plan")
    if lp is not None and outcome not in ("429","uncertain"):
        if isinstance(layer_receipt,dict) and layer_receipt.get("status")!="not_attempted" and not requests:raise Hold("actual review requires recorded requests")
        if isinstance(layer_receipt,dict) and layer_receipt.get('status')=='partial' and (requests is None or requests<len(layer_receipt.get('source_checks',[]))):raise Hold('one real request per recorded source check required')
        try:close_layer(s,lp,layer_receipt,iso(t))
        except (ValueError,KeyError,TypeError) as e:raise Hold(str(e)) from e
    elif layer_receipt is not None:raise Hold("no usable layer plan or uncertain outcome")
    s["rounds"].append({**l,"requests":requests,"ended_at":iso(t),"outcome":outcome,"note":note,"cursor":cursor,
                        **({"growth_receipt":growth_receipt} if plan is not None and growth_receipt is not None else {}),
                        **({"synthesis_receipt":synthesis_receipt} if sp is not None and synthesis_receipt is not None else {}),
                        **({"layer_receipt":layer_receipt} if lp is not None and layer_receipt is not None else {})})
    trial=s.get("trial")
    if trial is not None:
        if trial.get("status")!="in_progress" or trial.get("owner")!=owner: raise Hold("trial ownership mismatch")
        trial.update(status="awaiting_review",outcome=outcome)
        if trial.get("maintenance_transfer") is not None and outcome not in ("429","uncertain"):
            # User explicitly authorized automatic restoration after clean close.
            s.setdefault("manual_trial_history",[]).append({**trial,"status":"closed","closed_at":iso(t),"requests":requests})
            s.pop("trial")
        else:
            s["halted"]=True
            s["halt_reason"]="trial_429" if outcome=="429" else "trial_complete" if outcome!="uncertain" else "uncertain"
    s["lease"]=None; s["next_cursor"]=cursor; s["updated_at"]=iso(t)
    return s

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=["init","dispatch","reserve","reserve_converted_trial","progress","close"])
    p.add_argument("input",help="JSON arguments or '-' to read stdin")
    args=p.parse_args()
    payload=json.load(sys.stdin) if args.input=="-" else json.loads(args.input)
    if args.action=="init": result=initial(**payload)
    else:
        state=payload.pop("state")
        result={"dispatch":dispatch,"reserve":reserve,"reserve_converted_trial":reserve_converted_trial,"progress":progress,"close":close}[args.action](state,**payload)
    print(json.dumps(result,ensure_ascii=False,indent=2))
