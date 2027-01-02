#!/usr/bin/env python3
"""Replay the research Agent's source-backed, additive canonical entity review."""
import sys as _sys, pathlib as _pl  # scripts/ is grouped into subfolders; make sibling groups importable
_sys.path[:0] = [str(_pl.Path(__file__).resolve().parents[1] / _d) for _d in ('core', 'guards', 'pipeline', 'tests')]
import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

from dedup import alias_match, compact, cosine, normalize, normurl, vec
from intake import array, iso, plain_json, string

ROOT = Path(__file__).resolve().parents[2]
TYPES = {'organization':'org','technology':'tech','concept':'concept','product':'product','project':'project','standard':'standard'}
FIELDS = {'name','type','aliases','supports','checked_date','verification','distinct_from'}
SUPPORT = {'node_id','mention','source_url'}
ID = re.compile(r'[a-z0-9][a-z0-9_-]{0,127}\Z')

def require(ok, message):
    if not ok:
        raise ValueError(message)

def canonical_key(name):
    return compact(name)

def name_keys(e):
    return {canonical_key(a) for a in [e['name'], *e['aliases']]}

def near_ids(name, aliases, entities):
    vals = [vec(normalize(a)) for a in [name, *aliases]]
    return sorted(e['id'] for e in entities if any(
        cosine(v, vec(normalize(a))) >= .68
        for v in vals for a in [e['name'], *e['aliases']]))

def review(payload, dictionary, rows, base_sha, issue):
    require(isinstance(payload,dict) and set(payload)=={'version','agent','kind','records'}
            and payload['version']==1 and payload['kind']=='entity_review', 'invalid entity review payload')
    agent = string(payload['agent'],'agent',80)
    records = array(payload['records'],'records',15)
    require(records,'empty records')
    by = {n['id']:n for n in rows}
    entities = list(dictionary['entities'])
    results = []
    for i,r in enumerate(records):
        require(isinstance(r,dict) and set(r)==FIELDS,'unknown or missing entity record fields')
        name = string(r['name'],'name',180)
        kind = r['type']
        require(kind in TYPES,'only public non-person entity types permitted')
        aliases = list(dict.fromkeys([name, *[string(a,'alias',180) for a in array(r['aliases'],'aliases',12)]]))
        keys = {canonical_key(a) for a in aliases}
        require(all(len(k)>=3 for k in keys),'entity names and aliases must contain at least three letters/digits')
        checked = iso(r['checked_date'],'checked_date')
        explanation = string(r['verification'],'verification',2000)
        require(len(explanation)>=35,'explain the original-source identity/type verification')
        distinct = r['distinct_from']
        require(isinstance(distinct,dict) and all(ID.fullmatch(k) and isinstance(v,str) and 25<=len(v.strip())<=1200 for k,v in distinct.items()),'invalid distinct_from review')
        supports = array(r['supports'],'supports',12)
        require(supports,'at least one verified evidence support required')
        anchors = []
        for s in supports:
            require(isinstance(s,dict) and set(s)==SUPPORT,'invalid support')
            node = by.get(s['node_id'],{})
            mention = string(s['mention'],'mention',180)
            source = string(s['source_url'],'source_url',2000)
            require(node.get('kind')=='evidence' and node.get('status')=='已核实', 'support must be a verified evidence node')
            require(source.startswith('https://') and normurl(source)==normurl(node.get('source_url')), 'support must use that evidence primary HTTPS URL')
            require(checked>=node.get('event_date',''),'checked_date precedes event')
            # Require actual name in the evidence, not merely a claimed association.
            text = normalize(' '.join([node.get('title',''),node.get('summary',''),*node.get('tags',[])]))
            require(canonical_key(mention) in keys and alias_match(mention,text),'support mention must be a submitted name/alias found in verified evidence title, summary or tags')
            anchors.append({'node_id':node['id'],'mention':mention,'source_url':node['source_url']})
        exact = [e for e in entities if keys & name_keys(e)]
        near = near_ids(name,aliases,entities)
        entry = {'record':i,'name':name,'matched_ids':sorted(e['id'] for e in exact),'near_ids':near}
        if exact:
            # A shared alias may represent a different entity; never merge/mutate.
            if len(exact)==1 and exact[0]['type']==kind and canonical_key(name)==canonical_key(exact[0]['name']) and keys<=name_keys(exact[0]):
                entry.update(decision='skipped_existing',reason='same canonical name/type; already registered')
            else:
                entry.update(decision='held_identity',reason='alias/name collision or proposed new alias; requires autonomous disambiguation, no existing dictionary mutation')
        elif not set(near)<=set(distinct):
            entry.update(decision='held_semantic',reason='review every similar canonical entity and explain the distinction')
        else:
            entity_id=TYPES[kind]+'-'+hashlib.sha256(canonical_key(name).encode()).hexdigest()[:16]
            require(entity_id not in {e['id'] for e in entities},'canonical ID collision')
            entity={'id':entity_id,'name':name,'type':kind,'aliases':aliases,'evidence':anchors}
            entities.append(entity)
            entry.update(decision='accepted_candidate',entity_id=entity_id,reason='source-anchored new canonical entity; requires independent Agent review and protected quality gate')
        results.append(entry)
    receipt={'version':1,'issue':issue,'base_sha':base_sha,'agent':agent,'accepted_count':sum(r['decision']=='accepted_candidate' for r in results),'results':results,'submission':payload}
    return {**dictionary,'entities':entities},receipt

