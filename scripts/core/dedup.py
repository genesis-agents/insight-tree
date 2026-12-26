#!/usr/bin/env python3
"""Auditable hybrid evidence deduplication and canonical entity resolution.

Stage 1: deterministic identity/URL/event keys; Stage 2: concept-normalized
multilingual retrieval and entity/context matching. Scores propose review
candidates, not automatic identity decisions. Stage 3: agent or reviewer
classifies whether the actual mechanism/event is the same.
Pure standard library so the scheduled agent can run it without extra software.
"""
import sys as _sys, pathlib as _pl  # scripts/ is grouped into subfolders; make sibling groups importable
_sys.path[:0] = [str(_pl.Path(__file__).resolve().parents[1] / _d) for _d in ('core', 'guards', 'pipeline', 'tests')]
import argparse, json, math, re, unicodedata
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode
ROOT=Path(__file__).resolve().parents[2]
TRACKING={'fbclid','gclid','dclid','mc_cid','mc_eid','trk','igshid','yclid','msclkid'}
def normalize(s):
    return unicodedata.normalize('NFKC',str(s or '')).casefold().strip()
def normurl(s):
    s=unicodedata.normalize('NFKC',str(s or '')).strip()
    if not s:return ''
    try:
        p=urlsplit(s)
        if not p.netloc or p.scheme.casefold() not in {'http','https'}:return s
        host=p.netloc.casefold()
        if host.startswith('www.'):host=host[4:]
        q=sorted((k,v) for k,v in parse_qsl(p.query,keep_blank_values=True) if k.casefold() not in TRACKING and not k.casefold().startswith('utm_'))
        return urlunsplit(('https',host,p.path.rstrip('/') or '/',urlencode(q),''))
    except ValueError:return s
def canonical_source(k,url=''):
    original=unicodedata.normalize('NFKC',str(k or '')).strip()
    k=normalize(original)
    if k.startswith('doi:'):
        return 'doi:'+re.sub(r'^https?://(?:dx\.)?doi\.org/','',k[4:]).strip()
    if k.startswith('patent:'):
        return 'patent:'+re.sub(r'[^a-z0-9]','',k[7:])
    if k.startswith('url:'):return 'url:'+normurl(original[4:])
    if k:return k
    return 'url:'+normurl(url) if url else ''
def sources(n):
    items=[n]+n.get('additional_sources',[])
    keys=set()
    for x in items:
        key=canonical_source(x.get('source_key'),x.get('source_url'))
        if key:keys.add(key)
        u=normurl(x.get('source_url'))
        if u:keys.add('url:'+u)
    return keys
def compact(s):
    return re.sub(r'[^\w\u3400-\u9fff]+','',normalize(s),flags=re.UNICODE)
def alias_match(alias,text):
    a=normalize(alias)
    if not a:return False
    if re.fullmatch(r'[a-z0-9][a-z0-9 -]*',a):
        return bool(re.search(r'(?<![a-z0-9])'+re.escape(a)+r'(?![a-z0-9])',text))
    return a in text
def entity_text(n):
    return normalize(' '.join(str(x or '') for x in [n.get('title'),n.get('summary'),n.get('parent'),*n.get('tags',[])]))
def resolve(n,entities):
    text=entity_text(n);hits=[];amb=[]
    from enrichment import approved_ids
    reviewed=approved_ids(n,entities)
    explicit=set(n.get('entities',[]));ids={e['id'] for e in entities}
    unknown=explicit-ids
    aliases={}
    for e in entities:
        for a in e['aliases']:
            aliases.setdefault(normalize(a),set()).add(e['id'])
    for e in entities:
        matched=sorted({a for a in e['aliases'] if alias_match(a,text)},key=lambda x:(-len(x),x))
        if e['id'] in reviewed:
            hits.append({'id':e['id'],'name':e['name'],'type':e['type'],'matched_aliases':matched})
            continue
        if e.get('evidence'):
            # Discovered entities are linked to reviewed evidence and unambiguous
            # full-name matches. Short aliases alone never create global edges.
            anchored=any(a['node_id']==n.get('id') for a in e['evidence'])
            full=any(normalize(a)==normalize(e['name']) and len(normalize(a))>8 and len(aliases[normalize(a)])==1 for a in matched)
            if anchored or full:
                hits.append({'id':e['id'],'name':e['name'],'type':e['type'],'matched_aliases':matched})
            elif e['id'] in explicit:
                amb.append({'id':e['id'],'name':e['name'],'matched_aliases':matched,'reason':'new entity needs a reviewed anchor or unambiguous full name'})
            continue
        if not matched and e['id'] not in explicit:continue
        contexts=e.get('context',[])
        contextual=bool(not contexts or any(alias_match(c,text) for c in contexts))
        ambiguous=any(len(aliases[normalize(a)])>1 for a in matched)
        # A long unambiguous full name provides context itself.
        explicit_full=any(len(normalize(a))>8 and normalize(a)==normalize(e['name']) for a in matched)
        if (e['id'] in explicit and (contextual or explicit_full or matched)) or (matched and (contextual or explicit_full) and not ambiguous):
            hits.append({'id':e['id'],'name':e['name'],'type':e['type'],'matched_aliases':matched})
        elif matched:amb.append({'id':e['id'],'name':e['name'],'matched_aliases':matched,'reason':'context or alias collision requires adjudication'})
    for x in sorted(unknown):amb.append({'id':x,'name':x,'matched_aliases':[],'reason':'unknown canonical ID'})
    return sorted(hits,key=lambda e:e['id']),amb
