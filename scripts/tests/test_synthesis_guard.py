import sys as _sys, pathlib as _pl  # scripts/ is grouped into subfolders; make sibling groups importable
_sys.path[:0] = [str(_pl.Path(__file__).resolve().parents[1] / _d) for _d in ('core', 'guards', 'pipeline', 'tests')]
import unittest
from pathlib import Path
from trend_guard import validate_trend_claims
from copy import deepcopy
from datetime import date
from synthesis_guard import validate, changed_paths, snapshot_stats, validate_addendum, validate_hype_addendum

NODES=[{'id':'root','kind':'root','parent':None},
       {'id':'domain','kind':'domain','parent':'root'},
       {'id':'a','kind':'branch','parent':'domain'},
       {'id':'b','kind':'branch','parent':'domain'}]
for i,parent in enumerate(('a','a','b'),1):
    NODES.append({'id':f'e-{i}','kind':'evidence','parent':parent,'status':'已核实',
                  'source_url':f'https://example{i}.org','event_key':f'event-{i}','event_date':'2026-12-21'})
R={'nodes':NODES,'entities':[]}
PATH='synthesis/weekly-2026-12-27.json'
ITEM={'title':'Research judgment','change':'新兴','assessment':'Compare mechanisms','boundary':'Not independent validation of performance',
      'next_check':'Test in field','evidence_ids':['e-1','e-2'],'counter_evidence_ids':[],'related_ids':['a']}
REPORT={'version':1,'agent':'periodic-synthesis','cadence':'weekly','period_start':'2026-12-21','period_end':'2026-12-27',
        'review_date':'2026-12-28','base_sha':'base','title':'Weekly','coverage':'Public registry','comparison':'First weekly report',
        'summary':'Evidence overview','stats':snapshot_stats(R,date(2026,12,21),date(2026,12,27)),
        'key_trends':[ITEM],'clues':[],'major_topics':[]}
ITEM_V1=dict(ITEM)
ITEM.update({'priority':'高','headline':'Mechanism shifts','implication':'Changes routing decisions','signals':'Confirm: field test; refute: no gain',
             'stages':[{'curve':'技术成熟','phase':'现场试验','previous':'原型验证','basis':'Operator field trial disclosed','evidence_ids':['e-1']}]})
ITEM['short']='Routing shift'
ITEM['hype_gap']='No public launch or investment disclosures yet; check vendor filings next period'
REPORT['version']=3;REPORT['intake_triage']=[];REPORT['cluster_review']=[]
class ShortNameTests(unittest.TestCase):
    def test_v3_item_requires_short(self):
        p=deepcopy(REPORT);del p['key_trends'][0]['short']
        with self.assertRaises(ValueError):validate(R,p,'base',PATH)
    def test_short_rules(self):
        for bad in ('','推理状态从单副本资源向分层协同演进','KV 缓存分层…',ITEM['headline']):
            p=deepcopy(REPORT);p['key_trends'][0]['short']=bad
            with self.assertRaises(ValueError,msg=bad):validate(R,p,'base',PATH)
    def test_short_twelve_chinese_ok(self):
        p=deepcopy(REPORT);p['key_trends'][0]['short']='推理状态分层与跨机架协同';validate(R,p,'base',PATH)
        p['key_trends'][0]['short']='AI-RAN 算力';validate(R,p,'base',PATH)
class HypeGapTests(unittest.TestCase):
    def test_high_medium_item_needs_hype_stage_or_gap(self):
        p=deepcopy(REPORT);del p['key_trends'][0]['hype_gap']
        with self.assertRaises(ValueError):validate(R,p,'base',PATH)
        p['key_trends'][0]['stages'].append({'curve':'市场预期','phase':'期望升温','previous':'','basis':'Several vendors announced products this year','evidence_ids':['e-2']})
        self.assertEqual(validate(R,p,'base',PATH),1)
    def test_gap_must_be_text_and_not_with_hype_stage(self):
        p=deepcopy(REPORT);p['key_trends'][0]['hype_gap']=' '
        with self.assertRaises(ValueError):validate(R,p,'base',PATH)
        p=deepcopy(REPORT);p['key_trends'][0]['stages'].append({'curve':'市场预期','phase':'萌芽','previous':'','basis':'First disclosures','evidence_ids':['e-1']})
        with self.assertRaises(ValueError):validate(R,p,'base',PATH)
    def test_low_priority_and_earlier_reports_exempt(self):
        p=deepcopy(REPORT);del p['key_trends'][0]['hype_gap'];p['key_trends'][0]['priority']='低'
        self.assertEqual(validate(R,p,'base',PATH),1)
