"""V4 structural evidence-to-strategy quality gate; not a semantic fact oracle."""
from datetime import date
from urllib.parse import urlsplit
from dedup import normalize,normurl
from structure_guard import require,text_field

def obj(x,fields,msg):
    require(isinstance(x,dict) and set(x)==set(fields.split()),msg)
def texts(x,fields):
    for key in fields.split():text_field(x,key)
def ids(x,allowed,msg,minimum=1):
    require(isinstance(x,list) and len(x)>=minimum and all(isinstance(i,str) for i in x) and len(x)==len(set(x)) and set(x)<=allowed,msg)
    return set(x)
def verified(n):
    return n.get('kind')=='evidence' and n.get('status')=='已核实' and n.get('event_key') and n.get('source_url','').startswith('https://')
def day(x):
    try:
        d=date.fromisoformat(x)
        return d if d.isoformat()==x else None
    except (ValueError,TypeError):return None
def bucket(n,by):
    p=n.get('parent');domain=None;seen=set()
    while p in by and p not in seen:
        seen.add(p);v=by[p]
        if v['kind']=='branch':return p
        if v['kind']=='domain':domain=p
        p=v.get('parent')
    return domain
def depth_refs(report):
    return {ref for x in report.get('deep_insights',[]) for ref in [*(s['evidence_id'] for s in x['signals']),*x['counter_evidence_ids']]}
def validate_depth(reg,report):
    rows=report.get('deep_insights');gap=report.get('depth_gap')
    require(isinstance(rows,list) and len(rows)<=3,'Depth gate: 0-3 independent deep insights')
    if not rows:
        obj(gap,'reason missing_evidence next_research','Depth gate: empty report requires explicit evidence gap')
        texts(gap,'reason missing_evidence next_research');return 0
    require(gap is None,'Depth gate: nonempty insights require null depth_gap')
    by={n['id']:n for n in reg['nodes']};allowed={i for i,n in by.items() if verified(n)}
    start,end=map(date.fromisoformat,(report['period_start'],report['period_end']))
    heads=set();claims=set();clusters=set()
    for x in rows:
        obj(x,'headline signals contradiction mechanism strategic_judgment research_layout counter_evidence_ids counter_case related_items','Depth gate: incomplete event-to-strategy chain')
        texts(x,'headline counter_case');k=normalize(x['headline'])
        require(k and k not in heads and len(x['headline'])<=48,'Depth gate: distinct concise headline');heads.add(k)
        ss=x['signals'];require(isinstance(ss,list) and 3<=len(ss)<=10,'Depth gate: 3-10 signals')
        for s in ss:obj(s,'evidence_id observation','Depth gate: signal anchor/observation');texts(s,'observation')
        support=ids([s['evidence_id'] for s in ss],allowed,'Depth gate: verified unique evidence',3)
        require(frozenset(support) not in clusters,'Depth gate: duplicate signal cluster');clusters.add(frozenset(support))
        evs=[by[i] for i in support]
        require(min(len({normalize(n['event_key']) for n in evs}),len({normurl(n['source_url']) for n in evs}))>=3,'Depth gate: distinct events and URLs')
        require(len({urlsplit(n['source_url']).hostname for n in evs})>=2 and len({bucket(n,by) for n in evs}-{None})>=2,'Depth gate: two source hosts and structural buckets')
        require(any((d:=day(n.get('event_date'))) is not None and start<=d<=end for n in evs),'Depth gate: in-period verified signal required')
        counter=ids(x['counter_evidence_ids'],allowed,'Depth gate: counter evidence',0)
        require(not support&counter,'Depth gate: support/counter overlap')
        c=x['contradiction'];obj(c,'driver constraint driver_evidence_ids constraint_evidence_ids','Depth gate: two-sided contradiction')
        texts(c,'driver constraint');require(normalize(c['driver'])!=normalize(c['constraint']),'Depth gate: contradiction repeats itself')
        a=ids(c['driver_evidence_ids'],support,'Depth gate: driver evidence');b=ids(c['constraint_evidence_ids'],support,'Depth gate: constraint evidence')
        require(not a&b,'Depth gate: distinct side anchors')
        m=x['mechanism'];obj(m,'steps alternative boundary','Depth gate: mechanism and alternative/boundary')
        texts(m,'alternative boundary');steps=m['steps']
        require(isinstance(steps,list) and 2<=len(steps)<=4,'Depth gate: 2-4 connected mechanism steps')
        vertices=[];used=set()
        for i,s in enumerate(steps):
            obj(s,'from to explanation claim_type evidence_ids','Depth gate: complete mechanism step');texts(s,'from to explanation')
            require(s['claim_type'] in ('直接证据','解释性假设'),'Depth gate: causal evidence/assumption label')
            if not i:vertices.append(s['from'])
            else:require(s['from']==vertices[-1],'Depth gate: disconnected mechanism')
            require(s['to'] not in vertices,'Depth gate: cyclic mechanism');vertices.append(s['to'])
            used|=ids(s['evidence_ids'],support,'Depth gate: mechanism anchor')
        require(any(s['claim_type']=='解释性假设' for s in steps) and used&a and used&b,'Depth gate: explicit inference and both sides anchored')
        j=x['strategic_judgment'];obj(j,'claim why_now decision decision_boundary falsifier status','Depth gate: strategy, decision, falsifier')
        texts(j,'claim why_now decision decision_boundary falsifier');require(j['status']=='研究假设','Depth gate: not an approved proposition')
        ck=normalize(j['claim']);require(ck and ck not in claims and ck not in {normalize(s['observation']) for s in ss},'Depth gate: strategic inference must add value');claims.add(ck)
        q=x['research_layout'];require(isinstance(q,list) and 1<=len(q)<=3,'Depth gate: 1-3 research tasks')
        points=set()
        for t in q:
            obj(t,'priority control_point question method baseline metrics success_criterion stop_criterion evidence_ids','Depth gate: experimental research layout')
            texts(t,'control_point question method baseline success_criterion stop_criterion')
            cp=normalize(t['control_point'])
            require(t['priority'] in ('P0','P1','P2') and cp not in points,'Depth gate: priority/distinct control point');points.add(cp)
            ids(t['evidence_ids'],support,'Depth gate: research anchor')
            mm=t['metrics'];require(isinstance(mm,list) and 2<=len(mm)<=6,'Depth gate: measurable tradeoffs')
            names=set()
            for met in mm:
                obj(met,'name unit direction','Depth gate: metric fields');texts(met,'name unit direction')
                name=normalize(met['name'])
                require(met['direction'] in ('降低','提高','不恶化','满足约束') and name not in names,'Depth gate: distinct metric/direction');names.add(name)
            require(t['success_criterion']!=t['stop_criterion'],'Depth gate: success and stop must differ')
        links=x['related_items'];require(isinstance(links,list) and 1<=len(links)<=5,'Depth gate: linked report items')
        anchored=False;seen=set()
        for l in links:
            obj(l,'section index','Depth gate: report item link')
            s,i=l['section'],l['index']
            require(s in ('key_trends','major_topics','clues') and type(i) is int and 0<=i<len(report[s]) and (s,i) not in seen,'Depth gate: invalid/duplicate link');seen.add((s,i))
            anchored|=bool(support&set(report[s][i]['evidence_ids']))
        require(anchored,'Depth gate: evidence overlap with linked report item required')
    return len(rows)