def meaning_text(n,entities):
    text=entity_text(n)
    hits,_=resolve(n,entities)
    matches=[]
    for e in hits:
        for a in e['matched_aliases']:matches.append((a,e['id']))
    for a,id in sorted(matches,key=lambda x:-len(x[0])):
        aa=normalize(a)
        if re.fullmatch(r'[a-z0-9][a-z0-9 -]*',aa):
            text=re.sub(r'(?<![a-z0-9])'+re.escape(aa)+r'(?![a-z0-9])',' '+id+' ',text)
        else:text=text.replace(aa,' '+id+' ')
    # Normalize a small domain-aware paraphrase vocabulary.
    synonyms={
      '发布':'announce','公布':'announce','披露':'announce','推出':'announce','releases':'announce','released':'announce','announces':'announce',
      '迁移':'transfer','搬运':'transfer','传输':'transfer','传递':'transfer','transfer':'transfer','分离推理':'disaggregation','分离式推理':'disaggregation','disaggregated serving':'disaggregation',
      '共享':'share','复用':'reuse','再利用':'reuse','跨站点':'cross-site','跨数据中心':'cross-site',
      '量产':'manufacturing','生产流程':'manufacturing','检测':'inspection','测试':'test','测量':'measurement',
      '规范':'specification','标准':'specification','版本':'version','架构':'architecture','开通':'deployment','部署':'deployment'
    }
    for a,b in sorted(synonyms.items(),key=lambda p:-len(p[0])):text=text.replace(a,' '+b+' ')
    return text
def vec(text):
    # Word + multilingual 2/3-character shingle counts; entity aliases are canonicalized first.
    tokens=re.findall(r'[a-z0-9_-]+|[\u3400-\u9fff]+',text)
    x=Counter()
    for token in tokens:
        if len(token)==1:continue
        x['w:'+token]+=2
        for n in (2,3):
            for i in range(max(0,len(token)-n+1)):
                x['c'+str(n)+':'+token[i:i+n]]+=1
    return x
def cosine(x,y):
    if not x or not y:return 0.0
    dot=sum(v*y.get(k,0) for k,v in x.items())
    return dot/(math.sqrt(sum(v*v for v in x.values())*sum(v*v for v in y.values())) or 1)
def days_compatible(a,b):
    x=a.get('event_date','');y=b.get('event_date','')
    return bool(x and y and (x==y or (len(x)>6 and len(y)>6 and x[:7]==y[:7] and (len(x)==7 or len(y)==7))))
def eventkey(n):
    return normalize(n.get('event_key',''))
def evidence_status(n):
    return n.get('kind')=='evidence'
def valid_entity_registry(entities):
    ids={e['id'] for e in entities}
    if len(ids)!=len(entities):raise ValueError('Duplicate canonical entity ID')
    for e in entities:
        if not e.get('name') or not e.get('aliases'):raise ValueError('Entity name/aliases required')