class TriageV3Tests(unittest.TestCase):
    def test_v3_required_from_2026_12_27(self):
        p=deepcopy(REPORT);p['version']=2;del p['intake_triage'];del p['cluster_review']
        with self.assertRaises(ValueError):validate(R,p,'base',PATH)
    def test_newly_ingested_leaf_must_be_triaged(self):
        with self.assertRaises(ValueError):validate(R,REPORT,'base',PATH,{'e-3'})
        p=deepcopy(REPORT);p['intake_triage']=[{'id':'e-3','decision':'暂不纳入','reason':'Single vendor claim, wait for field data'}]
        self.assertEqual(validate(R,p,'base',PATH,{'e-3'}),1)
    def test_cited_leaf_counts_as_triaged(self):
        self.assertEqual(validate(R,REPORT,'base',PATH,{'e-1'}),1)
    def test_triage_rejects_unknown_or_bad_decision(self):
        for t in ({'id':'e-9','decision':'暂不纳入','reason':'Not newly ingested here'},{'id':'e-3','decision':'忽略','reason':'Invalid decision label'}):
            p=deepcopy(REPORT);p['intake_triage']=[t]
            with self.assertRaises(ValueError):validate(R,p,'base',PATH,{'e-3'})
    def test_open_clusters_must_be_reviewed(self):
        reg=deepcopy(R);reg['trends']={'clusters':[{'id':'c-1','state':'待命题化'},{'id':'c-2','state':'候选待批'}]}
        with self.assertRaises(ValueError):validate(reg,REPORT,'base',PATH)
        p=deepcopy(REPORT);p['cluster_review']=[{'cluster_id':'c-1','decision':'提出候选命题','reason':'Three operators ship the same delivery model'}]
        self.assertEqual(validate(reg,p,'base',PATH),1)
        p['cluster_review'].append({'cluster_id':'c-2','decision':'暂不命题','reason':'Already has a pending candidate'})
        with self.assertRaises(ValueError):validate(reg,p,'base',PATH)
