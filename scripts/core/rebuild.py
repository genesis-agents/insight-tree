#!/usr/bin/env python3
"""Regenerate verified node indexes and interactive view.
Markdown frontmatter uses JSON-compatible YAML values."""
import sys as _sys, pathlib as _pl  # scripts/ is grouped into subfolders; make sibling groups importable
_sys.path[:0] = [str(_pl.Path(__file__).resolve().parents[1] / _d) for _d in ('core', 'guards', 'pipeline', 'tests')]
from pathlib import Path
import json, re
from dedup import audit, resolve
from research import build as build_research, guard_feedback
from trend_guard import validate_trend_claims
from trend_engine import build as build_trends
from enrichment import validate as validate_enrichment, queue as enrichment_queue, guard_intake, load_historical
from ontology import build as build_ontology, gaps as ontology_gaps, guard_ci as ontology_guard, health as ontology_health, review_queue as ontology_review_queue
ROOT=Path(__file__).resolve().parents[2]
NODES=ROOT/'nodes'
def read_node(p):
    t=p.read_text(encoding='utf-8')
    if not t.startswith('---\n'):raise ValueError(f'Missing frontmatter: {p}')
    a=t.split('---\n',2)
    if len(a)!=3:raise ValueError(f'Invalid frontmatter: {p}')
    d={}
    for l in a[1].splitlines():
        if not l.strip():continue
        key,value=l.split(':',1);d[key]=json.loads(value.strip())
    if d['id']!=p.stem:raise ValueError(f'ID mismatch: {p}')
    d['path']=str(p.relative_to(ROOT))
    return d,a[2]
def sections(body):
    current=None;out=[]
    for line in body.splitlines():
        if line.startswith('# '):continue
        if re.match(r'^#{2,4} ',line):
            title=line.lstrip('#').strip()
            current={'title':title,'text':''};out.append(current)
        elif current is not None:
            current['text']+=line+'\n'
    # Related nodes and source already use structured fields in the viewer.
    return [{'title':x['title'],'text':x['text'].strip()} for x in out if x['text'].strip() and x['title'] not in {'父节点','关联节点','下级节点','原始来源'} and not x['title'].startswith('下级节点')]
def render_workspace(legacy,embedded):
    workspace=(ROOT/'scripts'/'templates'/'workspace-template.html').read_text(encoding='utf-8')
    # One canonical snapshot and one generated artifact; legacy advanced tools use the exact same data.
    legacy_json=json.dumps(legacy,ensure_ascii=False).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    return workspace.replace('__DATA__',embedded,1).replace('__LEGACY__',legacy_json,1)

