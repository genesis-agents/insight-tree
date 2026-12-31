#!/usr/bin/env python3
"""Trusted, deterministic Agent intake. Only evidence leaves may be generated."""
import sys as _sys, pathlib as _pl  # scripts/ is grouped into subfolders; make sibling groups importable
_sys.path[:0] = [str(_pl.Path(__file__).resolve().parents[1] / _d) for _d in ('core', 'guards', 'pipeline', 'tests')]
import argparse, hashlib, json, re, sys
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit
from dedup import audit, canonical_source, compare, normalize, normurl, resolve, sources

ROOT = Path(__file__).resolve().parents[2]
REQUIRED = {'title','parent','event_key','source_url','source_type','event_date','checked_date','summary','facts','boundaries','verification'}
OPTIONAL = {'source_key','tags','related','entities','visual','metrics','semantic_review','insight','research','ontology_review','proposition_review'}
ID = re.compile(r'[a-z0-9][a-z0-9_-]{0,127}\Z')

def string(value, name, maxlen=4000, allow_empty=False):
    if not isinstance(value,str) or len(value)>maxlen or (not allow_empty and not value.strip()) or any(ord(c)<32 and c not in '\n\t\r' for c in value):
        raise ValueError(f'invalid {name}')
    return value.strip()

def array(value, name, maxlen=30):
    if not isinstance(value,list) or len(value)>maxlen: raise ValueError(f'invalid {name}')
    return value

def ids(value,name):
    items=array(value,name)
    if any(not isinstance(x,str) or not ID.fullmatch(x) for x in items):raise ValueError(f'invalid {name}')
    return sorted(set(items))

def iso(value,name):
    value=string(value,name,10)
    try:date.fromisoformat(value)
    except ValueError:raise ValueError(f'{name} must be YYYY-MM-DD')
    return value

def plain_json(body):
    if len(body.encode())>60000: raise ValueError('submission exceeds 60 KB')
    body=body.strip()
    if body.startswith('```json\n') and body.endswith('\n```'):body=body[8:-4]
    return json.loads(body)

def candidate(record, nodes):
    if not isinstance(record,dict) or not REQUIRED<=record.keys() or record.keys()-(REQUIRED|OPTIONAL):
        raise ValueError('unknown or missing record fields')
    n={k:string(record[k],k,4000) for k in REQUIRED}
    for field in ('insight','research'):n[field]=string(record.get(field,''),field,4000,True)
    n['event_key']=normalize(string(n['event_key'],'event_key',180))
    if not re.fullmatch(r'[a-z0-9][a-z0-9._:/-]{5,179}',n['event_key']):raise ValueError('event_key must be stable ASCII slug, length 6-180')
    u=urlsplit(string(n['source_url'],'source_url',2000))
    if u.scheme!='https' or not u.hostname or u.username or u.password:raise ValueError('HTTPS public primary URL required')
    n['source_url']=record['source_url'].strip()
    key=record.get('source_key','')
    if key:
        key=string(key,'source_key',2000)
        if not (key.startswith('doi:') or key.startswith('patent:') or key.startswith('url:')):raise ValueError('source_key must use doi:, patent: or url:')
        if key.startswith('url:') and normurl(key[4:])!=normurl(n['source_url']): raise ValueError('source_key URL mismatch')
    n['source_key']=canonical_source(key,n['source_url'])
    for field in ('event_date','checked_date'):n[field]=iso(n[field],field)
    if n['checked_date']<n['event_date']:raise ValueError('checked_date precedes event')
    if n['parent'] not in nodes or nodes[n['parent']]['kind'] not in {'domain','branch','trend','question'}:raise ValueError('parent must be existing domain, branch, trend or question')
    n['id']='e-'+hashlib.sha256(n['event_key'].encode()).hexdigest()[:24]
    n['kind']='evidence'
    n['status']='已核实'
    n['tags']=list(dict.fromkeys(string(x,'tag',100) for x in array(record.get('tags',[]),'tags')))
    n['related']=ids(record.get('related',[]),'related')
    if any(x not in nodes or x==n['id'] for x in n['related']):raise ValueError('unknown/self related ID')
    n['entities']=ids(record.get('entities',[]),'entities')
    n['updated_at']=n['checked_date']
    n['additional_sources']=[]
    if record.get('visual') is not None:
        v=record['visual']
        if not isinstance(v,dict) or set(v)!={'layout','title','caption','items'} or v['layout'] not in {'flow','grid','layers'}:raise ValueError('invalid visual')
        n['visual']={'layout':v['layout'],'title':string(v['title'],'visual.title',160),'caption':string(v['caption'],'visual.caption',800),'items':[]}
        for item in array(v['items'],'visual.items',12):
            if not isinstance(item,dict) or set(item)!={'title','description'}:raise ValueError('invalid visual item')
            n['visual']['items'].append({'title':string(item['title'],'visual item.title',180),'description':string(item['description'],'visual item.description',1000)})
        if not n['visual']['items']:raise ValueError('empty visual')
    n['metrics']=[]
    for m in array(record.get('metrics',[]),'metrics',12):
        if not isinstance(m,dict) or not {'label','value','context'}<=set(m):raise ValueError('invalid metric')
        out={k:string(m[k],k,1000) for k in ('label','value','context')}
        if set(m)-{'label','value','context'}:
            from trend_engine import metric_binding
            cat=json.loads((ROOT/'metrics/indicators.json').read_text(encoding='utf-8'))['indicators']
            b=metric_binding(m,{i['id'] for i in cat},'metric '+out['label'])
            out.update({k:b[k] for k in sorted(set(b)-{'label','value','context'})})
        n['metrics'].append(out)
    review=record.get('semantic_review',{})
    if not isinstance(review,dict) or set(review)-{'matched_ids','rationale'}:raise ValueError('invalid semantic_review')
    if 'ontology_review' in record:n['ontology_review']=record['ontology_review']
    if 'proposition_review' in record:n['proposition_review']=record['proposition_review']
    n['semantic_review']={'matched_ids':ids(review.get('matched_ids',[]),'semantic_review.matched_ids'),'rationale':string(review.get('rationale',''),'semantic_review.rationale',2000,True)}
    return n