class SynthesisTests(unittest.TestCase):
    def test_valid(self):self.assertEqual(validate(R,REPORT,'base',PATH),1)
    def test_v2_required_for_new_reports(self):
        p=deepcopy(REPORT);p['version']=1;p['key_trends']=[dict(ITEM_V1)]
        with self.assertRaises(ValueError):validate(R,p,'base',PATH)
    def test_v1_accepted_for_legacy_reports(self):
        p=deepcopy(REPORT);p['version']=1;p['key_trends']=[dict(ITEM_V1)];p['review_date']='2026-12-28';p.pop('intake_triage');p.pop('cluster_review')
        legacy=deepcopy(p);legacy['review_date']='2026-12-25';legacy['period_start']='2026-12-14';legacy['period_end']='2026-12-20'
        legacy['stats']=snapshot_stats(R,date(2026,12,14),date(2026,12,20))
        self.assertEqual(validate(R,legacy,'base','synthesis/weekly-2026-12-20.json'),1)
    def test_v2_fields(self):
        for key,bad in (('priority','urgent'),('headline','x'*37),('implication',''),('signals','')):
            p=deepcopy(REPORT);p['key_trends'][0][key]=bad
            with self.assertRaises(ValueError):validate(R,p,'base',PATH)
        p=deepcopy(REPORT);del p['key_trends'][0]['signals']
        with self.assertRaises(ValueError):validate(R,p,'base',PATH)
    def test_v2_stages(self):
        bad=[{'curve':'技术成熟','phase':'爆发','previous':'','basis':'x','evidence_ids':['e-1']},
             {'curve':'热度','phase':'萌芽','previous':'','basis':'x','evidence_ids':['e-1']},
             {'curve':'技术成熟','phase':'现场试验','previous':'','basis':'','evidence_ids':['e-1']},
             {'curve':'技术成熟','phase':'现场试验','previous':'','basis':'x','evidence_ids':['e-3']},
             {'curve':'技术成熟','phase':'现场试验','previous':'','basis':'x','evidence_ids':[]}]
        for st in bad:
            p=deepcopy(REPORT);p['key_trends'][0]['stages']=[st]
            with self.assertRaises(ValueError):validate(R,p,'base',PATH)
        p=deepcopy(REPORT);p['key_trends'][0]['stages']=[]
        with self.assertRaises(ValueError):validate(R,p,'base',PATH)
        p=deepcopy(REPORT);s0=p['key_trends'][0]['stages'][0];p['key_trends'][0]['stages']=[s0,dict(s0)]
        with self.assertRaises(ValueError):validate(R,p,'base',PATH)
        p=deepcopy(REPORT);del p['key_trends'][0]['hype_gap'];p['key_trends'][0]['stages'].append({'curve':'市场预期','phase':'预期顶峰','previous':'','basis':'Multiple vendor launches','evidence_ids':['e-1','e-2']})
        self.assertEqual(validate(R,p,'base',PATH),1)
    def test_v2_priority_order_and_cap(self):
        low={**ITEM,'title':'Second','short':'Second','priority':'低','evidence_ids':['e-2','e-3'],'stages':[{'curve':'技术成熟','phase':'原型验证','previous':'','basis':'Prototype disclosed','evidence_ids':['e-2']}]}
        p=deepcopy(REPORT);p['key_trends']=[low,ITEM]
        with self.assertRaises(ValueError):validate(R,p,'base',PATH)
        p['key_trends']=[ITEM,low];self.assertEqual(validate(R,p,'base',PATH),2)
        p['key_trends']=[ITEM,{**low,'priority':'高'}];p['clues']=[{**ITEM,'title':'Third','short':'Third','evidence_ids':['e-3'],'stages':[{'curve':'技术成熟','phase':'原型验证','previous':'','basis':'Prototype disclosed','evidence_ids':['e-3']}]}]
        with self.assertRaises(ValueError):validate(R,p,'base',PATH)
    def test_bad_scope(self):
        self.assertEqual(changed_paths([('A',PATH),('M','tree.html')]),PATH)
        with self.assertRaises(ValueError):changed_paths([('A',PATH),('M','tree.html'),('M','nodes/a.md')])
        self.assertEqual(changed_paths([('A',PATH),('M','tree.html'),('M','registry.json'),('M','TREE.md')]),PATH)
        self.assertEqual(changed_paths([('A',PATH)]),PATH)  # derived views are no longer committed
        with self.assertRaises(ValueError):changed_paths([('A',PATH),('M','tree.html'),('M','entities.json')])
    def test_stale(self):
        with self.assertRaises(ValueError):validate(R,REPORT,'different',PATH)
    def test_bad_stats(self):
        p=deepcopy(REPORT);p['stats']['period_events']=50
        with self.assertRaises(ValueError):validate(R,p,'base',PATH)
    def test_bad_source(self):
        p=deepcopy(REPORT);p['key_trends'][0]['evidence_ids']=['e-1','a']
        with self.assertRaises(ValueError):validate(R,p,'base',PATH)
    def test_single_source_not_trend(self):
        p=deepcopy(REPORT);p['key_trends'][0]['evidence_ids']=['e-1']
        with self.assertRaises(ValueError):validate(R,p,'base',PATH)
    def test_cross_branch(self):
        p=deepcopy(REPORT);p['major_topics']=[{**ITEM,'title':'Major','short':'Major','evidence_ids':['e-1','e-2','e-3']}]
        self.assertEqual(validate(R,p,'base',PATH),2)
        r=deepcopy(R);r['nodes'][-1]['parent']='a'
        with self.assertRaises(ValueError):validate(r,p,'base',PATH)
    def test_counter_conflict(self):
        p=deepcopy(REPORT);p['key_trends'][0]['counter_evidence_ids']=['e-1']
        with self.assertRaises(ValueError):validate(R,p,'base',PATH)
    def test_bad_period(self):
        p=deepcopy(REPORT);p['period_start']='2026-12-20'
        with self.assertRaises(ValueError):validate(R,p,'base',PATH)
    def test_yearly_period(self):
        from synthesis_guard import period
        from datetime import date
        period('yearly',date(2026,1,1),date(2026,12,31),date(2027,1,2))
        for start,end in ((date(2026,1,2),date(2026,12,31)),(date(2026,1,1),date(2026,12,30)),(date(2025,1,1),date(2026,12,31))):
            with self.assertRaises(ValueError):period('yearly',start,end,date(2027,1,2))
        from synthesis_cycle import report_file
        self.assertTrue(report_file('synthesis/yearly-2026-12-31.json'))
    def test_empty_allowed(self):
        p=deepcopy(REPORT);p['key_trends']=[]
        self.assertEqual(validate(R,p,'base',PATH),0)