def rebuild():
    ontology_guard(ROOT)
    guard_feedback(ROOT)
    pairs=[read_node(p) for p in sorted(NODES.glob('*.md'))]
    rows=[n for n,_ in pairs]
    by={n['id']:n for n in rows}
    details={n['id']:sections(body) for n,body in pairs}
    if len(by)!=len(rows):raise ValueError('Duplicate IDs')
    if 'root' not in by or by['root']['parent'] is not None:raise ValueError('Root missing or malformed')
    ents=json.loads((ROOT/'entities.json').read_text(encoding='utf-8'))['entities']
    types=json.loads((ROOT/'ontology/relation-types.json').read_text())['types']
    load_historical(ROOT,rows,ents,types)
    for n in rows:
        if not re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,127}',n['id']):raise ValueError(f'Invalid ID: {n["id"]}')
        if n['id']!='root' and n['parent'] not in by:raise ValueError(f'Orphan: {n["id"]}')
        p=n['parent'];seen={n['id']}
        while p:
            if p in seen:raise ValueError(f'Cycle: {n["id"]}')
            seen.add(p);p=by[p]['parent']
        if any(x not in by or x==n['id'] for x in n['related']):raise ValueError(f'Broken related link: {n["id"]}')
        if n['kind']=='evidence' and n['status']=='已核实' and not n['source_url'].startswith('https://'):
            raise ValueError(f'Verified leaf without HTTPS primary source: {n["id"]}')
        if n['kind']=='evidence' and n['status']=='已核实':
            review=n.get('dedup_review',{})
            if not n.get('event_key') or review.get('decision') not in {'baseline_reviewed','new_event','update_existing'} or not review.get('rationale') or not isinstance(review.get('matched_ids'),list):
                raise ValueError(f'Verified leaf missing event identity or review record: {n["id"]}')
        if 'ontology_review' in n:validate_enrichment(n,ents,rows,types,fresh=False)
        n['resolved_entities'],n['entity_issues']=resolve(n,ents)
        if n.get('visual'):
            v=n['visual']
            if v.get('layout') not in {'flow','grid','layers'} or not v.get('title') or not v.get('caption') or not isinstance(v.get('items'),list) or not v['items'] or any(not x.get('title') or not x.get('description') for x in v['items']):raise ValueError(f'Invalid visual: {n["id"]}')
        for m in n.get('metrics',[]):
            if not all(m.get(k) for k in ('label','value','context')):raise ValueError(f'Invalid metric: {n["id"]}')
    guard_intake(ROOT,rows,ents,types)
    hard=audit(rows,ents)
    if hard:raise ValueError('Hard duplicate evidence or entity ID: '+json.dumps(hard,ensure_ascii=False))
    quality={'hard_duplicate_issues':len(hard),'canonical_entity_count':len(ents),'nodes_with_unresolved_entity_aliases':sum(bool(n['entity_issues']) for n in rows)}
    registry={'schema_version':3,'root':'root','quality':quality,'entities':ents,'nodes':rows,'ontology':build_ontology(ROOT,rows,ents)}
    validate_trend_claims(registry)
    registry['ontology']['enrichment']=enrichment_queue(rows,ents,registry['ontology'])
    registry['ontology']['gaps']=ontology_gaps(registry)
    registry['ontology']['health']=ontology_health(registry)
    registry['ontology']['review_queue']=ontology_review_queue(registry)
    registry['ontology']['research']=build_research(ROOT,registry)
    registry['trends']=build_trends(ROOT,rows)
    (ROOT/'registry.json').write_text(json.dumps(registry,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    children={}
    for n in rows:children.setdefault(n['parent'],[]).append(n)
    order={'theme':0,'domain':1,'branch':2,'trend':3,'question':4,'evidence':5}
    def walk(id,depth):
        for n in sorted(children.get(id,[]),key=lambda n:(order.get(n['kind'],9),n['title'],n['id'])):
            lines.append('  '*depth+'- ['+n['title'].replace('[','（').replace(']','）')+']('+n['path']+') · '+n['status'])
            walk(n['id'],depth+1)
    lines=['# 洞察树 Insight Tree','','> GitHub 上可直接浏览目录；本文件也可以用 Markmap 渲染为互动树。','> 此文件由节点生成。趋势节点是研究命题，并不等于已证实的结论。','','- [洞察树根节点](nodes/root.md)']
    walk('root',1)
    (ROOT/'TREE.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    template=(ROOT/'scripts'/'templates'/'tree-template.html').read_text(encoding='utf-8')
    # Publish only repository-owned public logs and intake receipts, never credentials
    # or unmerged upload payloads. Keep the generated view deterministic.
    logs=[{'date':p.stem,'path':str(p.relative_to(ROOT)),'text':p.read_text(encoding='utf-8')}
          for p in sorted((ROOT/'daily').glob('*.md'),reverse=True)
          if re.fullmatch(r'\d{4}-\d{2}-\d{2}',p.stem)]
    receipts=[json.loads(p.read_text(encoding='utf-8'))
              for p in sorted((ROOT/'intake').glob('issue-*.json'))]
    structures=[{'path':str(p.relative_to(ROOT)),**json.loads(p.read_text(encoding='utf-8'))}
                for p in sorted((ROOT/'proposals').glob('structure-*.json'),reverse=True)]
    entity_reviews=[{'path':str(p.relative_to(ROOT)),**json.loads(p.read_text(encoding='utf-8'))}
                    for p in sorted((ROOT/'proposals').glob('entity-issue-*.json'),reverse=True)]
    syntheses=[{'path':str(p.relative_to(ROOT)),**json.loads(p.read_text(encoding='utf-8'))}
               for p in sorted((ROOT/'synthesis').glob('*.json'))
               if re.fullmatch(r'(baseline|weekly|monthly|quarterly|yearly)-\d{4}-\d{2}-\d{2}',p.stem)]
    by_path={x['path'].replace(chr(92),'/'):x for x in syntheses}
    for p in sorted((ROOT/'synthesis'/'stages').glob('*.json')):
        if p.name.endswith('.hype.json'):continue
        add=json.loads(p.read_text(encoding='utf-8'));target=by_path.get(add.get('report'))
        if not target:continue
        for it in add.get('items',[]):
            items=target.get(it['section'],[])
            if 0<=it['index']<len(items) and items[it['index']]['title']==it['title']:
                items[it['index']].update(priority=it['priority'],stages=it['stages'],**({'short':it['short']} if it.get('short') else {}))
        target['stage_addendum']={'path':str(p.relative_to(ROOT)),'review_date':add['review_date'],'method':add['method'],'count':len(add.get('items',[]))}
    # Expectation-curve addenda (*.hype.json) append one 市场预期 placement per item after stage addenda.
    for p in sorted((ROOT/'synthesis'/'stages').glob('*.hype.json')):
        add=json.loads(p.read_text(encoding='utf-8'));target=by_path.get(add.get('report'))
        if not target:continue
        for it in add.get('items',[]):
            items=target.get(it['section'],[])
            if 0<=it['index']<len(items) and items[it['index']]['title']==it['title']:
                row=items[it['index']];row['stages']=[s for s in row.get('stages',[]) if s.get('curve')!='市场预期']+[it['stage']]
                if it.get('short'):row['short']=it['short']
        target['hype_addendum']={'path':str(p.relative_to(ROOT)),'review_date':add['review_date'],'method':add['method'],'count':len(add.get('items',[]))}
    pages={'publications':json.loads((ROOT/'scripts'/'templates'/'publication-history.json').read_text(encoding='utf-8')),'syntheses':sorted(syntheses,key=lambda r:(r['period_end'],r['cadence'],r.get('revision',{}).get('number',1)),reverse=True),'entity_reviews':sorted(entity_reviews,key=lambda r:r['issue'],reverse=True),'structures':structures,'logs':logs,'receipts':sorted(receipts,key=lambda r:r['issue'],reverse=True),
           'example':json.loads((ROOT/'api'/'example.json').read_text(encoding='utf-8')),
           'required_fields':json.loads((ROOT/'api'/'submission.schema.json').read_text(encoding='utf-8'))['properties']['records']['items']['required']}
    embedded=json.dumps({**registry,'details':details,'pages':pages},ensure_ascii=False).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    (ROOT/'tree.html').write_text(render_workspace(template,embedded),encoding='utf-8')
    print(f'{len(rows)} nodes; {quality["hard_duplicate_issues"]} hard duplicates; {len(ents)} canonical entities; all structural references valid.')
if __name__=='__main__':rebuild()