def validate_theme_coverage(reg,report):
    """Every live root theme gets an explicit evidence-aware strategic disposition.
    Cross-theme insights may be shared, but one theme cannot silently disappear.
    """
    by={n['id']:n for n in reg['nodes']}
    themes={i for i,n in by.items() if n['kind']=='theme'}
    def theme(i):
        seen=set()
        while i in by and i not in seen:
            seen.add(i);n=by[i]
            if n['kind']=='theme':return i
            i=n.get('parent')
    rows=report.get('theme_review')
    require(isinstance(rows,list) and len(rows)==len(themes),'Every active theme requires one strategic review')
    seen=set()
    for r in rows:
        obj(r,'theme status insights reason next_research','Theme review fields')
        t=r['theme'];require(t in themes and t not in seen,'Unknown or duplicate strategic theme');seen.add(t)
        texts(r,'reason next_research')
        indexes=r['insights']
        require(isinstance(indexes,list) and all(type(i) is int and 0<=i<len(report['deep_insights']) for i in indexes) and len(set(indexes))==len(indexes),'Exact deep insight indexes required')
        require(r['status'] in ('研究判断','证据缺口'),'Theme review disposition')
        if r['status']=='研究判断':
            require(indexes and all(any(theme(s['evidence_id'])==t for s in report['deep_insights'][i]['signals']) for i in indexes),'Each linked judgment must include evidence from this theme')
        else:require(not indexes,'A gap is not a deep judgment')