class HypeAddendumTests(unittest.TestCase):
    def setUp(self):
        self.report=deepcopy(REPORT);self.report['version']=1;self.report['key_trends']=[dict(ITEM_V1)]
        self.path='synthesis/stages/weekly-2026-12-27.hype.json'
        self.add={'version':1,'agent':'periodic-synthesis','report':PATH,'review_date':'2026-12-28','base_sha':'base','method':'Placed from launch density',
                  'items':[{'section':'key_trends','index':0,'title':'Research judgment',
                            'stage':{'curve':'市场预期','phase':'期望升温','previous':'','basis':'Two vendors launched products','evidence_ids':['e-1','e-2']}}]}
    def test_optional_short(self):
        a=deepcopy(self.add);a['items'][0]['short']='Launch wave';self.assertEqual(validate_hype_addendum(self.report,a,'base',self.path),1)
        a['items'][0]['short']='x'*30
        with self.assertRaises(ValueError):validate_hype_addendum(self.report,a,'base',self.path)
    def test_valid_any_version(self):
        self.assertEqual(validate_hype_addendum(self.report,self.add,'base',self.path),1)
        v3=deepcopy(REPORT);self.assertEqual(validate_hype_addendum(v3,self.add,'base',self.path),1)
    def test_scope(self):
        self.assertEqual(changed_paths([('A',self.path),('M','tree.html')]),self.path)
        with self.assertRaises(ValueError):changed_paths([('A',self.path),('A','synthesis/stages/weekly-2026-12-27.json'),('M','tree.html')])
    def test_rejects(self):
        for key,val in (('base_sha','other'),('report','synthesis/weekly-2026-12-20.json'),('review_date','2026-12-27'),('method','')):
            a=deepcopy(self.add);a[key]=val
            with self.assertRaises(ValueError):validate_hype_addendum(self.report,a,'base',self.path)
        for patch in ({'curve':'技术成熟','phase':'现场试验'},{'phase':'爆发'},{'evidence_ids':['e-3']},{'basis':''}):
            a=deepcopy(self.add);a['items'][0]['stage'].update(patch)
            with self.assertRaises(ValueError,msg=str(patch)):validate_hype_addendum(self.report,a,'base',self.path)
        a=deepcopy(self.add);a['items'][0]['title']='Other'
        with self.assertRaises(ValueError):validate_hype_addendum(self.report,a,'base',self.path)
        a=deepcopy(self.add);a['items'].append(deepcopy(a['items'][0]))
        with self.assertRaises(ValueError):validate_hype_addendum(self.report,a,'base',self.path)
        placed=deepcopy(REPORT);del placed['key_trends'][0]['hype_gap']
        placed['key_trends'][0]['stages'].append({'curve':'市场预期','phase':'萌芽','previous':'','basis':'First launch','evidence_ids':['e-1']})
        with self.assertRaises(ValueError):validate_hype_addendum(placed,self.add,'base',self.path)
class StageAddendumTests(unittest.TestCase):
    def setUp(self):
        self.report=deepcopy(REPORT);self.report['version']=1;self.report['key_trends']=[dict(ITEM_V1)]
        self.path='synthesis/stages/weekly-2026-12-27.json'
        self.add={'version':1,'agent':'periodic-synthesis','report':PATH,'review_date':'2026-12-28','base_sha':'base','method':'Placed from cited evidence types',
                  'items':[{'section':'key_trends','index':0,'title':'Research judgment','priority':'中',
                            'stages':[{'curve':'技术成熟','phase':'现场试验','previous':'','basis':'Operator trial','evidence_ids':['e-1']}]}]}
    def test_valid(self):self.assertEqual(validate_addendum(self.report,self.add,'base',self.path),1)
    def test_scope(self):
        self.assertEqual(changed_paths([('A',self.path),('M','tree.html')]),self.path)
        with self.assertRaises(ValueError):changed_paths([('A',self.path),('M',PATH),('M','tree.html')])
    def test_rejects(self):
        cases=[('base_sha','other'),('report','synthesis/weekly-2026-12-20.json'),('review_date','2026-12-27'),('method','')]
        for key,val in cases:
            a=deepcopy(self.add);a[key]=val
            with self.assertRaises(ValueError):validate_addendum(self.report,a,'base',self.path)
        for key,val in (('title','Other'),('index',3),('priority','urgent')):
            a=deepcopy(self.add);a['items'][0][key]=val
            with self.assertRaises(ValueError):validate_addendum(self.report,a,'base',self.path)
        a=deepcopy(self.add);a['items'][0]['stages'][0]['evidence_ids']=['e-3']
        with self.assertRaises(ValueError):validate_addendum(self.report,a,'base',self.path)
        a=deepcopy(self.add);a['items'].append(deepcopy(a['items'][0]))
        with self.assertRaises(ValueError):validate_addendum(self.report,a,'base',self.path)
        v2=deepcopy(REPORT)
        with self.assertRaises(ValueError):validate_addendum(v2,self.add,'base',self.path)