def dump(path,value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT,text=True).strip()

def guard():
    base=git('rev-parse','refs/remotes/origin/main')
    changed=[line.split('\t',1) for line in git('diff','--name-status','--no-renames',base,'HEAD').splitlines()]
    receipts=[p for status,p in changed if status=='A' and re.fullmatch(r'proposals/entity-issue-[1-9][0-9]*\.json',p)]
    require(len(receipts)==1 and {('A',receipts[0]),('M','entities.json')}<=set(map(tuple,changed))<={('A',receipts[0]),('M','entities.json'),('M','registry.json'),('M','tree.html')},'entity PR must only add one receipt and change canonical dictionary plus generated registry/tree')
    require(git('merge-base',base,'HEAD')==base,'main is not the ancestor of entity proposal')
    receipt=json.loads((ROOT/receipts[0]).read_text(encoding='utf-8'))
    issue=int(re.search(r'(\d+)\.json$',receipts[0]).group(1))
    require(receipt['issue']==issue and receipt['base_sha']==base,'stale or mismatched entity receipt')
    dictionary=json.loads(git('show',f'{base}:entities.json'))
    from derived import registry_at
    rows=registry_at(base)['nodes']
    expected,replayed=review(receipt['submission'],dictionary,rows,base,issue)
    require(replayed==receipt and receipt['accepted_count']>0,'receipt does not replay')
    require(expected==json.loads((ROOT/'entities.json').read_text(encoding='utf-8')),'dictionary differs from pure-additive replay')
    print(f"Entity gate: {receipt['accepted_count']} new source-backed entities; latest main {base}; no evidence or existing entity edits.")

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--guard',action='store_true')
    p.add_argument('--input');p.add_argument('--issue',type=int);p.add_argument('--base-sha');p.add_argument('--receipt');p.add_argument('--apply',action='store_true')
    a=p.parse_args()
    if a.guard:return guard()
    require(a.issue and a.issue>0 and re.fullmatch(r'[0-9a-f]{40}',a.base_sha),'invalid issue or base SHA')
    require(git('rev-parse','HEAD')==a.base_sha,'review must start at specified main HEAD')
    dictionary=json.loads((ROOT/'entities.json').read_text(encoding='utf-8'))
    rows=json.loads((ROOT/'registry.json').read_text(encoding='utf-8'))['nodes']
    payload=plain_json(Path(a.input).read_text(encoding='utf-8'))
    expected,receipt=review(payload,dictionary,rows,a.base_sha,a.issue)
    if a.apply and receipt['accepted_count']:
        path=ROOT/'proposals'/f'entity-issue-{a.issue}.json'
        require(not path.exists(),'entity issue receipt already merged; use a new issue for remaining held records')
        dump(ROOT/'entities.json',expected)
        dump(path,receipt)
    dump(Path(a.receipt),receipt)
    print(json.dumps({'accepted_count':receipt['accepted_count'],'decisions':[r['decision'] for r in receipt['results']]}))

if __name__=='__main__':
    try:main()
    except (ValueError,KeyError,TypeError,OSError,subprocess.CalledProcessError) as e:
        sys.exit(f'Entity review rejected: {e}')
