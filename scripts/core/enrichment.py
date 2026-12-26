"""Source-local semantic review contract and persistent follow-up queue.

Checks structure, identity and anchoring, not the truth or exhaustiveness of a
source. An independent Agent must read the primary source before approval.
"""
import sys as _sys, pathlib as _pl  # scripts/ is grouped into subfolders; make sibling groups importable
_sys.path[:0] = [str(_pl.Path(__file__).resolve().parents[1] / _d) for _d in ('core', 'guards', 'pipeline', 'tests')]
import hashlib, json, re
from pathlib import Path
from dedup import alias_match, normalize, compact
from ontology import relation_id, current_relation_id, validate_semantics

TYPES={'organization':'org','technology':'tech','concept':'concept','product':'product','project':'project','standard':'standard'}
KEY=re.compile(r'[a-z][a-z0-9_-]{0,79}\Z')
ROOT=Path(__file__).resolve().parents[2]

def require(ok, message):
    if not ok: raise ValueError(message)

def prose(s, name, minimum=8):
    require(isinstance(s,str) and minimum<=len(s.strip())<=2000, 'invalid ontology '+name)
    return s

def review_text(n):
    return normalize(' '.join([n.get('title',''),n.get('summary',''),*n.get('tags',[])]))

def alias_owners(mention, entities):
    return {e['id'] for e in entities if normalize(mention) in {normalize(a) for a in [e['name'],*e['aliases']]}}

def approved_ids(n, entities):
    """Only exact source-local, unique, reviewed aliases; no dictionary mutation."""
    m=n.get('ontology_review') or {}
    result=set()
    for item in m.get('entities',[]):
        if not isinstance(item,dict): continue
        mention=item.get('mention',''); i=item.get('canonical_id')
        if not i and isinstance(item.get('candidate'),dict):
            c=item['candidate']
            if c.get('type') in TYPES and isinstance(c.get('name'),str):
                tentative=candidate_id(c)
                if any(e['id']==tentative and e['type']==c['type'] and compact(e['name'])==compact(c['name']) for e in entities):
                    i=tentative
        if not isinstance(mention,str) or not isinstance(i,str):continue
        if len(str(item.get('verification','')).strip())>=25 and alias_match(mention,review_text(n)) and alias_owners(mention,entities)=={i}:
            result.add(i)
    return result

def validate(n, entities, rows, types, *, fresh=True):
    m=n.get('ontology_review')
    require(isinstance(m,dict) and set(m)=={'entities','relations','trend_candidates','no_relation_reason'},'required ontology_review manifest (entities, relations, trend_candidates, no_relation_reason)')
    es,rs,ts=(m[k] for k in ('entities','relations','trend_candidates'))
    require(isinstance(es,list) and 1<=len(es)<=30 and isinstance(rs,list) and len(rs)<=40 and isinstance(ts,list) and len(ts)<=15,'ontology requires 1–30 reviewed entities, at most 40 relations and 15 trend candidates')
    by={e['id']:e for e in entities}; nodes={r['id']:r for r in rows}
    kinds={}; keys=set(); declared=set(); candidate_names=set()
    for e in es:
        require(isinstance(e,dict) and set(e) in ({'key','mention','canonical_id','verification'},{'key','mention','candidate','verification'}),'invalid ontology entity fields')
        key=e['key']; mention=prose(e['mention'],'mention',2 if 'canonical_id' in e else 3)
        require(len(mention)<=180 and isinstance(key,str) and KEY.fullmatch(key) and key not in keys,'invalid/duplicate entity key')
        keys.add(key)
        require(alias_match(mention,review_text(n)),'entity mention must appear in evidence title, summary or tags')
        prose(e['verification'],'entity verification',25)
        if 'canonical_id' in e:
            i=e['canonical_id']
            require(isinstance(i,str) and i in by and i not in declared,'unknown/duplicate canonical ID')
            require(normalize(mention) in {normalize(a) for a in [by[i]['name'],*by[i]['aliases']]},'entity mention is not a registered name/alias')
            if fresh:require(alias_owners(mention,entities)=={i},'ambiguous exact alias; disambiguate before intake')
            declared.add(i);kinds[key]=by[i]['type']
        else:
            c=e['candidate']
            require(isinstance(c,dict) and set(c)=={'name','type','aliases','distinct_from'},'invalid new entity candidate')
            name=prose(c['name'],'candidate name',3);kind=c['type']
            require(len(name)<=180 and kind in TYPES and isinstance(c['aliases'],list) and len(c['aliases'])<=12,'invalid candidate entity name/type/aliases')
            names=[name,*c['aliases']]
            require(all(isinstance(a,str) and 3<=len(a.strip())<=180 and len(compact(a))>=3 for a in names),'invalid candidate aliases')
            normalized={compact(a) for a in names}
            require(compact(mention) in normalized and not normalized & candidate_names,'duplicate entity candidate or mention not a candidate alias')
            candidate_names.update(normalized);kinds[key]=kind
            distinct=c['distinct_from']
            require(isinstance(distinct,dict) and all(i in by and isinstance(v,str) and 25<=len(v.strip())<=1200 for i,v in distinct.items()),'invalid candidate disambiguation')
            if fresh:
                conflicts={x['id'] for x in entities if normalized & {compact(a) for a in [x['name'],*x['aliases']]}}
                require(not conflicts,'candidate collides with registered entity/alias; canonical ID or identity review required')
    seen=set()
    for r in rs:
        fields={'subject','predicate','object','statement','boundary','verification'}
        require(isinstance(r,dict) and set(r) in ((fields|{'semantics'},) if fresh else (fields,fields|{'semantics'})),'new relation candidate requires semantic contract')
        s,p,o=(r[k] for k in ('subject','predicate','object'))
        require(all(isinstance(x,str) for x in (s,p,o)) and s in keys and o in keys and s!=o and KEY.fullmatch(p) and (s,p,o) not in seen,'unknown/self/duplicate relation candidate')
        seen.add((s,p,o))
        if p in types:require(kinds[s] in types[p]['from'] and kinds[o] in types[p]['to'],'candidate relation domain/range mismatch')
        if 'semantics' in r:validate_semantics(r['semantics'],p,types,kinds[s],kinds[o])
        for k in ('statement','boundary','verification'):prose(r[k],k,8 if k!='verification' else 25)
    seen=set()
    for r in ts:
        require(isinstance(r,dict) and set(r)=={'trend_id','predicate','statement','boundary','verification'},'invalid trend candidate')
        i,p=r['trend_id'],r['predicate']
        require(isinstance(i,str) and nodes.get(i,{}).get('kind') in ('trend','question') and p in ('supports','contradicts','validates') and (i,p) not in seen,'unknown/duplicate trend candidate')
        seen.add((i,p))
        for k in ('statement','boundary','verification'):prose(r[k],k,8 if k!='verification' else 25)
    reason=m['no_relation_reason']
    require(isinstance(reason,str) and len(reason)<=2000 and (bool(rs) or len(reason.strip())>=25),'no relation requires explicit source-bound reason')
    return declared