class FormalTrendTests(unittest.TestCase):
    def setUp(self):
        self.r=deepcopy(R)
        self.n={'id':'claim','kind':'trend','title':'Directional claim','status':'待核实'}
        self.r['nodes'].append(self.n)
        self.r['ontology']={'relations':[]}
        self.claim={'direction':'增强','period_start':'2026-12-21','period_end':'2026-12-27',
                    'reviewed_date':'2026-12-28','baseline':'Comparison','mechanism':'Mechanism',
                    'boundary':'Boundary including counterevidence search','falsifier':'Test',
                    'evidence_ids':['e-1','e-2'],'counter_evidence_ids':[]}
    def promote(self):
        self.n.update(status='已核实',trend_assessment=deepcopy(self.claim))
        self.r['ontology']['relations']=[
            {'subject':i,'object':'claim','predicate':'supports','claim_level':'research_judgment',
             'semantic_contract':'structured','evidence_ids':[i]} for i in ['e-1','e-2']]
    def test_legacy_topic_not_promoted(self):
        validate_trend_claims(self.r)
        self.n['status']='已核实'
        with self.assertRaises(ValueError):validate_trend_claims(self.r)
    def test_contract_with_two_explicit_events(self):
        self.promote();validate_trend_claims(self.r)
    def test_navigation_is_not_support(self):
        self.promote();self.r['ontology']['relations'].pop()
        with self.assertRaises(ValueError):validate_trend_claims(self.r)
    def test_duplicate_event_not_independent(self):
        self.promote()
        next(n for n in self.r['nodes'] if n['id']=='e-2')['event_key']='event-1'
        with self.assertRaises(ValueError):validate_trend_claims(self.r)
    def test_post_period_event_is_rejected(self):
        self.promote()
        next(n for n in self.r['nodes'] if n['id']=='e-2')['event_date']='2026-12-28'
        with self.assertRaises(ValueError):validate_trend_claims(self.r)
    def test_counter_needs_explicit_contradiction(self):
        self.promote();self.n['trend_assessment']['counter_evidence_ids']=['e-3']
        with self.assertRaises(ValueError):validate_trend_claims(self.r)
    def test_legacy_relation_not_precision_reviewed(self):
        self.promote();self.r['ontology']['relations'][0]['semantic_contract']='legacy_unreviewed'
        with self.assertRaises(ValueError):validate_trend_claims(self.r)

class ResearchFirstPresentationTests(unittest.TestCase):
    def test_research_first_runtime(self):
        from test_ui_scaling import UIScalingTest
        UIScalingTest('test_research_first_synthesis_and_trend_review_runtime').test_research_first_synthesis_and_trend_review_runtime()
    def test_actual_publication_growth(self):
        from test_ui_scaling import UIScalingTest
        UIScalingTest('test_publication_growth_projection').test_publication_growth_projection()
    def test_presentation_contract(self):
        template=(Path(__file__).resolve().parents[2]/'scripts/templates/tree-template.html').read_text()
        synthesis=template.split('function synthesisPage(p){',1)[1].split('function ontologyPage',1)[0]
        review=template.split('function reviewsPage(p){',1)[1].split('function copyBlock',1)[0]
        self.assertIn('if(!archive.open)return',synthesis)
        self.assertIn("archive.open=false;render()",synthesis)
        self.assertIn("[['trends','关键趋势'],['opportunities','研究机会与线索'],['evidence','证据与审核']]",synthesis)
        self.assertLess(synthesis.index('output.append(intro)'),synthesis.index('sections.opportunities.append(grid)'))
        self.assertLess(synthesis.index('sections.opportunities.append(grid)'),synthesis.index('sections.evidence.append(audit)'))
        self.assertIn('if(!audit.open||audit.childElementCount>1)return',synthesis)
        self.assertIn("[['judgment','趋势研判'],['topics','研究议题'],['queue','审核队列']]",review)
        self.assertLess(review.index('sections.judgment.append(judgments)'),review.index('sections.topics.append(agenda)'))
        self.assertLess(review.index('sections.topics.append(agenda)'),review.index('sections.queue.append(audit)'))
        self.assertIn("n.status==='已核实'&&n.trend_assessment",review)
        self.assertIn('related_verified_events',review)
        self.assertIn('非支撑结论',review)
        self.assertIn('结构演进、实时审核队列与规则',review)
