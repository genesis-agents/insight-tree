"""Pure-additive trend review and separate Agent adoption. A reviewed hypothesis is not a verified fact.
Reviews add no nodes; adoption adds only an exact previously reviewed tracking node.
"""
import sys as _sys,pathlib as _pl
_sys.path[:0]=[str(_pl.Path(__file__).resolve().parents[1]/d) for d in ('core','guards','pipeline','tests')]
import json,re,subprocess
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit
from dedup import normalize,normurl
from derived import registry_at
from structure_guard import require
from signal_review import validate_analysis,exact_group
SHA=re.compile(r'[0-9a-f]{40}')
DISPOSITION=re.compile(r'trends/dispositions/\d{4}-\d{2}-\d{2}-[a-z0-9-]+\.json')
REVIEW=re.compile(r'trends/reviews/\d{4}-\d{2}-\d{2}-[a-z0-9-]+\.json')
FIELDS={'version','reviewer','review_date','base_sha','candidate','decision','evidence_checks','counter_evidence_ids','counter_search','alternative','boundary','confirm_check','refute_check','reason'}
def words(obj,key):
    require(isinstance(obj.get(key),str) and len(obj[key].strip())>=8,'review requires substantive '+key)
def verified(n):
    return n.get('kind')=='evidence' and n.get('status')=='已核实' and n.get('event_key') and n.get('source_url','').startswith('https://')
def validate_review(path,r,c,by):
    require(REVIEW.fullmatch(path) and set(r)==FIELDS and r['version']==1,'invalid autonomous trend review artifact')
    require(r['reviewer']=='trend-review-agent' and c['agent']!=r['reviewer'],'separate review role required')
    require(SHA.fullmatch(r['base_sha']) and date.fromisoformat(r['review_date'])>=date.fromisoformat(c['created']),'invalid review date/base')
    require(r['candidate']==c['path'],'review must reference exact candidate')
    require(r['decision'] in ('Agent研究追踪','继续补证','明确拒绝'),'unknown review decision')
    for k in ('alternative','boundary','confirm_check','refute_check','reason'):words(r,k)
    require(r['confirm_check']!=r['refute_check'],'confirm/refute must differ')
    checks=r['evidence_checks'];require(isinstance(checks,list),'evidence checks required')
    ids=[]
    for x in checks:
        require(set(x)=={'evidence_id','source_url','finding','boundary'},'review check fields')
        n=by.get(x['evidence_id'],{})
        require(verified(n) and x['source_url']==n['source_url'],'exact verified source required')
        words(x,'finding');words(x,'boundary');ids.append(x['evidence_id'])
    require(len(ids)==len(set(ids)) and set(c['evidence_ids'])<=set(ids),'all original candidate evidence must be independently reviewed')
    if c.get('group_review'):
        require(set(validate_analysis(c['group_review'],by))<=set(ids),'independent Agent must review the entire jointly reviewed group')
    counters=r['counter_evidence_ids']
    require(isinstance(counters,list) and len(counters)==len(set(counters)) and not set(counters)&set(ids) and all(verified(by.get(i,{})) for i in counters),'invalid counter anchors')
    q=r['counter_search'];require(isinstance(q,dict) and set(q)=={'query','opened_urls','result'},'counter search fields')
    words(q,'query');words(q,'result')
    require(isinstance(q['opened_urls'],list) and q['opened_urls'] and len(set(q['opened_urls']))==len(q['opened_urls']) and all(isinstance(u,str) and urlsplit(u).scheme=='https' and urlsplit(u).hostname for u in q['opened_urls']),'actual counter search URLs required')
    if r['decision']=='Agent研究追踪':
        require(len({normalize(by[i]['event_key']) for i in ids})>=3 and len({normurl(by[i]['source_url']) for i in ids})>=3 and len({urlsplit(by[i]['source_url']).hostname for i in ids})>=2,'reviewed hypothesis requires >=3 distinct events and URLs, >=2 hosts')
    return ids
def validate_disposition(path,d,by,props):
    fields={'version','agent','review_date','base_sha','decision','group_review','existing_ids','reopen_condition'}
    require(DISPOSITION.fullmatch(path) and set(d)==fields and d['version']==1,'invalid signal disposition artifact')
    require(d['agent']=='trend-proposal-agent' and SHA.fullmatch(d['base_sha']),'invalid disposition agent/base')
    date.fromisoformat(d['review_date'])
    ids=set(validate_analysis(d['group_review'],by))
    words(d,'reopen_condition')
    require(d['decision'] in ('已有命题覆盖','暂不命题'),'invalid disposition decision')
    existing=d['existing_ids'];require(isinstance(existing,list) and len(existing)==len(set(existing)),'invalid existing propositions')
    if d['decision']=='已有命题覆盖':
        ps={p['id']:p for p in props}
        require(existing and all(i in ps for i in existing) and ids<={e for i in existing for e in ps[i]['evidence_ids']},'coverage must reference formal propositions covering all signals')
    else:require(not existing,'deferred signal cannot claim formal coverage')
    return ids

