"""Regression contract for bounded presentation in every growing collection."""
import sys as _sys, pathlib as _pl  # scripts/ is grouped into subfolders; make sibling groups importable
_sys.path[:0] = [str(_pl.Path(__file__).resolve().parents[1] / _d) for _d in ('core', 'guards', 'pipeline', 'tests')]
import re, shutil, subprocess, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
TEMPLATE=(ROOT/'scripts/templates/tree-template.html').read_text()
class UIScalingTest(unittest.TestCase):
    @unittest.skipUnless(shutil.which('node'),'Node runtime not available')
    def test_signal_review_status_distinguishes_report_and_claim(self):
        w=(ROOT/'scripts/templates/workspace-template.html').read_text()
        js=w[w.index('function clusterReviewState('):w.index('function emergingItems(')]
        fixture="""const a={kind:'node',id:'pqc',title:'PQC',state:'待命题化',last:'2026-12-24',organizations:[],evidence_ids:['a','b','c']};
const b={...a,kind:'entity',id:'pq',title:'PQC entity'};
const TR={clusters:[a,b],review_groups:[{key:'node|pqc',title:'PQC',members:[{key:'node|pqc'},{key:'entity|pq'}],evidence_ids:['a','b','c']}]},E=new Map();
const r={review_date:'2026-12-27',cluster_review:[{cluster_id:'pqc',decision:'已有命题覆盖',reason:'Report-level reasoning'},{cluster_id:'pq',decision:'已有命题覆盖',reason:'Report-level reasoning'}],key_trends:[{evidence_ids:['a']}]};
"""
        probe="""if(clusterReviewState(a,r).label!=='已归纳 · 待命题化')throw Error('report coverage mistaken for formal proposition');
if(clusterReviewState({...a,last:'2026-12-29'},r).label!=='待增量研判')throw Error('new evidence hidden');
if(clusterReviewState({...a,state:'已有命题'},r).label!=='正式命题')throw Error('formal state');
if(clusterReviewState({...a,state:'暂不命题'},r).label!=='暂不立项')throw Error('disposition state');
const g=pendingGroupRows(r);if(g.length!==1||g[0].members.length!==2||g[0].n!==3||g[0].state!=='已归纳 · 待命题化')throw Error('joint group lost or duplicated');
"""
        subprocess.run(['node','-'],input=fixture+js+probe,text=True,check=True,timeout=15)

    @unittest.skipUnless(shutil.which('node'),'Node runtime not available')
    def test_page_workspace_sections_keyboard_and_memory(self):
        expected={
            'growth':['新增知识','增长分析','入库审计'],
            'synthesis':['关键趋势','研究机会与线索','证据与审核'],
            'sources':['正式信源','遍历与回溯','准入审核'],
            'reviews':['趋势研判','研究议题','审核队列'],
            'ontology':['关系与溯源','事件与断言','研究任务','质量与规范'],
            'agents':['接入与提交','入库历史','知识接口']}
        for page,labels in expected.items():
            m=re.search(r"opsWorkspace\([^,]+,'"+page+r"',\[(.*?)\]\](?:,|\))",TEMPLATE)
            self.assertIsNotNone(m,page)
            self.assertEqual(re.findall(r"\['[^']+','([^']+)'\]",m.group(1)+']'),labels,page)
        js=TEMPLATE[TEMPLATE.index('const opsPaneSelection='):TEMPLATE.index('function opsStats(')]
        self.assertNotIn('fetch(',js)
        fixture=r'''class Element{
  constructor(tag,text,cls){this.tag=tag;this.textContent=text;this.className=cls;this.children=[];this.attrs={};this.hidden=false;this.focused=false}
  append(...items){this.children.push(...items)} setAttribute(k,v){this.attrs[k]=v} focus(){this.focused=true}
}
const el=(...args)=>new Element(...args);
'''
        probe=r'''const root=el('div'),tabs=[['a','A'],['b','B'],['c','C']];
let work=opsWorkspace(root,'test',tabs);
let bar=root.children[0].children[0],buttons=bar.children;
function selected(id){
  if(Object.values(work.panels).filter(p=>!p.hidden).length!==1||work.panels[id].hidden)throw Error('unexpected panel');
  const b=buttons.find(b=>b.attrs['aria-selected']==='true');
  if(!b||b.attrs['aria-controls']!==work.panels[id].id||b.tabIndex!==0||buttons.filter(x=>x.tabIndex===0).length!==1)throw Error('ARIA mismatch');
}
selected('a');buttons[1].onclick();selected('b');
let prevented=false;buttons[1].onkeydown({key:'ArrowRight',preventDefault(){prevented=true}});selected('c');
if(!prevented||!buttons[2].focused)throw Error('keyboard navigation');
const next=el('div');work=opsWorkspace(next,'test',tabs);buttons=next.children[0].children[0].children;selected('c');
const forced=el('div');work=opsWorkspace(forced,'test',tabs,{force:'a'});buttons=forced.children[0].children[0].children;selected('a');
'''
        subprocess.run(['node','-'],input=fixture+js+probe,text=True,check=True,timeout=15)

    @unittest.skipUnless(shutil.which('node'),'Node runtime not available')
    def test_public_ui_reads_serial_and_shared_circuit(self):
        source=TEMPLATE[TEMPLATE.index('const sourceCatalog='):TEMPLATE.index('function renderOperations(')]
        review=TEMPLATE[TEMPLATE.index('async function publicQueue('):TEMPLATE.index('function structureHistory(')]
        fixture=r'''const repoApi='https://api.github.com/repos/genesis-agents/insight-tree',repoUrl='https://github.com/genesis-agents/insight-tree';
let calls=0,active=0,peak=0,limit=false;
async function fetch(url,options){
  calls++;active++;peak=Math.max(peak,active);
  if(options.credentials!=='omit')throw Error('authenticated UI request');
  await new Promise(r=>setTimeout(r,5));
  if(limit){active--;return {ok:false,status:429}}
  return {ok:true,headers:{get:()=>''},json:async()=>{await new Promise(r=>setTimeout(r,5));active--;return []}};
}
class Element{constructor(t,txt,c){this.children=[];this.textContent=txt;this.disabled=false;this.attrs={}}
append(...x){this.children.push(...x)} setAttribute(k,v){this.attrs[k]=v} replaceChildren(...x){this.children=x}}
const el=(...args)=>new Element(...args),opsLink=(...args)=>el('a',args[0]);
'''
        probe=r'''(async()=>{
  await Promise.all([sourceJson('a'),publicQueue('/pulls'),sourceJson('b')]);
  if(peak!==1||calls!==3)throw Error('parallel UI reads');
  limit=true;
  const results=await Promise.allSettled([sourceJson('limit'),publicQueue('/issues'),sourceJson('later')]);
  if(calls!==4||!sourceCatalog.rateLimited||results.some(x=>x.status!=='rejected'))throw Error('circuit did not stop queued requests');
  const card=el('div');renderReviewQueue(card);
  if(!card.children[0].children[0].disabled)throw Error('review refresh should remain disabled');
  await sourceLoad({reset:true});await sourceLoadScheduler();await sourceLoadDailyCollector();
  if(calls!==4)throw Error('request retried after limit');
})().catch(e=>{console.error(e);process.exit(1)});
'''
        subprocess.run(['node','-'],input=fixture+source+review+probe,text=True,check=True,timeout=15)

    @unittest.skipUnless(shutil.which('node'),'Node runtime not available')
    def test_workspace_navigation_hierarchy_and_route_memory(self):
        header=TEMPLATE[TEMPLATE.index('<header>'):TEMPLATE.index('</header>')]
        groups=re.findall(r'data-nav-group="([a-z]+)"',header)
        children=re.findall(r'data-nav-children="([a-z]+)"',header)
        pages=re.findall(r'data-nav-page="([^"]+)"',header)
        self.assertEqual(groups,['knowledge','insights','governance','system'])
        self.assertEqual(children,groups)
        self.assertEqual(pages,['tree','#ontology','#growth','#synthesis','#sources','#reviews','#agents'])
        self.assertEqual(len(re.findall(r'data-nav-page=',header)),7)
        self.assertIn('target="_blank" rel="noopener noreferrer" class="nav-external"',header)
        js=TEMPLATE[TEMPLATE.index('const workspaceDefaults='):TEMPLATE.index('function applyRoute()')]
        self.assertNotIn('fetch(',js)
        pre=r'''
class NavElement{
  constructor(field,value){this.dataset={[field]:value};this.attrs={};this.hidden=false;this.href=''}
  setAttribute(k,v){this.attrs[k]=v}
  removeAttribute(k){delete this.attrs[k]}
}
const primary=['knowledge','insights','governance','system'].map(v=>new NavElement('navGroup',v));
const submenu=primary.map(a=>new NavElement('navChildren',a.dataset.navGroup));
const pages=['tree','#ontology','#growth','#synthesis','#sources','#reviews','#agents'].map(v=>new NavElement('navPage',v));
const document={querySelectorAll(q){return ({'[data-nav-group]':primary,'[data-nav-children]':submenu,'[data-nav-page]':pages})[q]}};
'''
        probe=r'''
function assertRoute(hash,g,p){
  syncWorkspaceNavigation(hash);
  if(primary.filter(x=>x.attrs['aria-current']==='location').length!==1)throw Error('multiple current groups');
  if(submenu.filter(x=>!x.hidden).length!==1)throw Error('multiple visible submenu');
  if(pages.filter(x=>x.attrs['aria-current']==='page').length!==1)throw Error('multiple current pages');
  if(primary.find(x=>x.attrs['aria-current']==='location').dataset.navGroup!==g)throw Error('group '+hash);
  if(submenu.find(x=>!x.hidden).dataset.navChildren!==g)throw Error('wrong submenu '+hash);
  if(pages.find(x=>x.attrs['aria-current']==='page').dataset.navPage!==p)throw Error('wrong page '+hash);
}
for(const route of ['#node/root','#node/ai-compute-memory','#entity/tech-kvdn','#entity-history/tech-kvdn','#entity-updates/tech-kvdn','#graph/root','#global',''])assertRoute(route,'knowledge','tree');
assertRoute('#entity/tech-kvdn','knowledge','tree');
assertRoute('#growth','insights','#growth');
assertRoute('#synthesis','insights','#synthesis');
assertRoute('#sources','governance','#sources');
assertRoute('#reviews','governance','#reviews');
assertRoute('#agents','system','#agents');
if(primary.find(x=>x.dataset.navGroup==='knowledge').href!=='#entity/tech-kvdn')throw Error('knowledge deep link lost');
if(primary.find(x=>x.dataset.navGroup==='insights').href!=='#synthesis')throw Error('insights last route lost');
if(primary.find(x=>x.dataset.navGroup==='governance').href!=='#reviews')throw Error('governance last route lost');
assertRoute('#ontology','knowledge','#ontology');
assertRoute('#ontology/relations','knowledge','#ontology');
assertRoute('#global','knowledge','tree');
'''
        subprocess.run(['node','-'],input=pre+js+probe,text=True,check=True,timeout=15)
    @unittest.skipUnless(shutil.which('node'),'Node runtime not available')
    def test_source_management_projection_and_render(self):
        self.assertIn('data-ops="#sources">信源管理',TEMPLATE)
        self.assertIn("else if(hash==='#sources')sourcesPage(p)",TEMPLATE)
        prefix=TEMPLATE[TEMPLATE.index('function opsLink('):TEMPLATE.index('function domainName(')]
        source=TEMPLATE[TEMPLATE.index('const sourceCatalog='):TEMPLATE.index('function renderOperations(')]
        fixture=r'''
class Element{
  constructor(tag,text,cls){this.tag=tag;this.textContent=text??'';this.className=cls||'';this.children=[];this.attrs={};this.value='';this.style={};this.hidden=false;this.disabled=false}
  append(...xs){this.children.push(...xs)} replaceChildren(...xs){this.children=[...xs]}
  setAttribute(k,v){this.attrs[k]=v} scrollIntoView(){}
}
const el=(tag,t,c)=>new Element(tag,t,c),repoUrl='https://github.com/genesis-agents/insight-tree',repoApi='https://api.github.com/repos/genesis-agents/insight-tree',selected='root';
const torontoDay=()=> '2026-12-24';
const all=(e,cls)=>(e.className?.split(' ').includes(cls)?[e]:[]).concat((e.children||[]).flatMap(x=>all(x,cls)));
const strings=e=>[e.textContent,...(e.children||[]).map(strings)].join(' ');
'''
        js=fixture+prefix+source+r'''
const radar={version:1,groups:[{id:'network',title:'网络',seeds:['example.com','overdue.com']},{id:'research',title:'科研',seeds:['example.com','unseen.com']}]};
const audits=[{path:'discovery/sources/2026-12-22-sources.json',data:{date:'2026-12-22',candidates:[{domain:'example.com',group:'network',status:'admitted',role:'官方技术研究',checked_date:'2026-12-22',source_url:'https://example.com/tech'},{domain:'held.com',group:'research',status:'held',verification:'待确认',next_check:'读官网'}]}}];
const runs=[{path:'discovery/runs/2026-12-10-scan.json',data:{date:'2026-12-10',candidates:[],queries:[{lane:'historical',group:'network',window_days:90,status:'completed',opened_urls:['https://overdue.com/a']}]}},{path:'discovery/runs/2026-12-23-scan.json',data:{date:'2026-12-23',candidates:[],queries:[{lane:'historical',group:'network',window_days:30,status:'partial',opened_urls:['https://sub.example.com/a']},{lane:'historical',group:'research',window_days:365,status:'blocked',opened_urls:[]}]}}];
const v=sourceProjection(radar,audits,runs,'2026-12-24');
if(v.unique!==3||v.fresh!==1||v.ever!==2||v.reviewed!==1||v.candidates.length!==1)throw Error('wrong unique/visit/audit counts');
if(v.groups[0].history[0].completed||v.groups[0].history[1].completed!=='2026-12-10'||v.groups[1].history[2].completed)throw Error('partial or blocked history treated as complete');
if(sourceSafeUrl('javascript:alert(1)')||sourceSafeUrl('https://user:pw@example.com'))throw Error('unsafe source link');
if(sourcePathList([{type:'file',name:'2026-12-24-ok.json',path:'discovery/runs/2026-12-24-ok.json'},{type:'file',name:'2026-12-24-bad.json',path:'../2026-12-24-bad.json'}],'discovery/runs').length!==1)throw Error('unsafe manifest path');
Object.assign(sourceCatalog,{radar,audits,runs,loaded:true,loading:false,offset:{audits:1,runs:2},paths:{audits:audits.map(a=>a.path),runs:runs.map(r=>r.path)}});
const scheduler={version:1,as_of:'2026-12-24',days:{'2026-12-24':{reserved:20}},coverage:{'example.com|0':{status:'complete'},'example.com|30':{status:'partial'},'overdue.com|30':{status:'blocked'},'old.com|30':{status:'complete'}},rounds:[{slot:'2026-12-24T07:00',role:'discovery',outcome:'budget',requests:18,started_at:'2026-12-24T12:00:00Z',ended_at:'2026-12-24T12:10:00Z',cursor:'next-domain'}],lease:null,updated_at:'2026-12-24T12:10:00Z'};
const sp=schedulerProjection(scheduler,v.rows.map(r=>r.domain));
if(sp.windows[0].complete!==1||sp.windows[1].complete!==0||sp.windows[1].partial!==1||sp.windows[1].blocked!==1||sp.windows[1].unseen!==1)throw Error('incorrect scheduler coverage or missing-domain denominator');
sourceScheduler.data=scheduler;sourceScheduler.loaded=true;
dailyCollector.data={version:1,halted:false,lease:null,day:{date:'2026-12-24',targets:['example.com','overdue.com','unseen.com'],attempts:{'example.com':{status:'accessed'},'overdue.com':{status:'blocked'}}},rounds:[{date:'2026-12-24',slot:'07:00',outcome:'completed',attempted:2,target:3,requests:4,candidates:1,queue_path:'candidates/2026-12-24/0700-daily.json'}]};
dailyCollector.loaded=true;
const page=el('div');sourcesPage(page);const rows=all(page,'source-list-row');
if(!strings(page).includes('逐轮执行记录')||!strings(page).includes('18 / 20')||!strings(page).includes('next-domain')||!strings(page).includes('1 / 3 已完成'))throw Error('scheduler run record missing');
if(!strings(page).includes('2 / 3')||!strings(page).includes('访问成功或未变化')||!strings(page).includes('待核候选 1')||!strings(page).includes('查看候选与逐域记录'))throw Error('collector projection or queue missing');
const oldDaily=dailyCollector.data;dailyCollector.data={...oldDaily,day:{...oldDaily.day,date:'2026-12-23'}};
const oldPanel=el('div');collectorPanel(oldPanel,v);
if(!strings(oldPanel).includes('0 / 3')||!strings(oldPanel).includes('2026-12-23'))throw Error('stale day falsely counted as today');
dailyCollector.data=oldDaily;
sourceScheduler.data={...scheduler,halted:true,halt_reason:'trial_complete'};
const ended=el('div');schedulerPanel(ended,v);
if(!strings(ended).includes('验收完成 · 待审核')||strings(ended).includes('已熔断'))throw Error('normal completion mislabeled as circuit breaker');
sourceScheduler.data={...scheduler,halted:true,halt_reason:'trial_429'};
const limited=el('div');schedulerPanel(limited,v);
if(!strings(limited).includes('限流熔断 · 待审核')||strings(limited).includes('验收完成 · 待审核'))throw Error('rate limit mislabeled as normal completion');
sourceScheduler.data=scheduler;


if(rows.length!==3||!strings(page).includes('held.com')||!strings(page).includes('未见访问')||!strings(page).includes('部分'))throw Error('missing real catalog or audit display');
const inputs=all(page,'ops-filters')[0].children;
inputs[0].value='example.com';inputs[0].oninput();
if(all(page,'source-list-row').length!==1)throw Error('search does not filter');
'''
        subprocess.run(['node','-'],input=js,text=True,check=True,timeout=15)
    @unittest.skipUnless(shutil.which('node'),'Node runtime not available')
    def test_scheduler_status_rate_limit_stops_all_reads(self):
        source=TEMPLATE[TEMPLATE.index('const sourceCatalog='):TEMPLATE.index('function renderOperations(')]
        fixture=r'''
const repoApi='https://api.github.com/repos/genesis-agents/insight-tree';
let calls=0;
async function fetch(url,options){
  calls++;
  if(url!==repoApi+'/contents/scheduler-state.json?ref=control%2Finsight-scheduler'||options.credentials!=='omit')throw Error('unexpected endpoint or credentials');
  return {ok:false,status:429};
}
'''
        probe=r'''
(async()=>{
  await sourceLoadScheduler();
  if(!sourceCatalog.rateLimited||!sourceScheduler.error?.includes('429')||sourceScheduler.timer!==null)throw Error('rate limit did not open circuit');
  await sourceLoadScheduler();
  await sourceLoadDailyCollector();
  if(calls!==1)throw Error('retry after 429');
})().catch(e=>{console.error(e);process.exit(1)});
'''
        subprocess.run(['node','-'],input=fixture+source+probe,text=True,check=True,timeout=15)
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
    def test_relation_graph_type_and_inspection(self):
        g=TEMPLATE[TEMPLATE.index('function relationNodeText('):TEMPLATE.index('function semanticDisclosure(')]
        for token in ('graph-node-type','graph-inspection','label.onclick=inspect','r.statement','r.boundary','aria-label', 'relationNodeText(x)'):
            self.assertIn(token,g)
        self.assertNotIn("chars.slice(0,18)",g)
        self.assertIn("if(r&&!rel.has(id))rel.set(id,stamp({r,agent:b.agent},b.path))",TEMPLATE)
    @unittest.skipUnless(shutil.which('node'),'Node runtime not available')
    def test_relation_graph_renders_specific_types_and_click(self):
        start=TEMPLATE.index('function relationNodeText(')
        end=TEMPLATE.index('function semanticDisclosure(',start)
        graph=TEMPLATE[start:end]
        fixture="""
const registry={DATA};
const entityBy=new Map(registry.entities.map(e=>[e.id,e])),by=new Map(registry.nodes.map(n=>[n.id,n])),semanticTypes=registry.ontology.relation_types,kinds={};
function semanticName(id){return entityBy.get(id)?.name||by.get(id)?.title||id}
function semanticRows(id){return registry.ontology.relations.filter(r=>r.subject===id||r.object===id)}
function el(tag,text,cls){return {tag,textContent:text,className:cls,children:[],attrs:{},append(...xs){this.children.push(...xs)},replaceChildren(...xs){this.children=[...xs]},setAttribute(k,v){this.attrs[k]=v}}}
function svgEl(tag,attrs,parent){const x=el(tag,undefined,attrs.class);x.attrs=attrs;parent.append(x);return x}
function opsLink(label,url){return {tag:'a',textContent:label,url}}
function selectEntity(){} function route(){}
function all(el,cls){return (el.className===cls?[el]:[]).concat((el.children||[]).flatMap(x=>all(x,cls)))}
"""
        import json
        data=json.loads((ROOT/'registry.json').read_text())
        fixture=fixture.replace('{DATA}',json.dumps(data,ensure_ascii=False))
        js=fixture+graph+"""
const parent=el('div'),id='tech-fe0db7f674504b69';
if(!semanticDiagram(parent,id))throw Error('no graph');
const labels=all(parent,'graph-edge-label');
if(labels.length!==2||!labels.some(e=>e.textContent==='运行于')||!labels.some(e=>e.textContent==='参与研发'))throw Error('wrong labels');
if(!relationNodeText(id).lines.includes('TLX'))throw Error('registered acronym not shown');
labels.find(e=>e.textContent==='运行于').onclick();
const inspection=all(parent,'graph-inspection')[0];
if(!inspection.children.some(x=>x.textContent?.includes('CDNA4')))throw Error('no source scope');
if(!inspection.children.some(x=>x.children?.some(a=>a.url?.includes('amd.com'))))throw Error('source not available');
"""
        subprocess.run(['node','-'],input=js,text=True,check=True,timeout=15)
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
    @unittest.skipUnless(shutil.which('node'),'Node runtime not available')
    def test_research_first_synthesis_and_trend_review_runtime(self):
        # Exercise the actual UI renderers against a growing archive and explicit
        # research-judgment/legacy-topic distinction with a minimal DOM fixture.
        source=TEMPLATE
        def block(start,end):
            return source[source.index(start):source.index(end,source.index(start))]
        funcs=block('function pagedList(','function domainName(')+block('function reviewsPage(','function copyBlock(')+block('function evidenceEventRows(','function ontologyPage(')+block('function mechanism(','function metrics(')
        js=r"""
class Element{
  constructor(tag,text,cls){this.tag=tag;this.textContent=text??'';this.className=cls||'';this.children=[];this.attrs={};this.events={};this.value='';this.open=false;this.style={setProperty(k,v){this[k]=v}};this.classList={add:x=>this.className+=' '+x}}
  append(...xs){this.children.push(...xs)} replaceChildren(...xs){this.children=[...xs]}
  setAttribute(k,v){this.attrs[k]=v} addEventListener(k,f){this.events[k]=f} focus(){this.focused=true}
  get childElementCount(){return this.children.length}
}
const el=(tag,text,cls)=>new Element(tag,text,cls),all=(e,cls)=>(e.className?.split(' ').includes(cls)?[e]:[]).concat((e.children||[]).flatMap(x=>all(x,cls)));
const strings=e=>[e.textContent,...(e.children||[]).map(strings)].join(' ');
const item={title:'From isolated state to tiered state',change:'新兴',assessment:'Mechanism',boundary:'Limit',next_check:'Experiment',evidence_ids:['e1','e2'],counter_evidence_ids:[],related_ids:[]};
const base={cadence:'weekly',title:'Current report',period_start:'2026-12-21',period_end:'2026-12-27',review_date:'2026-12-28',base_sha:'abc',path:'synthesis/current.json',summary:'Main judgment',coverage:'Coverage',comparison:'Comparison',stats:{period_events:2,verified_evidence:4,entities:2,imprecise_event_dates:0},key_trends:[item],major_topics:[{...item,title:'Cross-domain opportunity'}],clues:[]};
const archive=Array.from({length:10000},(_,i)=>({...base,title:'Archive '+i,path:'old'+i,key_trends:[],major_topics:[],clues:[item],stats:{...base.stats,period_events:0}}));
const pages={syntheses:[base,...archive]},repoUrl='https://example.org',selected='root';
const ns=[{id:'a',kind:'trend',status:'待核实',title:'Technology label',summary:'Scope',tags:[]},{id:'b',kind:'trend',status:'待核实',title:'Other topic',summary:'Scope',tags:[]},{id:'c',kind:'trend',status:'待核实',title:'Unlinked topic',summary:'Scope',tags:[]}];
const by=new Map(ns.map(n=>[n.id,n]));by.set('e1',{id:'e1',title:'Source A',kind:'evidence',status:'已核实',event_key:'event-a',event_date:'2026-12-22',source_url:'https://example.org/a',visual:{title:'Verified source mechanism',layout:'flow',items:[{title:'Input',description:'Source-supported'},{title:'Output',description:'Source-supported'}],caption:'Bounded source mechanism'}});by.set('e2',{id:'e2',title:'Source B',kind:'evidence',status:'已核实',event_key:'event-b',event_date:'2026-10-01',source_url:'https://example.org/b'});
by.set('e3',{id:'e3',title:'Duplicate event',kind:'evidence',status:'已核实',event_key:'event-a',event_date:'2026-12-22',source_url:'https://example.org/duplicate'});by.set('e4',{id:'e4',title:'Unknown date',kind:'evidence',status:'已核实',event_key:'event-c',event_date:'2026-02-30',source_url:'https://example.org/c'});by.set('e5',{id:'e5',title:'Later event',kind:'evidence',status:'已核实',event_key:'event-d',event_date:'2026-12-29',source_url:'https://example.org/d'});
by.set('network',{id:'network',kind:'domain',title:'Network'});by.set('optical',{id:'optical',kind:'domain',title:'Optical'});const globalDomainOf=new Map([['a','network'],['b','network'],['c','optical'],['e1','network'],['e2','optical'],['e3','network'],['e4','optical'],['e5','network']]);
const semanticAdj=new Map(),data={ontology:{review_queue:[{id:'a',state:'review_existing',related_verified_events:2,candidate_evidence:[{id:'e1'}]},{id:'b',state:'review_existing',related_verified_events:7,candidate_evidence:[{id:'e2'}]},{id:'c',state:'research_gap',related_verified_events:0,candidate_evidence:[]}]}};
const domainName=()=> 'Network',nodeRef=n=>el('a',n.title),linkNode=id=>nodeRef(by.get(id)),opsLink=(t)=>el('a',t),semanticTraceLink=()=>el('a','trace');
let publicationRefresh=null;function publicationRows(){return {structures:[],evidence:[]}}function structureGrowthCard(){return el('section','Structure growth')}
let queueCalls=0;function renderReviewQueue(){queueCalls++}function structureHistory(){return el('section','Structure')}
""" + funcs + r"""
const s=el('div');synthesisPage(s);
if(all(s,'query-hit').length!==0||all(s,'insight-item').length!==2||!strings(all(s,'insight-hero')[0]).includes('Current report'))throw Error('default must show selected research, not archive');
const matrices=all(s,'evidence-chart');if(matrices.length!==2)throw Error('selected report must render both evidence matrices');
const cells=all(matrices[0],'matrix-cell');if(cells.map(x=>x.textContent).join(',')!=='1,1,0,0,0')throw Error('historical vs current period counts incorrect');
cells[1].onclick();const detail=all(matrices[0],'matrix-detail')[0];if(detail.hidden||!strings(detail).includes('Source A')||strings(detail).includes('Source B'))throw Error('matrix drilldown does not match selected event');
if(!all(s,'source-mechanism').length||!strings(all(s,'source-mechanism')[0]).includes('Verified source mechanism'))throw Error('source-backed visual not reused');
if(all(matrices[1],'matrix-cell').map(x=>x.textContent).join(',')!=='1,1')throw Error('cross-domain counts incorrect');
const special=periodEvidenceChart(base,[{...item,evidence_ids:['e1','e2','e3','e4','e5'],counter_evidence_ids:[]}],'Edge dates');
if(all(special,'matrix-cell').map(x=>x.textContent).join(',')!=='1,1,1,1,0')throw Error('duplicates or invalid/late dates counted incorrectly');
const arc=all(s,'insight-archive')[0];arc.open=true;arc.events.toggle();
if(all(s,'query-hit').length!==5)throw Error('archive is not bounded');
all(s,'query-hit')[1].onclick();
if(arc.open||!strings(all(s,'insight-hero')[0]).includes('Archive 0')||!all(s,'insight-notice').length)throw Error('archive selection failed');
const audit=all(s,'insight-audit')[0];if(audit.childElementCount!==1)throw Error('audit eagerly rendered');
audit.open=true;audit.events.toggle();if(!strings(audit).includes('原始报告'))throw Error('audit not available');
const r=el('div');reviewsPage(r);
if(queueCalls!==0||all(r,'insight-item').length!==1||!strings(all(r,'review-judgments')[0]).includes('0 项正式核实趋势'))throw Error('review confuses formal trends and research judgments');
const topics=all(r,'review-topic');if(topics.length!==2||!strings(topics[0]).includes('Other topic'))throw Error('evidence priority or filtering failed');
const domainBars=all(r,'review-domain-segment');if(domainBars.length!==2||!domainBars.some(x=>String(x.attrs['aria-label']).includes('Optical：缺直接证据 1')))throw Error('domain-stage chart has wrong distribution');
const ref=all(topics[0],'insight-ref')[0];if(ref.childElementCount!==1)throw Error('evidence eagerly rendered');
ref.open=true;ref.events.toggle();if(!strings(ref).includes('Source B'))throw Error('evidence links not available');
domainBars.find(x=>String(x.attrs['aria-label']).includes('Optical')).onclick();
if(all(r,'review-topic').length!==1||!strings(all(r,'review-topic')[0]).includes('Unlinked topic'))throw Error('clicking chart did not filter exact domain and stage');
"""
        subprocess.run(['node','-'],input=js,text=True,check=True,timeout=15)
    @unittest.skipUnless(shutil.which('node'),'Node runtime not available')
    def test_publication_growth_projection(self):
        import json
        embedded=(ROOT/'tree.html').read_text().split('<script id="data" type="application/json">',1)[1].split('</script>',1)[0]
        data=json.loads(embedded)
        source=TEMPLATE
        def block(a,b):return source[source.index(a):source.index(b,source.index(a))]
        helpers=block('const publicationIndex=','function growthPage(')
        paginator=block('function pagedList(','function opsCard(')
        intake=block('function intakePublished(','function decisionText(')
        env=r"""
const data=DATA,ns=data.nodes,by=new Map(ns.map(n=>[n.id,n])),entities=data.entities,entityBy=new Map(entities.map(e=>[e.id,e])),semanticRelations=data.ontology.relations,relationBatches=data.ontology.batches,pages=data.pages,receipts=pages.receipts,repoUrl='https://github.com/genesis-agents/insight-tree';
const kinds={theme:'主干',domain:'领域',branch:'分支'};
class E{constructor(tag,text,cls){this.tag=tag;this.textContent=text||'';this.className=cls||'';this.children=[];this.attrs={};this.style={};this.disabled=false}append(...xs){this.children.push(...xs)}replaceChildren(...xs){this.children=xs}setAttribute(k,v){this.attrs[k]=v}get childElementCount(){return this.children.length}}
const el=(tag,text,cls)=>new E(tag,text,cls),opsCard=t=>el('section',t),opsLink=(t,u)=>{const a=el('a',t);a.href=u;return a},linkNode=id=>opsLink(by.get(id)?.title||id,'#node/'+id);
const all=(e,cls)=>(e.className?.split(' ').includes(cls)?[e]:[]).concat((e.children||[]).flatMap(x=>all(x,cls)));
let mocked=[],mockResponses=[];async function publicQueue(path){mocked.push(path);return {rows:mockResponses.shift()||[]}}
""".replace('DATA,ns=',json.dumps(data,ensure_ascii=False)+',ns=',1)
        test=r"""
(async()=>{
if(torontoDay('2026-12-23T00:00:22Z')!=='2026-12-22'||torontoDay('2026-07-02T03:59:00Z')!=='2026-07-01')throw Error('Toronto day boundary or DST');
const projection=publicationRows(),first=projection.structures.find(x=>x.n.id==='ai-infrastructure'),later=projection.structures.find(x=>x.n.id==='ai-operator-compiler');
if(!first||first.date!=='2026-12-22'||first.publication.pr!==23)throw Error('main PR #23 provenance');
if(!later||later.date!=='2026-12-23'||later.publication.pr!==41)throw Error('main PR #41 provenance');
if(projection.structures.some(x=>x.n.id==='communication'))throw Error('initial structure falsely counted as new');
if(projection.structures.length<6||new Set(projection.structures.map(x=>x.n.id)).size!==projection.structures.length)throw Error('structure deduplication');
if(!projection.evidence.some(x=>x.publication?.pr===1))throw Error('historical direct evidence PR not counted');
if(new Set(projection.relations.map(x=>x.r.id)).size!==projection.relations.length)throw Error('revision duplicate');
const orig=projection.relations.find(x=>x.r.id==='r-6cbacf3a47745611282f984a');
if(!orig||orig.publication?.pr!==49)throw Error('revision must stay tied to original batch');
const recent=recentStructureTree('2026-12-24');
if(!recent.recent.has(later.n.id)||recent.counts.get('root')<6||!recent.counts.has('ai-infrastructure')||recentStructureTree('2027-01-10').recent.has(later.n.id))throw Error('NEW expiry or ancestor count');
const card=structureGrowthCard(projection.structures,projection.evidence);
if(!all(card,'structure-group').length||!all(card,'structure-child').some(x=>x.children[0].children.some(y=>y.href==='#node/ai-operator-compiler'))||!all(card,'structure-track').length)throw Error('missing actual growth graph / branch link');
const id='future-branch',path='proposals/structure-2026-12-25-fixture.json',n={id,kind:'branch',parent:'ai-compute-memory',title:'Future fixture',checked_date:'2026-12-24',updated_at:'2026-12-24'};
by.set(id,n);ns.push(n);pages.structures.push({path,agent:'weekly-structure',date:'2026-12-24',nodes:[n]});structurePaths.set(id,path);
if(publicationRows().structures.find(x=>x.n.id===id).date||recentStructureIds('2026-12-25').has(id)||!pendingPublications().includes(path))throw Error('candidate or authored date counted as publication');
const real={number:123,merged_at:'2026-12-26T01:00:00Z',merge_commit_sha:'b'.repeat(40),base:{ref:'main',repo:{full_name:'genesis-agents/insight-tree'}},head:{repo:{full_name:'genesis-agents/insight-tree'}}};
mockResponses=[[{sha:'a'.repeat(40)}],[{...real,merged_at:null},real],[{filename:path,status:'added'}]];
const pub=await lookupPublication(path);if(pub?.pr!==123||mocked.length!==3)throw Error('future append-only publication lookup');
publicationIndex.set(path,pub);
if(!recentStructureIds('2026-12-25').has(id)||publicationRows().structures.find(x=>x.n.id===id).date!=='2026-12-25')throw Error('future automatic badge');
mockResponses=[[{sha:'a'.repeat(40)}],[real],[{filename:path,status:'modified'}]];
if(await lookupPublication(path))throw Error('modified file falsely counted as new');
mockResponses=[[{sha:'a'.repeat(40)}],[{...real,base:{ref:'dev',repo:{full_name:'genesis-agents/insight-tree'}}}]];
if(await lookupPublication(path))throw Error('non-main PR counted');
})().catch(e=>{console.error(e);process.exitCode=1});
"""
        subprocess.run(['node','-'],input=env+paginator+intake+helpers+test,text=True,check=True,timeout=15)

    def test_default_workspace_keeps_single_snapshot_and_complete_advanced_runtime(self):
        import json
        workspace=(ROOT/'scripts/templates/workspace-template.html').read_text()
        output=(ROOT/'tree.html').read_text()
        data=json.loads(output.split('<script id="data" type="application/json">',1)[1].split('</script>',1)[0])
        legacy=json.loads(output.split('<script id="legacy-template" type="application/json">',1)[1].split('</script>',1)[0])
        self.assertEqual(legacy,TEMPLATE)
        self.assertEqual(len(data['nodes']),len(json.loads((ROOT/'registry.json').read_text())['nodes']))
        for key in ('nodes','entities','ontology','quality'):
            self.assertEqual(data[key],json.loads((ROOT/'registry.json').read_text())[key])
        self.assertEqual(output.count('<script id="data" type="application/json">'),1)
        for page in ('daily','period','research','map','ontology','sources','ops'):
            self.assertIn("['"+page+"',",workspace)
        for route in ('#growth','#synthesis','#reviews','#global','#ontology','#sources','#agents'):
            self.assertIn(route,workspace)
        for marker in ('scheduler-state.json','collector-progress.json','writer-state.json','discovery/radar.json'):
            self.assertIn(marker,workspace)
        self.assertNotIn('99.6%',workspace)
        self.assertNotIn('离线视觉原型',workspace)

    @unittest.skipUnless(shutil.which('node'),'Node runtime not available')
    def test_workspace_read_gate_serial_and_session_circuit(self):
        workspace=(ROOT/'scripts/templates/workspace-template.html').read_text()
        live=workspace[workspace.index("const API="):workspace.index("function syncSources()")]
        fixture=r'''
let calls=0,active=0,peak=0,fail=false;
const saved=new Map(),sessionStorage={getItem:k=>saved.get(k),setItem:(k,v)=>saved.set(k,v)};
async function fetch(url,opts){calls++;active++;peak=Math.max(peak,active);
 if(opts.credentials!=='omit'||opts.method!=='GET')throw Error('unsafe request');
 await new Promise(r=>setTimeout(r,5));active--;return fail?{ok:false,status:429}:{ok:true,json:async()=>({ok:true})}}
'''
        probe=r'''
(async()=>{await Promise.all([liveGet('a'),liveGet('b'),liveGet('c')]);
 if(calls!==3||peak!==1)throw Error('parallel read');
 fail=true;const results=await Promise.allSettled([liveGet('429'),liveGet('later'),liveGet('later2')]);
 if(calls!==4||!LIVE.halt||!(Number(saved.get('insight-ui-halt-v1'))>Date.now())||results.some(x=>x.status!=='rejected'))throw Error('no circuit');
 try{await liveGet('after')}catch{}
 if(calls!==4)throw Error('retry after 429');
 fail=false;saved.set('insight-ui-halt-v1',String(Date.now()-1));await liveGet('resumed');
 if(calls!==5)throw Error('circuit never recovers');
})().catch(e=>{console.error(e);process.exit(1)});
'''
        subprocess.run(['node','-'],input=fixture+live+probe,text=True,check=True,timeout=15)

    @unittest.skipUnless(shutil.which('node'),'Node runtime not available')
    def test_workspace_five_growth_loops(self):
        """The default workspace shows the five growth loops of GROWTH.md v5 from snapshot dates alone."""
        import json
        workspace=(ROOT/'scripts/templates/workspace-template.html').read_text()
        output=(ROOT/'tree.html').read_text()
        data=output.split('<script id="data" type="application/json">',1)[1].split('</script>',1)[0]
        loops=workspace[workspace.index('let loopCache=null;'):workspace.index('const LOOP_STATE=')]
        for marker in ("+pulse()+","'<div class=\"home-grid\">","function evCard(","pagebar('dailyN',list.length,size)"):
            self.assertIn(marker,workspace)
        self.assertNotIn('研究判断，不等于正式核实趋势',workspace)
        fixture=r'''
const D=DATA,N=new Map(D.nodes.map(x=>[x.id,x])),E=new Map(D.entities.map(x=>[x.id,x])),EV=D.nodes.filter(n=>n.kind==='evidence');
const entityIds=n=>(n.resolved_entities||[]).map(x=>x.id),validDate=s=>typeof s==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(s);
let TODAY='2026-12-25';const torontoDay=()=>TODAY;
'''.replace('DATA',data,1)
        probe=r'''
let rows=growthLoops();
if(rows.map(r=>r.key).join()!=='evidence,entity,relation,structure,synthesis')throw Error('five loops in order');
if(rows.some(r=>r.spark.length!==14||r.days[13]!==TODAY||r.week!==r.spark.slice(-7).reduce((a,b)=>a+b,0)))throw Error('14-day series');
const ev=rows[0];if(ev.total!==EV.filter(n=>n.status==='已核实').length||ev.last>TODAY)throw Error('evidence totals');
if(rows.find(r=>r.key==='synthesis').total!==D.pages.syntheses.length)throw Error('synthesis total');
if(rows.some(r=>!['ok','warn','risk'].includes(r.state)))throw Error('state');
TODAY='2027-03-01';loopCache=null;rows=growthLoops();
if(rows.some(r=>r.state!=='risk'||r.week!==0))throw Error('stale growth must read as stalled, never fabricated');
'''
        subprocess.run(['node','-'],input=fixture+loops+probe,text=True,check=True,timeout=15)

    @unittest.skipUnless(shutil.which('node'),'Node runtime not available')
    def test_workspace_reader_first_navigation(self):
        """Records open as addressable pages, the sidebar owns its collapse control, and browse lists stay bounded."""
        workspace=(ROOT/'scripts/templates/workspace-template.html').read_text()
        output=(ROOT/'tree.html').read_text()
        side=workspace[workspace.index('<aside class="side"'):workspace.index('</aside>')]
        self.assertIn('id="desktopToggle"',side)
        self.assertNotIn('function showEvidence',workspace)
        import re
        labels=re.findall(r"\['\w+','([^']+)','([^']+)','\w+'\]",workspace[workspace.index('const PAGE='):workspace.index('const S=')])
        self.assertEqual(len(labels),8)
        self.assertEqual([n for n,_ in labels],['每日洞察','趋势研判','指标演进','技术地图','科研本体','研究议题','信源覆盖','生长运行'])
        for marker in ("pageSlice('propN',props,8)","pageSlice('candN',cands,8)","pageSlice('clusterN',open,10)","pageSlice('legacyN',","pageSlice('metricN',rows,12)","pts.slice(-60)","c.evidence_ids.slice(-20)","不同来源只画点","正式命题单独标明真实批准","emergingPanel(D.pages.syntheses?.[0],6,","items.slice(0,limit)","section('正在跟踪的判断'"):
            self.assertIn(marker,workspace)
        self.assertTrue(all(len(name)==4 and len(group)==4 for name,group in labels),labels)
        for marker in ("case 'evidence':if(N.has(value))go('#node/'+value)","case 'entity':if(E.has(value))go('#entity/'+value)",
                       "history.pushState(null,'','#'+page)","const DIR_LIMIT=12,ENT_PAGE=24,EV_PAGE=10",
                       "pageSlice('entityN',list,ENT_PAGE)","pageSlice('nodeEvN',list,EV_PAGE)","rows.slice(0,DIR_LIMIT)",
                       "const GRAPH_FANOUT=12,GRAPH_CO=6","seg('mapView',[['dir','目录'],['graph','结构图谱']])","card('关系图谱',entityGraph(e)",
                       "else if(route==='global'){S.mapView='graph';setPage('map',false,true)}","kids.slice(0,DIR_LIMIT)","order.slice(0,14)",
                       "['period','趋势研判',","esc(t.headline||t.title)","(PRIO[b.t.priority]||0)-(PRIO[a.t.priority]||0)||b.s.score-a.s.score",
                       "不代表置信度","<dt>下一步</dt>","<dt>还不能说的</dt>",
                       "function stageLandscape(r)","if(!placed.length&&tone!=='risk')return ''","if(!staged.length)return ''","r.stage_addendum?","stageQuadrant(rows,num)","这只是一个研究范围，还不是判断","function topicFocus(t)"):
            self.assertIn(marker,workspace)
        data=output.split('<script id="data" type="application/json">',1)[1].split('</script>',1)[0]
        index=workspace[workspace.index('let indexCache=null;'):workspace.index('const EMPTY_STAT=')]
        fixture=r'''
const D=DATA,N=new Map(D.nodes.map(x=>[x.id,x])),E=new Map(D.entities.map(x=>[x.id,x])),EV=D.nodes.filter(n=>n.kind==='evidence');
const entityIds=n=>(n.resolved_entities||[]).map(x=>x.id);
const domain=n=>{let a=n;while(a&&a.kind!=='domain'&&a.parent)a=N.get(a.parent);return a?.kind==='domain'?a:null};
'''.replace('DATA',data,1)
        probe=r'''
const I=idx();
if((I.nodeEv.get(D.root)||[]).length!==EV.length)throw Error('every evidence leaf rolls up to the root');
for(const n of EV){let a=N.get(n.parent);while(a){if(!I.nodeEv.get(a.id).includes(n))throw Error('ancestor roll-up');a=N.get(a.parent)}}
for(const [id,s] of I.entStat){if(!E.has(id))throw Error('unknown entity');if(s.ev.some((x,i)=>i&&(s.ev[i-1].event_date||'')<(x.event_date||'')))throw Error('timeline order')}
for(const r of D.ontology.relations)for(const id of r.evidence_ids||[])if(!I.relByEv.get(id).includes(r))throw Error('relation by evidence');
'''
        subprocess.run(['node','-'],input=fixture+index+probe,text=True,check=True,timeout=15)
