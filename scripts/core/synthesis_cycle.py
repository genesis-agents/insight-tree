"""Candidate deterministic calendar and append-only revision planner.

No I/O, scheduling, Git writes, HTTP polling or lock changes. The caller must
hold the existing research lease and obtain the existing writer lease before
publishing through a protected PR.
"""
from dataclasses import dataclass
from datetime import date, timedelta
import calendar

CADENCES = ("weekly", "monthly", "quarterly", "yearly")
# A cadence added after the campaign started begins at its own introduction date, so its
# first report is the period closed then (yearly: 2026), not one reaching back before it.
CADENCE_SINCE = {"yearly": date(2027, 1, 1)}


@dataclass(frozen=True, order=True)
class Period:
    cadence: str
    start: date
    end: date

    @property
    def key(self):
        return f"{self.cadence}-{self.end.isoformat()}"


def containing(day, cadence):
    if cadence == "weekly":
        start = day - timedelta(days=day.weekday())
        end = start + timedelta(days=6)
    elif cadence == "monthly":
        start = day.replace(day=1)
        end = day.replace(day=calendar.monthrange(day.year, day.month)[1])
    elif cadence == "quarterly":
        month = ((day.month - 1) // 3) * 3 + 1
        start = date(day.year, month, 1)
        final_month = month + 2
        end = date(day.year, final_month, calendar.monthrange(day.year, final_month)[1])
    elif cadence == "yearly":
        start = date(day.year, 1, 1)
        end = date(day.year, 12, 31)
    else:
        raise ValueError("unknown cadence")
    return Period(cadence, start, end)


def last_closed(today, cadence):
    """No report for an open calendar window; date is already Toronto local."""
    return containing(containing(today, cadence).start - timedelta(days=1), cadence)


def missing_initial_periods(today, latest_published):
    """Find each missing completed period, including skipped service windows.
    If a cadence was never published, begin with only its last closed window.
    """
    due = []
    for cadence in CADENCES:
        last = last_closed(today, cadence)
        prior = latest_published.get(cadence)
        if prior is not None and (containing(prior, cadence).end != prior or prior >= today):
            raise ValueError("invalid, open, or future publication watermark")
        if prior is None:
            due.append(last)
            continue
        end = prior
        while end < last.end:
            period = containing(end + timedelta(days=1), cadence)
            if period.end > last.end:
                raise ValueError("period watermark is not aligned with cadence")
            due.append(period)
            end = period.end
    return sorted(due, key=lambda p: (p.end, CADENCES.index(p.cadence)))


def revision_path(period, revision):
    if type(revision) is not int or revision < 1:
        raise ValueError("invalid revision")
    suffix = "" if revision == 1 else f"-r{revision:03d}"
    return f"synthesis/{period.key}{suffix}.json"


def review_delta(period, current_events, last_reviewed_ids):
    """Only newly verified exact-dated in-window evidence can trigger this review.
    Other evidence remains subject to existing v3 intake triage; no silent discard.
    """
    return frozenset(
        evidence_id for evidence_id, event_day in current_events.items()
        if event_day is not None and period.start <= event_day <= period.end
        and evidence_id not in last_reviewed_ids
    )


def decide_revision(period, previous_revision, new_ids, material_change, explanation):
    """Materiality is an independently sourced research decision, not a count.
    Empty/unchanged reviews must be committed to the existing checkpoint by caller.
    """
    if type(previous_revision) is not int or previous_revision < 1:
        raise ValueError("existing revision required")
    if not isinstance(material_change, bool) or not isinstance(explanation, str) or not explanation.strip():
        raise ValueError("explicit materiality decision and rationale required")
    if material_change and not new_ids:
        raise ValueError("revision requires new verified triggering evidence")
    if not new_ids:
        return {"action": "none", "reason": explanation}
    if not material_change:
        return {"action": "record_review", "period": period.key,
                "reviewed_ids": sorted(new_ids), "reason": explanation}
    return {"action": "publish_revision", "period": period.key,
            "previous_report": revision_path(period, previous_revision),
            "path": revision_path(period, previous_revision + 1),
            "revision": previous_revision + 1,
            "new_evidence_ids": sorted(new_ids), "reason": explanation}

# Exact report identities; r001 is always the unsuffixed initial report.
import re
REPORT = re.compile(r'synthesis/(baseline|weekly|monthly|quarterly|yearly)-(\d{4}-\d{2}-\d{2})(?:-r(\d{3,}))?\.json')

def report_parts(path):
    m=REPORT.fullmatch(path)
    if not m:raise ValueError("invalid report path")
    cadence,end,num=m.groups();end=date.fromisoformat(end)
    number=int(num) if num else 1
    if num and (number<2 or num!=f"{number:03d}" or cadence=="baseline"):
        raise ValueError("invalid canonical revision")
    return cadence,end,number

def report_file(path):
    try:report_parts(path);return True
    except (ValueError,TypeError):return False

def published_periods(reports):
    groups={}
    for path in reports:
        c,e,n=report_parts(path);key=c,e
        groups.setdefault(key,[]).append((n,path))
    result={}
    for key,rows in groups.items():
        rows.sort()
        if [x[0] for x in rows]!=list(range(1,len(rows)+1)):
            raise ValueError("non-contiguous revision history")
        result[key]=rows[-1][1]
    return result

def verified_events(reg):
    out={}
    for n in reg['nodes']:
        if n.get('kind')!='evidence' or n.get('status')!='已核实' or not n.get('event_key') or not n.get('source_url','').startswith('https://'):continue
        s=n.get('event_date')
        try:
            d=date.fromisoformat(s)
            out[n['id']]=d if s==d.isoformat() else None
        except (ValueError,TypeError):out[n['id']]=None
    return out

def predecessor(reports,path):
    c,e,n=report_parts(path);latest=published_periods(reports)
    if n>1:
        p=latest.get((c,e))
        if p is None or report_parts(p)[2]!=n-1:raise ValueError("must append next exact revision")
        return p
    if (c,e) in latest:raise ValueError("initial report already exists")
    prev=[(d,p) for (k,d),p in latest.items() if k==c and d<e]
    if not prev and c!='baseline':prev=[(d,p) for (k,d),p in latest.items() if k=='baseline' and d<=e]
    return max(prev)[1] if prev else None

def plan(today,base,reports,reg,read_registry,state=None):
    """Independent calendar/revision units from exact main history. No writes.
    Review receipts for an exact predecessor are only usable for covered IDs.
    """
    latest=published_periods(reports)
    events=verified_events(reg);units=[]
    # Freeze the first eligible closed period at the campaign anchor (or earliest
    # published review date when a ledger is unavailable). No first-report backlog
    # may vanish merely because the calendar rolls to a new month/quarter.
    anchor_raw=(state or {}).get('as_of')
    anchors=[date.fromisoformat(r['review_date']) for r in reports.values() if r.get('review_date')]
    anchor=date.fromisoformat(anchor_raw) if anchor_raw else (min(anchors) if anchors else today)
    if anchor>today:raise ValueError("campaign anchor is in the future")
    for c in CADENCES:
        last=last_closed(today,c)
        if c in CADENCE_SINCE and today<CADENCE_SINCE[c]:continue
        cad_anchor=max(anchor,CADENCE_SINCE.get(c,anchor))
        observed=sorted(e for k,e in latest if k==c and e<today)
        start=min(last_closed(cad_anchor,c).start, containing(observed[0],c).start) if observed else last_closed(cad_anchor,c).start
        while start<=last.start:
            p=containing(start,c)
            if (c,p.end) not in latest:
                units.append(dict(action='initial',cadence=c,period_start=p.start.isoformat(),period_end=p.end.isoformat(),path=revision_path(p,1),base_sha=base))
            start=p.end+timedelta(days=1)
    for (c,e),path in latest.items():
        if c not in CADENCES or e>=today:continue
        p=containing(e,c);r=reports[path]
        before=set(verified_events(read_registry(r['base_sha'])))
        for receipt in (state or {}).get('synthesis_reviews',[]):
            if receipt.get('report')==path and receipt.get('period_end')==e.isoformat():
                before.update(receipt.get('reviewed_ids',[]))
        ids=review_delta(p,events,before)
        if ids:units.append(dict(action='review',cadence=c,period_start=p.start.isoformat(),period_end=e.isoformat(),
                                path=revision_path(p,report_parts(path)[2]+1),previous_report=path,new_evidence_ids=sorted(ids),base_sha=base))
    # Missing reports first, newest closed period first: the latest week/month feeds the next
    # round of growth, while an old backlog stays queued (it never vanishes) instead of making
    # every new report wait behind it. Revisions of published reports come after all gaps.
    return sorted(units,key=lambda u:(u['action']!='initial',-date.fromisoformat(u['period_end']).toordinal(),CADENCES.index(u['cadence'])))

def validate_unit(unit,today):
    if not isinstance(unit,dict):raise ValueError("exact synthesis planner unit required")
    common={'action','cadence','period_start','period_end','path','base_sha'}
    review=unit.get('action')=='review'
    if set(unit)!=(common|({'previous_report','new_evidence_ids'} if review else set())):raise ValueError("invalid synthesis plan fields")
    if unit['action'] not in ('initial','review') or not re.fullmatch(r'[a-f0-9]{40}',unit['base_sha']):raise ValueError("invalid synthesis plan")
    c,e,n=report_parts(unit['path'])
    if c not in CADENCES or c!=unit['cadence'] or e!=date.fromisoformat(unit['period_end']) or e>=today or containing(e,c).start!=date.fromisoformat(unit['period_start']):
        raise ValueError("only exact closed periods admitted")
    if review:
        ids=unit['new_evidence_ids']
        if n<2 or report_parts(unit['previous_report'])!=(c,e,n-1) or not isinstance(ids,list) or not ids or len(ids)!=len(set(ids)) or not all(isinstance(i,str) and i.startswith('e-') for i in ids):
            raise ValueError("exact preceding revision/new event IDs required")
    elif n!=1:raise ValueError("initial report cannot be revision")
    return unit

def record_close(state,unit,receipt,now):
    if not isinstance(receipt,dict) or not isinstance(receipt.get('reason'),str) or not receipt['reason'].strip():raise ValueError("explicit synthesis receipt required")
    status=receipt.get('status')
    if status=='not_attempted':
        if set(receipt)!={'status','reason'}:raise ValueError("invalid unused turn")
    elif status=='published':
        if set(receipt)!={'status','reason','path','merge_commit'} or receipt['path']!=unit['path'] or not re.fullmatch(r'[a-f0-9]{40}',receipt['merge_commit']):
            raise ValueError("verified publication receipt required")
    elif status=='no_material_change':
        if set(receipt)!={'status','reason','reviewed_ids'} or unit['action']!='review' or sorted(receipt['reviewed_ids'])!=sorted(unit['new_evidence_ids']):
            raise ValueError("no-material receipt must explicitly review exact planned IDs")
        state.setdefault('synthesis_reviews',[]).append({'base_sha':unit['base_sha'],'report':unit['previous_report'],'period_end':unit['period_end'],
            'reviewed_ids':receipt['reviewed_ids'],'reason':receipt['reason'],'checked_at':now})
    else:raise ValueError("invalid synthesis receipt")
    return state

def main():
    import argparse,json,subprocess
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--today',required=True);p.add_argument('--state');p.add_argument('--base',default='refs/remotes/origin/main')
    a=p.parse_args()
    g=lambda *args:subprocess.check_output(['git',*args],text=True).strip()
    base=g('rev-parse',a.base)
    show=lambda sha,path:json.loads(g('show',f'{sha}:{path}'))
    reports={path:show(base,path) for path in g('ls-tree','-r','--name-only',base,'synthesis').splitlines() if report_file(path)}
    state=json.load(open(a.state,encoding='utf-8')) if a.state else {}
    from derived import registry_at
    print(json.dumps(plan(date.fromisoformat(a.today),base,reports,registry_at(base),registry_at,state),ensure_ascii=False,indent=2))

if __name__=='__main__':main()