def candidate_id(c):
    return TYPES[c['type']]+'-'+hashlib.sha256(compact(c['name']).encode()).hexdigest()[:16]

def queue(nodes, entities, ontology):
    """Recompute closure from published canonical entities and explicit relations.
    A co-occurrence, a declaration, or a different source's relation is not closure.
    """
    by={e['id']:e for e in entities}; types=ontology['relation_types']
    relations={r['id']:r for r in ontology['relations']}
    items=[]
    for n in nodes:
        if n.get('kind')!='evidence' or n.get('status')!='已核实':continue
        m=n.get('ontology_review')
        if not m:
            items.append({'id':n['id'],'state':'legacy_unreviewed','entities':[],'relations':[],'trend_candidates':[]})
            continue
        actual={e['id'] for e in n.get('resolved_entities',[])}
        mapped={}; pending=[]
        for e in m['entities']:
            i=e.get('canonical_id') or candidate_id(e['candidate'])
            if i in actual and i in by:
                mapped[e['key']]=i
            else:pending.append({**e,'state':'entity_review'})
        rels=[]
        for r in m['relations']:
            s,o=mapped.get(r['subject']),mapped.get(r['object']); p=r['predicate']
            i=current_relation_id(relation_id(s,p,o),ontology) if s and o else None
            if i in relations and n['id'] in relations[i]['evidence_ids']:continue
            state=('entity_pending' if not s or not o else 'type_review' if p not in types else 'existing_relation_review' if i in relations else 'manual_review' if types[p]['level']!='source_documented' else 'ready' if 'semantics' in r else 'precision_review')
            rels.append({**r,'state':state,'subject_id':s,'object_id':o})
        trends=[]
        for r in m['trend_candidates']:
            i=relation_id(n['id'],r['predicate'],r['trend_id'])
            if i not in relations or n['id'] not in relations[i]['evidence_ids']:
                trends.append({**r,'state':'manual_review'})
        items.append({'id':n['id'],'state':'pending' if pending or rels or trends else 'closed','entities':pending,'relations':rels,'trend_candidates':trends,'no_relation_reason':m['no_relation_reason']})
    counts={k:sum(x['state']==k for x in items) for k in ('legacy_unreviewed','pending','closed')}
    counts.update(entity_candidates=sum(len(x['entities']) for x in items),relation_candidates=sum(len(x['relations']) for x in items),trend_candidates=sum(len(x['trend_candidates']) for x in items))
    return {'counts':counts,'items':items}

