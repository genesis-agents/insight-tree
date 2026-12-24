"""Regression contract for bounded presentation in every growing collection."""
import re, shutil, subprocess, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
TEMPLATE=(ROOT/'scripts/tree-template.html').read_text()
class UIScalingTest(unittest.TestCase):
    def test_no_all_record_selectors(self):
        for forbidden in ('traceSelect','reports.map((r,i)=>','...dates.map(d=>','...globalDomains.map(n=>[n.id,n.title])'):
            self.assertNotIn(forbidden,TEMPLATE)
    def test_visual_bounds(self):
        for token in ('graphOverviewOnly=ns.length+entities.length>250','rendered>=250','children.slice(start,start+20)','neighbors.slice(0,10)','chosen.size>=40','semanticAdj.get(id)'):
            self.assertIn(token,TEMPLATE)
    def test_all_growing_views_use_pagination(self):
        for name in ('entityList','entityHistory','entityUpdates','entityDetail','renderTree','growthPage','structureHistory','reviewsPage','agentsPage','synthesisPage','ontologyPage','enrichmentPanel'):
            start=TEMPLATE.index('function '+name+'(')
            end=re.search(r'\nfunction [a-zA-Z]',TEMPLATE[start+1:])
            self.assertIn('pagedList(', TEMPLATE[start:start+1+end.start()] if end else TEMPLATE[start:], name)
    def test_graph_first_and_growth_audit_secondary(self):
        e=TEMPLATE[TEMPLATE.index('function entityDetail('):TEMPLATE.index('const treePages=')]
        self.assertLess(e.index('semanticDiagram(p,id)'),e.index('semanticDisclosure(p,id)'))
        g=TEMPLATE[TEMPLATE.index('function semanticDiagram('):TEMPLATE.index('function semanticDisclosure(')]
        for token in ('const size=6','marker-end','r.subject','r.object','r.predicate'):
            self.assertIn(token,g)
        d=TEMPLATE[TEMPLATE.index('function growthPage('):TEMPLATE.index('function trendEvidence(')]
        self.assertLess(d.index('本期证据 · 技术发生了什么'),d.index('入库审计与原始日志（溯源）'))
        self.assertIn("const audit=el('details'",d)
    @unittest.skipUnless(shutil.which('node'),'Node runtime not available')
    def test_million_records_only_render_current_page(self):
        start=TEMPLATE.index('function pagedList(')
        end=TEMPLATE.index('\nfunction opsCard(',start)
        paginator=TEMPLATE[start:end]
        js="""
function el(tag,text,cls){return {tag,text,cls,children:[],hidden:false,disabled:false,setAttribute(){},append(...xs){this.children.push(...xs)},replaceChildren(){this.children=[]}}}
""" + paginator + """
const data=Array.from({length:1000000},(_,i)=>i),root=el('div');
let rendered=0;
pagedList(root,data,x=>{rendered++;return x},{size:8});
const body=root.children[0],bar=root.children[1],prev=bar.children[0],next=bar.children[2];
if(body.children.length!==8||rendered!==8||!prev.disabled||next.disabled)throw Error('initial page is not bounded');
next.onclick();if(body.children.length!==8||body.children[0]!==8||rendered!==16)throw Error('next page wrong');
prev.onclick();if(body.children[0]!==0||rendered!==24)throw Error('previous page wrong');
"""
        subprocess.run(['node','-e',js],check=True,timeout=15)