def proposition_issue(n,by,scopes,entity_ids,relevant,check):
    """Every approved proposition this leaf bears on needs an explicit stance (支持/反证/无关)."""
    need=relevant(n,by,scopes,entity_ids)
    try:got=check(n.get('proposition_review',[]),set(scopes),'proposition_review')
    except ValueError as e:return str(e)
    missing=[p for p in need if p not in got]
    if missing:return 'compare with approved propositions (stance 支持/反证/无关 + rationale): '+','.join(missing)
    n['proposition_review']=sorted(got.values(),key=lambda x:x['id'])
    if not n['proposition_review']:n.pop('proposition_review',None)
    return None

def process(payload,rows,entities):
    if not isinstance(payload,dict) or set(payload)!={'version','agent','records'} or payload['version']!=1:raise ValueError('expected version=1, agent, records')
    agent=string(payload['agent'],'agent',80)
    records=array(payload['records'],'records',15)
    if not records:raise ValueError('empty records')
    if audit(rows,entities):raise ValueError('current registry has hard duplicates')
    by={n['id']:n for n in rows}
    seen=list(rows);accepted=[];results=[]
    from proposition_binding import scope as prop_scope, relevant as prop_relevant, check_review as prop_check
    scopes=prop_scope(rows,entities)
    for i,record in enumerate(records):
        try:n=candidate(record,by)
        except (ValueError,TypeError,KeyError) as e:
            results.append({'record':i,'decision':'rejected','reason':str(e)});continue
        hints=set(n['entities']);n['entities']=[]
        from enrichment import validate
        types=json.loads((ROOT/'ontology/relation-types.json').read_text())['types']
        manifest=n.pop('ontology_review',None)
        error=None; declared=set()
        if manifest is not None:
            n['ontology_review']=manifest
            try:declared=validate(n,entities,seen,types)
            except (ValueError,TypeError,KeyError) as e:
                error=str(e);n.pop('ontology_review',None)
        else:error='missing required ontology_review manifest'
        review=compare(n,seen,entities,limit=20)
        inferred={e['id'] for e in review['resolved_entities']}
        for hint in sorted(hints-inferred):
            review['unresolved_entities'].append({'id':hint,'reason':'submitted entity hint not independently resolved from context'})
        entry={'record':i,'candidate_id':n['id'],'event_key':n['event_key'],'identity_matches':review['identity_matches'],'semantic_candidates':review['semantic_candidates'],'resolved_entities':[e['id'] for e in review['resolved_entities']],'unresolved_entities':review['unresolved_entities']}
        actions={h['action'] for h in review['identity_matches']}
        if 'skip_duplicate_source' in actions or any(n['id']==prior['id'] and sources(n)&sources(prior) for prior in seen):
            entry.update(decision='skipped_duplicate',reason='same canonical source/URL')
        elif actions:
            entry.update(decision='held_same_event',reason='same event; assess independent non-redundant support in existing evidence, no second leaf')
        elif review['unresolved_entities']:
            entry.update(decision='held_entity',reason='unresolved entity alias or unknown canonical ID')
        else:
            matched={c['id'] for c in review['semantic_candidates']}
            recorded=set(n['semantic_review']['matched_ids'])
            rationale=n['semantic_review']['rationale']
            # Reviewed near-neighbors must match the latest registry; require an explicit independent-event explanation.
            if matched and (not matched<=recorded or len(rationale)<35):
                entry.update(decision='held_semantic',reason='semantic neighbors need Agent review, matched IDs and distinct-event rationale')
            elif error or inferred-declared or not n['insight'] or not n['research']:
                entry.update(decision='held_ontology',reason=error or ('declare all resolved canonical IDs: '+','.join(sorted(inferred-declared)) if inferred-declared else 'insight and research are required'))
            elif (prop_issue:=proposition_issue(n,by,scopes,inferred,prop_relevant,prop_check)):
                entry.update(decision='held_proposition',reason=prop_issue,propositions=prop_relevant(n,by,scopes,inferred))
            else:
                entry['ontology_review']={'entities':len(manifest['entities']),'new_entity_candidates':sum('candidate' in e for e in manifest['entities']),'relations':len(manifest['relations']),'trend_candidates':len(manifest['trend_candidates'])}
                n['entities']=sorted(set(entry['resolved_entities']))
                n['dedup_review']={'decision':'new_event','matched_ids':sorted(matched),'rationale':rationale or 'Canonical source/event unique; no semantic candidates or unresolved aliases in current registry.'}
                n.pop('semantic_review')
                accepted.append(n);seen.append(n)
                entry.update(decision='accepted_candidate',reason='quality intake passed; subject to protected PR and latest-main check')
        results.append(entry)
    return {'agent':agent,'results':results,'accepted':accepted}