def guard_intake(root, nodes, entities, types):
    """Push quality cannot accept an intake branch lacking the new contract."""
    import os, subprocess
    if os.environ.get('GITHUB_ACTIONS')!='true' or not os.environ.get('GITHUB_REF_NAME','').startswith('intake/issue-'):return
    def git(*args):return subprocess.check_output(['git','-C',str(root),*args],text=True).strip()
    subprocess.run(['git','-C',str(root),'fetch','--no-tags','origin','main:refs/remotes/origin/main'],check=True)
    base=git('rev-parse','origin/main')
    require(git('merge-base','HEAD','origin/main')==base,'stale intake baseline')
    changes=[tuple(line.split('\t')) for line in git('diff','--no-renames','--name-status',base,'HEAD').splitlines()]
    receipts=[p for st,p in changes if st=='A' and re.fullmatch(r'intake/issue-[1-9][0-9]*\.json',p)]
    added={Path(p).stem for st,p in changes if st=='A' and re.fullmatch(r'nodes/e-[a-f0-9]{24}\.md',p)}
    require(len(receipts)==1 and added,'intake must add receipt and evidence')
    require(all((st=='A' and (p==receipts[0] or Path(p).stem in added and p=='nodes/'+Path(p).stem+'.md')) or (st=='M' and p in ('TREE.md','registry.json','tree.html')) for st,p in changes),'intake PR is not pure additive evidence')
    receipt=json.loads((root/receipts[0]).read_text())
    accepted={r['candidate_id']:r for r in receipt['results'] if r['decision']=='accepted_candidate'}
    require(receipt['base_sha']==base and set(accepted)==added and receipt['accepted_count']==len(added),'intake receipt baseline/accepted IDs mismatch')
    for n in nodes:
        if n['id'] not in added:continue
        declared=validate(n,entities,nodes,types)
        actual={e['id'] for e in n['resolved_entities']}
        require(actual<=declared and not n['entity_issues'],'missing or unresolved canonical entities')
        m=n['ontology_review']
        require(accepted[n['id']].get('ontology_review')=={'entities':len(m['entities']),'new_entity_candidates':sum('candidate' in e for e in m['entities']),'relations':len(m['relations']),'trend_candidates':len(m['trend_candidates'])},'intake receipt semantic review does not match node')
        require(n.get('ingestion',{}).get('base_sha')==base,'leaf baseline mismatch')
        body=(root/n['path']).read_text()
        require('## 核心洞察（研究判断）' in body and '## 研究机会与验证问题' in body,'insight/research missing')
    print('Ontology intake gate: all new evidence has a source-local manifest and pending candidates.')

def load_historical(root,nodes,entities,types):
    """Immutable source-local reviews, separate from existing evidence content."""
    import os, subprocess
    from datetime import date
    by={n['id']:n for n in nodes}; seen=set()
    for f in sorted((root/'ontology/reviews').glob('*.json')):
        batch=json.loads(f.read_text())
        require(set(batch)=={'version','agent','base_sha','checked_date','records'} and batch['version']==1 and isinstance(batch['agent'],str) and batch['agent'] and re.fullmatch(r'[a-f0-9]{40}',batch['base_sha']) and date.fromisoformat(batch['checked_date']).isoformat()==batch['checked_date'] and isinstance(batch['records'],list) and 1<=len(batch['records'])<=15,'invalid historical review batch')
        fresh=False
        if os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('GITHUB_REF_NAME','').startswith('ontology/review-'):
            def git(*args):return subprocess.check_output(['git','-C',str(root),*args],text=True).strip()
            subprocess.run(['git','-C',str(root),'fetch','--no-tags','origin','main:refs/remotes/origin/main'],check=True)
            base=git('rev-parse','origin/main')
            changes=[tuple(l.split('\t')) for l in git('diff','--no-renames','--name-status',base,'HEAD').splitlines()]
            additions=[p for st,p in changes if st=='A' and re.fullmatch(r'ontology/reviews/[a-z0-9_-]+\.json',p)]
            require(len(additions)==1 and all((st=='A' and p==additions[0]) or (st=='M' and p in ('registry.json','tree.html')) for st,p in changes),'historical review must be pure additive')
            fresh=str(f.relative_to(root))==additions[0]
            if fresh:require(batch['base_sha']==base and git('merge-base','HEAD',base)==base,'stale review base')
        for r in batch['records']:
            require(set(r)=={'node_id','source_url','ontology_review'} and r['node_id'] not in seen,'invalid/duplicate historical review')
            n=by.get(r['node_id'],{})
            require(n.get('kind')=='evidence' and n.get('status')=='已核实' and n.get('source_url')==r['source_url'] and not n.get('ontology_review'),'historical review must anchor original unreviewed verified evidence')
            n['ontology_review']=r['ontology_review']
            declared=validate(n,entities,nodes,types,fresh=fresh)
            if fresh:
                from dedup import resolve
                hits,amb=resolve(n,entities)
                require(not amb and {e['id'] for e in hits}<=declared,'historical review missed resolved entities or ambiguity')
            n['ontology_review_origin']={'path':str(f.relative_to(root)),'agent':batch['agent'],'checked_date':batch['checked_date']}
            seen.add(r['node_id'])