def audit(rows,entities):
    valid_entity_registry(entities)
    hard=[];keymap={};events={};idset=set()
    for n in rows:
        id=n['id']
        if id in idset:hard.append({'type':'duplicate_id','id':id})
        idset.add(id)
        if not evidence_status(n):continue
        # A canonical event key represents one event node; independent corroboration belongs in additional_sources.
        ek=eventkey(n)
        if ek:
            if ek in events:hard.append({'type':'duplicate_event_key','ids':[events[ek],id],'key':ek})
            events[ek]=id
        for key in sources(n):
            if key in keymap and keymap[key]!=id:hard.append({'type':'duplicate_source','ids':[keymap[key],id],'key':key})
            keymap[key]=id
        raw=n.get('additional_sources',[])
        local=set(sources({**n,'additional_sources':[]}))
        for a in raw:
            keys=sources(a)
            if local & keys:hard.append({'type':'duplicate_source_within_node','id':id,'keys':sorted(local & keys)})
            local|=keys
    return hard
def compare(candidate,rows,entities,limit=5):
    hits,ambiguities=resolve(candidate,entities)
    ce={x['id'] for x in hits};cv=vec(meaning_text(candidate,entities));cs=sources(candidate)
    hard=[];rank=[]
    for n in rows:
        if candidate['id']==n['id']:
            hard.append({'id':n['id'],'action':'update_existing','reason':'same stable node ID'});continue
        if evidence_status(n) and evidence_status(candidate):
            same=cs & sources(n)
            if same:
                hard.append({'id':n['id'],'action':'skip_duplicate_source','reason':'canonical source/URL matches','keys':sorted(same)});continue
            if eventkey(candidate) and eventkey(candidate)==eventkey(n):
                hard.append({'id':n['id'],'action':'attach_or_skip_same_event','reason':'canonical event_key matches'});continue
        # Compare all evidence of same node kind; for non-evidence, compare same kind only.
        if candidate.get('kind')!=n.get('kind'):continue
        ne={x['id'] for x in resolve(n,entities)[0]}; overlap=ce&ne
        org_overlap=any(x.startswith(('org-','project-')) for x in overlap)
        v=cosine(cv,vec(meaning_text(n,entities))); parents=candidate.get('parent')==n.get('parent')
        date=days_compatible(candidate,n)
        title_similarity=cosine(vec(meaning_text({'title':candidate['title'],'tags':[],'parent':''},entities)),vec(meaning_text({'title':n['title'],'tags':[],'parent':''},entities)))
        score=min(1.0,.58*v+.24*title_similarity+.08*(len(overlap)/max(1,len(ce|ne)))+.04*parents+.04*date+.02*org_overlap)
        # Explicit entity/context/date match is a review trigger even when cross-language lexemes vary.
        trigger=(score>=.35 or (org_overlap and date and (parents or bool({x for x in overlap if x.startswith('tech-')}))) or (title_similarity>.72 and parents))
        if trigger:rank.append({'id':n['id'],'title':n['title'],'score':round(score,3),'title_similarity':round(title_similarity,3),'shared_entities':sorted(overlap),'same_parent':parents,'same_date':date,'event_key':n.get('event_key','')})
    rank.sort(key=lambda a:(-a['score'],a['id']))
    if hard:decision='identity_match'
    elif ambiguities or rank:decision='semantic_review_required'
    else:decision='no_candidate_found'
    return {'candidate_id':candidate['id'],'decision':decision,'identity_matches':hard,'semantic_candidates':rank[:limit],'resolved_entities':hits,'unresolved_entities':ambiguities,'guidance':'Similarity is a review signal, not proof. Agent/reviewer must compare actual facts, source, date, mechanism and decide: skip_duplicate, attach_distinct_support, new_event, or hold_uncertain. For high-risk/ambiguous candidates, never auto-create a duplicate node.'}
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--registry',default=str(ROOT/'registry.json'));ap.add_argument('--entities',default=str(ROOT/'entities.json'));ap.add_argument('--candidates');args=ap.parse_args()
    rows=json.loads(Path(args.registry).read_text(encoding='utf-8'))['nodes']
    ents=json.loads(Path(args.entities).read_text(encoding='utf-8'))['entities']
    hard=audit(rows,ents);out={'existing_node_count':len(rows),'hard_duplicate_issues':hard}
    if args.candidates:
        candidates=json.loads(Path(args.candidates).read_text(encoding='utf-8'))
        if not isinstance(candidates,list):raise ValueError('Candidates must be JSON array')
        # Compare with earlier candidates as well: a single daily batch cannot introduce duplicate events.
        seen=list(rows);out['results']=[]
        for c in candidates:
            out['results'].append(compare(c,seen,ents));seen.append(c)
    print(json.dumps(out,ensure_ascii=False,indent=2))
    return 1 if hard else 0
if __name__=='__main__':raise SystemExit(main())
