"""Deterministic joint-review planning, never semantic equivalence or new facts."""
import hashlib,json
from collections import Counter

def fingerprint(value):
    return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def key(c):return c['kind']+'|'+c['id']

def groups(clusters, by):
    """Group closely overlapping open clusters of the SAME theme, complete-link.
    Keep every raw cluster and every exact evidence id. Overlap is a review hint,
    not permission to merge different mechanisms or suppress a claim.
    """
    def root(i):
        seen=set()
        while i in by and i not in seen:
            seen.add(i);n=by[i]
            if n['kind']=='theme':return i
            i=n.get('parent')
    def theme(c):
        if c['kind']=='node':return root(c['id'])
        counts=Counter(root(i) for i in c['evidence_ids'] if root(i))
        return min(counts,key=lambda x:(-counts[x],x)) if counts else None
    def close(a,b):
        A,B=set(a['evidence_ids']),set(b['evidence_ids'])
        n=len(A&B)
        return bool(A and B and n>=3 and n*3>=2*min(len(A),len(B)) and n*3>=len(A|B))
    result=[]
    pending=sorted((c for c in clusters if c['state']=='待命题化'),key=lambda c:(c['kind']!='node',-len(c['evidence_ids']),key(c)))
    for c in pending:
        t=theme(c)
        g=next((g for g in result if t and g['theme']==t and all(close(c,x) for x in g['clusters'])),None)
        if g:g['clusters'].append(c)
        else:result.append({'theme':t,'clusters':[c]})
    out=[]
    for g in result:
        cs=g['clusters'];members=sorted([{'key':key(c),'evidence_ids':sorted(set(c['evidence_ids']))} for c in cs],key=lambda x:x['key'])
        ids=sorted({i for m in members for i in m['evidence_ids']})
        out.append({'key':key(cs[0]),'title':cs[0].get('title',cs[0]['id']),'theme':g['theme'],'members':members,
                    'evidence_ids':ids,'fingerprint':fingerprint(members)})
    return out

def validate_analysis(a, by):
    """Exact source checks and substantive reasoning. Text contract is NOT a factual proof."""
    if not isinstance(a,dict) or set(a)!={'members','fingerprint','evidence_checks','member_reviews','contradiction','mechanism','strategic_judgment','research_layout','alternative','boundary','reason'}:raise ValueError('structured joint review required')
    ms=a['members']
    if not isinstance(ms,list) or not ms or ms!=sorted(ms,key=lambda x:x['key']) or len({m['key'] for m in ms})!=len(ms):raise ValueError('canonical distinct members required')
    for m in ms:
        if set(m)!={'key','evidence_ids'} or not m['key'].startswith(('node|','entity|')) or not m['evidence_ids'] or m['evidence_ids']!=sorted(set(m['evidence_ids'])):raise ValueError('exact member ids required')
    mr=a['member_reviews']
    if not isinstance(mr,list) or sorted(x['key'] for x in mr)!=sorted(m['key'] for m in ms):raise ValueError('every member needs an explicit independent scope decision')
    for x in mr:
        if set(x)!={'key','decision','reason'} or x['decision'] not in ('joint','separate') or not isinstance(x['reason'],str) or len(x['reason'].strip())<16:raise ValueError('member scope reason required')
    if not any(x['decision']=='joint' for x in mr):raise ValueError('at least one member must be disposed')
    if fingerprint(ms)!=a['fingerprint']:raise ValueError('member fingerprint mismatch')
    expected=sorted({i for m in ms for i in m['evidence_ids']})
    seen=[]
    for x in a['evidence_checks']:
        if set(x)!={'evidence_id','source_url','finding','boundary'}:raise ValueError('source check fields')
        n=by.get(x['evidence_id'],{})
        if n.get('kind')!='evidence' or n.get('status')!='已核实' or not n.get('source_url','').startswith('https://') or x['source_url']!=n['source_url']:raise ValueError('exact verified source required')
        if any(not isinstance(x[k],str) or len(x[k].strip())<8 for k in ('finding','boundary')):raise ValueError('source finding and boundary required')
        seen.append(x['evidence_id'])
    if sorted(seen)!=expected:raise ValueError('every unique original signal must be reviewed exactly once')
    fields=['contradiction','mechanism','strategic_judgment','research_layout','alternative','boundary','reason']
    if any(not isinstance(a[k],str) or len(a[k].strip())<16 for k in fields) or len({a[k].strip() for k in fields})!=len(fields):raise ValueError('distinct substantive analysis required')
    return expected

def exact_group(a,gs):
    return next((g for g in gs if g['members']==a.get('members') and g['fingerprint']==a.get('fingerprint')),None)

def member_current(a,c):
    return any(x['key']==key(c) and x['decision']=='joint' for x in a['member_reviews']) and any(m['key']==key(c) and m['evidence_ids']==sorted(set(c['evidence_ids'])) for m in a['members'])
