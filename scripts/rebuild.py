#!/usr/bin/env python3
"""Regenerate the index and navigable tree from node Markdown files.
No dependency required: frontmatter uses YAML with JSON-compatible scalar values."""
from pathlib import Path
import json, re
ROOT=Path(__file__).resolve().parents[1]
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
    return d
def rebuild():
    rows=[read_node(p) for p in sorted(NODES.glob('*.md'))]
    by={n['id']:n for n in rows}
    if len(by)!=len(rows):raise ValueError('Duplicate IDs')
    if 'root' not in by or by['root']['parent'] is not None:raise ValueError('Root missing or malformed')
    sourcekeys={}
    for n in rows:
        if not re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,127}',n['id']):raise ValueError(f'Invalid ID: {n["id"]}')
        if n['id']!='root' and n['parent'] not in by:raise ValueError(f'Orphan: {n["id"]}')
        p=n['parent'];seen={n['id']}
        while p:
            if p in seen:raise ValueError(f'Cycle: {n["id"]}')
            seen.add(p);p=by[p]['parent']
        if any(x not in by or x==n['id'] for x in n['related']):raise ValueError(f'Broken related link: {n["id"]}')
        for k in ('doi','patent','url','other'):
            val=n.get('source_key','')
            if val and val.startswith(k+':'):
                if val in sourcekeys:raise ValueError(f'Duplicate source key: {val}')
                sourcekeys[val]=n['id'];break
        if n['kind']=='evidence' and n['status']=='已核实' and not n['source_url'].startswith('https://'):
            raise ValueError(f'Verified leaf without HTTPS primary source: {n["id"]}')
    (ROOT/'registry.json').write_text(json.dumps({'schema_version':1,'root':'root','nodes':rows},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    children={}
    for n in rows:children.setdefault(n['parent'],[]).append(n)
    order={'theme':0,'domain':1,'branch':2,'trend':3,'question':4,'evidence':5}
    def walk(id,depth):
        for n in sorted(children.get(id,[]),key=lambda n:(order.get(n['kind'],9),n['title'],n['id'])):
            lines.append('  '*depth+'- ['+n['title'].replace('[','（').replace(']','）')+']('+n['path']+') · '+n['status'])
            walk(n['id'],depth+1)
    lines=['# 洞察树 Insight Tree','','> GitHub 上可直接展开浏览目录；本文件也可以用 Markmap 渲染为互动树。','> 此文件由节点生成，更新节点后重新构建；趋势节点是研究命题，并不等于已证实的结论。','','- [洞察树根节点](nodes/root.md)']
    walk('root',1)
    (ROOT/'TREE.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    # Encode JSON without a closing script tag or HTML entity expansion.
    template=(ROOT/'scripts'/'tree-template.html').read_text(encoding='utf-8')
    embedded=json.dumps({'schema_version':1,'root':'root','nodes':rows},ensure_ascii=False).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    (ROOT/'tree.html').write_text(template.replace('__DATA__',embedded),encoding='utf-8')
    print(f'{len(rows)} nodes; {len(sourcekeys)} source keys; all references valid.')
if __name__=='__main__':rebuild()