class DepthV4Tests(unittest.TestCase):
    def setUp(self):
        self.r=deepcopy(REPORT);self.r['version']=4;self.r['depth_gap']=None
        self.d={'headline':'共享控制与局部约束',
            'signals':[{'evidence_id':f'e-{i}','observation':f'Observation {i}'} for i in (1,2,3)],
            'contradiction':{'driver':'Shared access','constraint':'Tail latency','driver_evidence_ids':['e-1'],'constraint_evidence_ids':['e-2']},
            'mechanism':{'steps':[{'from':'A','to':'B','explanation':'Observed access','claim_type':'直接证据','evidence_ids':['e-1']},
                {'from':'B','to':'C','explanation':'Possible contention','claim_type':'解释性假设','evidence_ids':['e-2','e-3']}],
                'alternative':'Different workloads','boundary':'Only observed settings'},
            'strategic_judgment':{'claim':'Prioritize admission controls','why_now':'Three new observations','decision':'Compare isolation policies','decision_boundary':'Under mixed load','falsifier':'No improvement after isolation','status':'研究假设'},
            'research_layout':[{'priority':'P0','control_point':'Admission','question':'Where to isolate?','method':'Controlled mixed workload','baseline':'FIFO',
                'metrics':[{'name':'P99','unit':'ms','direction':'降低'},{'name':'Throughput','unit':'req/s','direction':'不恶化'}],
                'success_criterion':'Tail lower with throughput preserved','stop_criterion':'Tail or throughput worse','evidence_ids':['e-2']}],
            'counter_evidence_ids':[],'counter_case':'No direct counterexample yet; compare no-contention case',
            'related_items':[{'section':'key_trends','index':0}]}
        self.r['deep_insights']=[self.d]
    def test_depth_chain(self):
        self.assertEqual(validate(R,self.r,'base',PATH,{'e-3'}),1)
    def test_depth_gap(self):
        self.r['deep_insights']=[]
        with self.assertRaises(ValueError):validate(R,self.r,'base',PATH)
        self.r['depth_gap']={'reason':'Insufficient comparable evidence','missing_evidence':'Field results','next_research':'Compare operators'}
        self.assertEqual(validate(R,self.r,'base',PATH),1)
    def test_reject_disconnected(self):
        self.d['mechanism']['steps'][1]['from']='X'
        with self.assertRaises(ValueError):validate(R,self.r,'base',PATH)
    def test_reject_duplicate_evidence(self):
        self.d['signals'][2]['evidence_id']='e-1'
        with self.assertRaises(ValueError):validate(R,self.r,'base',PATH)
    def test_reject_same_side_anchors(self):
        self.d['contradiction']['constraint_evidence_ids']=['e-1']
        with self.assertRaises(ValueError):validate(R,self.r,'base',PATH)
    def test_reject_unlabelled_inference(self):
        self.d['mechanism']['steps'][1]['claim_type']='事实'
        with self.assertRaises(ValueError):validate(R,self.r,'base',PATH)
    def test_reject_unmeasurable(self):
        self.d['research_layout'][0]['metrics'].pop()
        with self.assertRaises(ValueError):validate(R,self.r,'base',PATH)
    def test_reject_repeated_description(self):
        self.d['strategic_judgment']['claim']='Observation 1'
        with self.assertRaises(ValueError):validate(R,self.r,'base',PATH)
    def test_open_period(self):
        self.r['review_date']='2026-12-27'
        with self.assertRaises(ValueError):validate(R,self.r,'base',PATH)

if __name__=='__main__':unittest.main(verbosity=2)
