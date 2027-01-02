"""Four-layer work admission over the existing scheduler. No external I/O.
Only evidence-backed queues; work fingerprints survive base/date churn.
"""
from datetime import date
from hashlib import sha256
import json,re
from collections import Counter
from signal_review import groups as review_groups

ROLES=('discovery','structure','trend','synthesis')
# Leaves verified at intake within this many days need no second source read before a trend
# draft cites them; only older leaves are re-opened. Re-reading every recent source made a
# 17-leaf group cost more than one 20-request slot, so drafts never finished.
FRESH_DAYS=120
BIND_BATCH=15
SHA=re.compile(r'[a-f0-9]{40}')
def check(ok,msg):
    if not ok:raise ValueError(msg)
def digest(obj):
    return sha256(json.dumps(obj,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def index(reg):
    by={n['id']:n for n in reg['nodes']}
    def root(i):
        used=set()
        while i in by and i not in used:
            used.add(i);n=by[i]
            if n['kind']=='theme':return i
            i=n.get('parent')
        return None
    return by,root
def facts(reg):
    by,root=index(reg)
    return by,root,{i:n for i,n in by.items() if n['kind']=='evidence' and n.get('status')=='已核实' and n.get('event_key') and n.get('source_url','').startswith('https://')}
def owner_queues(reg):
    o=reg.get('ontology',{});t=reg.get('trends',{})
    tasks=Counter(x['kind'] for x in o.get('research',{}).get('tasks',[]))
    pending=[c for c in t.get('candidates',[]) if c.get('review_state','待Agent复核') not in ('已批准','Agent研究追踪','明确拒绝')]
    return {'agent':{'待命题化':sum(c['state']=='待命题化' for c in t.get('clusters',[])),
        '候选复核':len(pending),**dict(tasks)},
        'agent_adoption':{'正式命题采纳候选':sum(c.get('review_state')=='Agent研究追踪' for c in t.get('candidates',[]))},'formal_approved':sum(c.get('review_state')=='已批准' for c in t.get('candidates',[]))}
def tasks(reg,base,state,role):
    check(role in ('structure','trend') and SHA.fullmatch(base),'invalid layer context')
    by,root,ev=facts(reg);themes={i:n for i,n in by.items() if n['kind']=='theme'}
    history=state.get('layer_growth',{}).get('reviews',{})
    turns=state.get('layer_growth',{}).get('turns',{})
    out=[]
    asof=reg.get('trends',{}).get('as_of')
    def fresh(i):
        try:return (date.fromisoformat(asof)-date.fromisoformat(ev[i].get('checked_date') or ev[i].get('updated_at') or '')).days<=FRESH_DAYS
        except (TypeError,ValueError):return False
    def add(subject,theme,ids,extra,group=None):
        if not theme or not ids:return
        ids=sorted(set(ids)&ev.keys())
        if not ids:return
        fp=digest([role,subject,ids,extra,{i:ev[i]['source_url'] for i in ids}] if role=='trend' else [role,subject,ids,extra])
        key=f'{role}:{subject}'
        prior=history.get(key,{})
        if prior.get('fingerprint')==fp and group is None:return
        unit={'role':role,'subject':subject,'theme':theme,'base_sha':base,'evidence_ids':ids,'fingerprint':fp,'key':key}
        if group is not None:unit['group']=group
        if role=='trend' and not subject.startswith(('adopt|','bind|')):
            unit['source_urls']={i:ev[i]['source_url'] for i in ids}
            prior=state.get('layer_growth',{}).get('checkpoints',{}).get(key,{})
            # Source checks are per leaf: a new leaf joining the group must not discard them.
            checks=[x for x in prior.get('checks',[]) if x.get('evidence_id') in unit['source_urls'] and x.get('source_url')==unit['source_urls'][x['evidence_id']]]
            unit['source_checks']=checks
            unit['checkpoint_at']=prior.get('checked_at') if checks else None
            unit['fresh_evidence_ids']=sorted(i for i in ids if fresh(i))
            unit['remaining_evidence_ids']=sorted(set(ids)-{x['evidence_id'] for x in checks}-set(unit['fresh_evidence_ids']))
        out.append(unit)
    def cluster_theme(c):
        counts=Counter(root(i) for i in c['evidence_ids'] if root(i))
        t=root(c['id']) if c['kind']=='node' else None
        return t or (sorted(counts,key=lambda i:(-counts[i],i))[0] if counts else None)
    if role=='structure':
        for theme in themes:
            related=[c for c in reg.get('trends',{}).get('clusters',[]) if cluster_theme(c)==theme]
            ids=[i for i in ev if root(i)==theme]
            # Real existing structure is part of the fingerprint, so a published
            # branch or new evidence reopens this review; base-only change does not.
            shape=sorted(i for i,n in by.items() if root(i)==theme and n['kind'] in ('theme','domain','branch','trend'))
            if related:
                for c in related:
                    same_theme=[i for i in c['evidence_ids'] if root(i)==theme]
                    add(c['kind']+'|'+c['id'],theme,same_theme,shape)
            else:add(theme,theme,ids,shape)
    else:
        # Cheapest, highest-yield work first: compare queued leaves with approved propositions.
        queue=reg.get('trends',{}).get('binding_queue',[])
        for pid in sorted({q['id'] for q in queue}):
            ids=[q['evidence_id'] for q in queue if q['id']==pid][:BIND_BATCH]
            add('bind|'+pid,root(pid),ids,pid)
        for g in review_groups(reg.get('trends',{}).get('clusters',[]),by):
            add(g['key'],g['theme'],g['evidence_ids'],g['fingerprint'],g)
        for c in reg.get('trends',{}).get('candidates',[]):
            if c.get('review_state')=='已批准':continue
            cl=next((x for x in reg['trends'].get('clusters',[]) if x['kind']==c['cluster']['kind'] and x['id']==c['cluster']['id']),None)
            all_ids=set(c['evidence_ids'])|set(cl['evidence_ids'] if cl else [])
            if c.get('group_review'):all_ids|={i for m in c['group_review']['members'] for i in m['evidence_ids']}
            latest=c.get('latest_review')
            if latest and all_ids<=set(latest.get('reviewed_ids',[])):
                if c['review_state']=='Agent研究追踪':
                    add('adopt|'+c['path'],root(c['parent']),all_ids,latest['path'])
                continue
            add(c['path'],root(c['parent']),all_ids,c['proposition'])
    # Within a layer, prioritize never-served themes (security wins density tie)
    # and never-served work rather than perpetually favoring high-volume areas.
    density=Counter(root(i) for i in ev)
    def sort(x):
        turn=turns.get(x['key'],'');theme_turn=turns.get(role+':'+x['theme'],'')
        kind=0 if x['subject'].startswith(('trends/candidates/','adopt|','bind|')) else 1 if x['subject'].startswith('node|') else 2
        if role=='trend' and x['subject'].startswith('bind|'):
            return (False,turn,'',0,kind,-len(x['evidence_ids']),x['subject'])
        if role=='trend':
            # Give a fully checkpointed unit ONE timely publication opportunity;
            # if publishing blocks, subsequent attempts return to the fair queue.
            ready=(not x.get('remaining_evidence_ids') and (bool(x.get('source_checks')) or bool(x.get('fresh_evidence_ids'))) and x.get('checkpoint_at')==turn) or (x['subject'].startswith('adopt|') and not turn)
            return (not ready,turn,theme_turn,density[x['theme']],kind,-len(x['evidence_ids']),x['subject'])
        return (theme_turn,turn,density[x['theme']],kind,-len(x['evidence_ids']),x['subject'])
    return sorted(out,key=sort)
def choose(state,reg,base,units,day):
    """Route an existing slot, without inventing another slot or quota."""
    date.fromisoformat(day);check(SHA.fullmatch(base),'invalid exact main')
    b=state.get('days',{}).get(day,{});remaining=(80-b.get('reserved',0))//20
    check(remaining>0,'daily budget exhausted')
    # Since 2027-01-02 (operator decision) fresh discovery is done twice a day by the
    # morning/evening star-digest engine, so every ordinary turn here goes to the research
    # layers; discovery is only the fallback when no layer has work.
    q={k:tasks(reg,base,state,k) for k in ('structure','trend')}
    if units:
        check(all(x.get('base_sha')==base for x in units),'stale synthesis unit')
        q['synthesis']=units
    eligible=[k for k,v in q.items() if v]
    if not eligible:return {'role':'discovery','unit':None}
    # A closed period's missing report gets a turn every day: the first turn of a day
    # goes to synthesis while any initial report is due and synthesis has not run today.
    today=[r for r in state.get('rounds',[]) if r.get('slot','')[:10]==day]
    if 'synthesis' in eligible and units[0]['action']=='initial' and not any(r.get('role')=='synthesis' for r in today):
        return {'role':'synthesis','unit':units[0]}
    last={r:max((x.get('ended_at','') for x in state.get('rounds',[]) if x.get('role')==r),default='') for r in eligible}
    # On first bootstrap prioritize a historic missing initial report, then
    # rotate across independent downstream layers according to last service.
    role=min(eligible,key=lambda r:(last[r],0 if r=='synthesis' and units and units[0]['action']=='initial' else 1,
                                    ('trend','structure','synthesis').index(r)))
    return {'role':role,'unit':q[role][0]}
def validate_unit(unit,reg,base,state,role):
    expected=tasks(reg,base,state,role)
    check(expected and unit==expected[0],'exact next layer work unit required')
    return unit
def close_layer(state,unit,receipt,now):
    check(isinstance(receipt,dict) and isinstance(receipt.get('reason'),str) and receipt['reason'].strip(),'explicit layer receipt required')
    status=receipt.get('status')
    common={'status','reason'}
    g=state.setdefault('layer_growth',{'reviews':{},'turns':{}})
    g['turns'][unit['role']+':'+unit['theme']]=now
    g['turns'][unit['key']]=now
    if status=='partial':
        check('remaining_evidence_ids' in unit and set(receipt)==common|{'source_checks'},'partial only for exact source-review task')
        prior=unit.get('source_checks',[]);new=receipt['source_checks']
        check(isinstance(new,list) and new,'nonempty source proof required')
        seen={x['evidence_id'] for x in prior}
        for x in new:
            check(set(x)=={'evidence_id','source_url','finding','boundary'} and x['evidence_id'] in unit['remaining_evidence_ids'] and x['evidence_id'] not in seen,'unique exact remaining source check required')
            check(isinstance(x['source_url'],str) and x['source_url']==unit['source_urls'][x['evidence_id']] and all(isinstance(x[k],str) and len(x[k].strip())>=8 for k in ('finding','boundary')),'source check requires URL, finding and boundary')
            seen.add(x['evidence_id'])
        g.setdefault('checkpoints',{})[unit['key']]={'fingerprint':unit['fingerprint'],'checks':prior+new,'checked_at':now}
        return
    if status=='not_attempted':
        check(set(receipt)==common,'unused work cannot claim evidence')
        return
    check(sorted(receipt.get('reviewed_ids',[]))==unit['evidence_ids'],'must review exact planned inputs')
    if 'group' in unit:check(status=='published','joint group terminal outcome requires durable candidate or disposition artifact; use partial for checkpoint')
    if status=='published':
        check(set(receipt)==common|{'reviewed_ids','path','merge_commit'} and SHA.fullmatch(receipt['merge_commit']),'verified merge receipt required')
        prefix='proposals/structure-' if unit['role']=='structure' else ('trends/bindings/' if unit['subject'].startswith('bind|') else 'nodes/' if unit['subject'].startswith('adopt|') else 'trends/reviews/' if unit['subject'].startswith('trends/candidates/') else 'trends/candidates/')
        check((receipt['path'].startswith(prefix) or ('group' in unit and receipt['path'].startswith('trends/dispositions/'))) and receipt['path'].endswith('.md' if prefix=='nodes/' else '.json'),'wrong protected publication artifact')
    elif status=='gap':
        check(set(receipt)==common|{'reviewed_ids','unblock_condition'} and isinstance(receipt['unblock_condition'],str) and receipt['unblock_condition'].strip(),'actionable missing prerequisite required')
    elif status=='covered':
        check(set(receipt)==common|{'reviewed_ids','existing_ids'} and isinstance(receipt['existing_ids'],list) and receipt['existing_ids'],'existing coverage references required')
    else:raise ValueError('invalid layer disposition')
    g.get('checkpoints',{}).pop(unit['key'],None)
    g['reviews'][unit['key']]={'fingerprint':unit['fingerprint'],'theme':unit['theme'],'checked_at':now,**receipt}