def validate_adoption(n,c,r,by):
    require(n.get('kind')=='trend' and n.get('status') in ('待核实','已核实'),'formal tracking is not a verified fact')
    p=n['proposition'];a=p['approval']
    require(a.get('mode')=='agent' and a.get('review')==r['path'] and a['date']>=r['review_date'],'exact prior independent review required')
    require(r['decision']=='Agent研究追踪' and r['candidate']==c['path'],'only a passed independent review may be adopted')
    require(n['parent']==c['parent'] and {k:v for k,v in p.items() if k!='approval'}==c['proposition'],'adoption must preserve exact reviewed scope and claim')
    require(set(c['evidence_ids'])<=set(n.get('related',[])) and all(verified(by.get(i,{})) for i in n['related']),'explicit verified evidence links required; no reparenting')
    require(n.get('title')==c.get('headline',n.get('title')),'retain reviewed headline')
    return True

def main():
    root=Path(__file__).resolve().parents[2]
    g=lambda *a:subprocess.check_output(['git','-C',str(root),*a],text=True).strip()
    base=g('rev-parse','refs/remotes/origin/main')
    changes=[l.split('\t') for l in g('diff','--no-renames','--name-status',base+'...HEAD').splitlines()]
    added=[p for st,p in changes if p.startswith(('trends/candidates/','trends/reviews/','trends/dispositions/','trends/bindings/'))]
    from rebuild import read_node
    new_trends=[]
    for st,p in changes:
        if st=='A' and p.startswith('nodes/') and p.endswith('.md'):
            node,_=read_node(root/p)
            if node.get('kind')=='trend':new_trends.append((p,node))
    if added or new_trends:require(base==g('merge-base','HEAD',base),'stale trend work base')
    if new_trends:
        require(not added and len(new_trends)<=3,'adoption requires separate pure-additive PR')
        paths={p for p,n in new_trends}
        require(all((st=='A' and p in paths) or (st=='M' and p in ('registry.json','TREE.md','tree.html')) for st,p in changes),'adoption cannot move or overwrite existing nodes')
        reg=registry_at(base);by={n['id']:n for n in reg['nodes']}
        adopted=set()
        for path,node in new_trends:
            a=node.get('proposition',{}).get('approval',{})
            c=next((c for c in reg['trends']['candidates'] if c.get('latest_review') and c['latest_review']['path']==a.get('review')),None)
            require(c is not None and c['review_state']=='Agent研究追踪' and c['path'] not in adopted,'must adopt a previously merged independent review on latest main')
            require(node['status']=='待核实' and not node.get('verdict') and not node.get('trend_assessment'),'adoption cannot assert truth or close a proposition')
            validate_adoption(node,c,c['latest_review'],by);adopted.add(c['path'])
        print('Autonomous proposition adoption guard:',len(new_trends),'exact previously reviewed claims')
        return
    if not added:return
    require(len(added)<=3 and all(st=='A' and p in added or st=='M' and p in ('registry.json','TREE.md','tree.html') for st,p in changes),'trend work must be pure additive, at most three review/candidate files')
    require(len({p.split('/')[1] for p in added})==1,'separate candidate, review and disposition PR')
    # Snapshot rule (derived.snapshot_base): other lanes may merge while this is written.
    from derived import snapshot_base
    declared=json.loads((root/added[0]).read_text(encoding='utf-8')).get('base_sha')
    base=snapshot_base(declared,base,('trends',))
    reg=registry_at(base);by={n['id']:n for n in reg['nodes']}
    if added[0].startswith('trends/bindings/'):
        # Proposition bindings answer the exact pending queue of the latest main, nothing else.
        require(len(added)==1,'one binding file per PR')
        x=json.loads((root/added[0]).read_text(encoding='utf-8'))
        require(x.get('base_sha')==base,'binding must use latest main')
        pending={(q['evidence_id'],q['id']) for q in reg['trends'].get('binding_queue',[])}
        items=[(i.get('evidence_id'),i.get('id')) for i in x.get('items',[])]
        require(items and len(set(items))==len(items) and set(items)<=pending,'binding items must be pending (evidence, proposition) pairs of latest main')
        print('Proposition binding guard:',len(items),'pending pairs answered, exact base',base)
        return
    existing={c['path']:c for c in reg['trends']['candidates']}
    claims={normalize(c['proposition']['claim']) for c in existing.values()}|{normalize(p['claim']) for p in reg['trends']['propositions']}
    for path in added:
        x=json.loads((root/path).read_text())
        if path.startswith('trends/reviews/'):
            require(x['base_sha']==base and x['candidate'] in existing,'review requires existing candidate at latest main')
            c=existing[x['candidate']]
            require(c.get('review_state')!='已批准','approved candidate must not re-enter agent approval')
            validate_review(path,x,c,by)
        elif path.startswith('trends/dispositions/'):
            require(x['base_sha']==base,'disposition must use latest main')
            validate_disposition(path,x,by,reg['trends']['propositions'])
            require(exact_group(x['group_review'],reg['trends']['review_groups']) is not None,'exact pending joint group required')
        else:
            require(x['version']==2 and exact_group(x.get('group_review',{}),reg['trends']['review_groups']) is not None,'new candidate requires exact deep joint review')
            validate_analysis(x['group_review'],by)
            cl=next((c for c in reg['trends']['clusters'] if c['kind']==x['cluster']['kind'] and c['id']==x['cluster']['id'] and c['state']=='待命题化'),None)
            require(cl is not None and len(set(cl['evidence_ids'])&set(x['evidence_ids']))>=2,'new candidate must address real open cluster and anchored signals')
            claim=normalize(x['proposition']['claim']);require(claim not in claims,'duplicate candidate or existing proposition');claims.add(claim)
    print('Trend work guard:',len(added),'pure additions, exact base',base)
if __name__=='__main__':main()