def write_candidate(root,n,agent,issue,base):
    facts=n.pop('facts');boundaries=n.pop('boundaries');verification=n.pop('verification');insight=n.pop('insight','');research=n.pop('research','')
    n['ingestion']={'agent':agent,'issue':issue,'base_sha':base}
    path=root/'nodes'/f"{n['id']}.md"
    if path.exists():raise ValueError(f'node already exists: {path.name}')
    front='---\n'+''.join(f'{k}: {json.dumps(v,ensure_ascii=False)}\n' for k,v in n.items())+'---\n'
    text=front+('\n## 核心洞察（研究判断）\n'+insight+'\n' if insight else '')+'\n## 核实事实\n'+facts+'\n\n## 验证判据与边界\n'+boundaries+('\n\n## 研究机会与验证问题\n'+research if research else '')+'\n\n## 核实记录\n'+verification+'\n\n## 原始来源\n'+n['source_url']+'\n'
    path.write_text(text,encoding='utf-8')

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--input',required=True);ap.add_argument('--root',default=str(ROOT))
    ap.add_argument('--issue',type=int,required=True);ap.add_argument('--base-sha',required=True)
    ap.add_argument('--receipt',required=True);ap.add_argument('--apply',action='store_true')
    args=ap.parse_args()
    if args.issue<=0 or not re.fullmatch(r'[0-9a-f]{40}',args.base_sha):raise ValueError('invalid issue or base SHA')
    root=Path(args.root)
    rows=json.loads((root/'registry.json').read_text(encoding='utf-8'))['nodes']
    ents=json.loads((root/'entities.json').read_text(encoding='utf-8'))['entities']
    payload=plain_json(Path(args.input).read_text(encoding='utf-8'))
    batch=process(payload,rows,ents)
    accepted=batch.pop('accepted')
    report={'version':1,'issue':args.issue,'base_sha':args.base_sha,'agent':batch['agent'],'accepted_count':len(accepted),'results':batch['results']}
    if args.apply and accepted:
        for n in accepted:write_candidate(root,n,batch['agent'],args.issue,args.base_sha)
        folder=root/'intake';folder.mkdir(exist_ok=True)
        (folder/f'issue-{args.issue}.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    Path(args.receipt).write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'accepted_count':len(accepted),'decisions':[r['decision'] for r in report['results']]}))
if __name__=='__main__':
    try:main()
    except (ValueError,TypeError,KeyError,OSError,json.JSONDecodeError) as error:
        print('intake rejected: '+str(error),file=sys.stderr);sys.exit(1)
