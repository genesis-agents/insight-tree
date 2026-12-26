import sys as _sys, pathlib as _pl  # scripts/ is grouped into subfolders; make sibling groups importable
_sys.path[:0] = [str(_pl.Path(__file__).resolve().parents[1] / _d) for _d in ('core', 'guards', 'pipeline', 'tests')]
import copy, json, unittest, tempfile
from pathlib import Path
from intake import process, plain_json, write_candidate
ROOT=Path(__file__).resolve().parents[2]
ROWS=json.loads((ROOT/'registry.json').read_text())['nodes']
ENTS=json.loads((ROOT/'entities.json').read_text())['entities']
SOURCE=next(x for x in ROWS if x['id']=='e-n-kv-llmd-tpu-20261222')
def record(**overrides):
    v={k:SOURCE[k] for k in ('title','parent','event_key','source_url','source_type','event_date','checked_date','summary')}
    v.update(facts='从项目原始资料提取的核实事实。',boundaries='仅为特定条件下的项目自测。',verification='测试数据，不写入主树。')
    v.update(overrides)
    return v
def ontology_manifest():
    return {'entities':[{'key':'zqxw','mention':'zqxw','candidate':{'name':'zqxw','type':'project','aliases':[],'distinct_from':{}},'verification':'Synthetic fixture explicitly names this test project.'}],'relations':[],'trend_candidates':[],'no_relation_reason':'Synthetic test has no second entity or explicit relation.'}

def run(*records):
    return process({'version':1,'agent':'test-agent','records':list(records)},ROWS,ENTS)
class TestIntake(unittest.TestCase):
    def test_source_duplicate(self):
        self.assertEqual(run(record(source_url=SOURCE['source_url']+'?utm_source=test'))['results'][0]['decision'],'skipped_duplicate')
    def test_same_event_different_url(self):
        self.assertEqual(run(record(source_url='https://example.org/other'))['results'][0]['decision'],'held_same_event')
    def test_semantic_paraphrase(self):
        r=run(record(event_key='different-label-20261222',source_url='https://example.org/new'))
        self.assertEqual(r['results'][0]['decision'],'held_semantic')
    def test_ambiguous_entity(self):
        # Use valid existing parent, avoiding any inference from a named Nvidia branch.
        p=next(n['id'] for n in ROWS if n['kind']=='domain' and '无线' in n['title'])
        r=run(record(title='Dynamo',summary='Dynamo',parent=p,event_key='ambiguous-20261222',source_url='https://example.org/ambiguous'))
        self.assertEqual(r['results'][0]['decision'],'held_entity')
    def test_unknown_entity(self):
        r=run(record(event_key='unknown-20261222',source_url='https://example.org/unknown',entities=['not-real']))
        self.assertEqual(r['results'][0]['decision'],'held_entity')
    def test_path_override(self):
        r=run(record(id='../AGENTS.md'))
        self.assertEqual(r['results'][0]['decision'],'rejected')
    def test_bad_url(self):
        r=run(record(source_url='javascript:alert(1)'))
        self.assertEqual(r['results'][0]['decision'],'rejected')
    def test_insight_and_research_sections(self):
        p=next(n['id'] for n in ROWS if n['kind']=='domain' and '无线' in n['title'])
        n=record(title='synthetic zqxw experimental prototype',summary='zqxw calibration example',parent=p,event_key='synthetic-zqxw-20261222',source_url='https://example.org/synthetic',ontology_review=ontology_manifest(),insight='Research judgement',research='Verification question')
        result=run(n)
        self.assertEqual(len(result['accepted']),1)
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'nodes').mkdir()
            write_candidate(root,result['accepted'][0],'test-agent',1,'0'*40)
            body=next((root/'nodes').glob('*.md')).read_text()
            self.assertIn('## 核心洞察（研究判断）\nResearch judgement',body)
            self.assertIn('## 研究机会与验证问题\nVerification question',body)
    def test_missing_manifest_is_held(self):
        p=next(n['id'] for n in ROWS if n['kind']=='domain' and '无线' in n['title'])
        n=record(title='synthetic zqxw experimental prototype',summary='zqxw calibration example',parent=p,event_key='synthetic-zqxw-20261222',source_url='https://example.org/synthetic')
        self.assertEqual(run(n)['results'][0]['decision'],'held_ontology')
    def test_invalid_relation_is_held(self):
        p=next(n['id'] for n in ROWS if n['kind']=='domain' and '无线' in n['title'])
        m=ontology_manifest();m['relations']=[{'subject':'zqxw','predicate':'uses','object':'not-real','statement':'Synthetic relation','boundary':'Synthetic simulation','verification':'Synthetic fixture only; no real fact.'}]
        n=record(title='synthetic zqxw experimental prototype',summary='zqxw calibration example',parent=p,event_key='synthetic-zqxw-20261222',source_url='https://example.org/synthetic',ontology_review=m,insight='Research judgement',research='Verification question')
        self.assertEqual(run(n)['results'][0]['decision'],'held_ontology')
    def test_pending_candidate_and_source_local_resolution(self):
        from enrichment import candidate_id, queue
        from dedup import resolve
        p=next(n['id'] for n in ROWS if n['kind']=='domain' and '无线' in n['title'])
        m=ontology_manifest()
        n=record(title='synthetic zqxw experimental prototype',summary='zqxw calibration example',parent=p,event_key='synthetic-zqxw-20261222',source_url='https://example.org/synthetic',ontology_review=m,insight='Research judgement',research='Verification question')
        accepted=run(n)['accepted'][0]
        ont={'relations':[],'relation_types':{}}
        accepted['resolved_entities']=[]
        self.assertEqual(queue([accepted],ENTS,ont)['counts']['pending'],1)
        c=m['entities'][0]['candidate'];i=candidate_id(c)
        d=ENTS+[{'id':i,'name':'zqxw','type':'project','aliases':['zqxw'],'evidence':[{'node_id':'unrelated-evidence'}]}]
        accepted['resolved_entities'],_=resolve(accepted,d)
        self.assertIn(i,{e['id'] for e in accepted['resolved_entities']})
        self.assertEqual(queue([accepted],d,ont)['counts']['closed'],1)
        self.assertFalse(resolve({'title':'zqxw','id':'unrelated-other'},d)[0])
    def test_semantic_contract_required_for_new_candidates(self):
        from enrichment import validate
        types=json.loads((ROOT/'ontology/relation-types.json').read_text())['types']
        e1={'key':'software','mention':'llm-d','canonical_id':'project-llm-d','verification':'Synthetic fixture local anchor for the llm-d software project.'}
        e2={'key':'platform','mention':'TPU','canonical_id':'tech-tpu','verification':'Synthetic fixture local anchor for TPU compute platform.'}
        rel={'subject':'software','predicate':'runs_on','object':'platform','statement':'Synthetic fixture models actual runtime.','boundary':'Only a synthetic fixture; no publication.','verification':'Synthetic test checks the predicate contract, not the truth of a source.'}
        m={'entities':[e1,e2],'relations':[rel],'trend_candidates':[],'no_relation_reason':''}
        node={'title':'llm-d TPU','summary':'Synthetic case','ontology_review':m}
        with self.assertRaises(ValueError):validate(node,ENTS,ROWS,types)
        rel['semantics']={'subject_role':'software','object_role':'compute_platform','mode':'experiment','source_locator':'Fixture page 4 section A','predicate_reason':'Fixture distinguishes actual software execution from generic adoption.'}
        self.assertEqual(validate(node,ENTS,ROWS,types),{'project-llm-d','tech-tpu'})
        rel['predicate']='uses'
        with self.assertRaises(ValueError):validate(node,ENTS,ROWS,types)
        rel['predicate']='runs_on';rel['semantics']['mode']='planned'
        with self.assertRaises(ValueError):validate(node,ENTS,ROWS,types)
    def test_registered_short_alias_only(self):
        from enrichment import validate, approved_ids
        entity=next(e for e in ENTS if e['id']=='tech-decode')
        self.assertIn('解码',entity['aliases'])
        manifest=ontology_manifest()
        manifest['entities']=[{'key':'decode','mention':'解码','canonical_id':entity['id'],'verification':'Synthetic source explicitly identifies the decoding phase.'}]
        node={'title':'解码实验','summary':'Synthetic simulation','ontology_review':manifest}
        self.assertEqual(validate(node,ENTS,ROWS,{}),{entity['id']})
        self.assertEqual(approved_ids(node,ENTS),{entity['id']})
        with self.assertRaises(ValueError):validate(dict(node,title='Unrelated experiment'),ENTS,ROWS,{})
        ambiguous=ENTS+[{'id':'ambiguous','type':'concept','name':'Another concept','aliases':['解码']}]
        with self.assertRaises(ValueError):validate(node,ambiguous,ROWS,{})
        bad=copy.deepcopy(node);bad['ontology_review']['entities']=[{'key':'new','mention':'解码','candidate':{'name':'解码','type':'concept','aliases':[],'distinct_from':{}},'verification':'Synthetic fixture is not an authorized new entity.'}]
        with self.assertRaises(ValueError):validate(bad,ENTS,ROWS,{})
    def test_fenced_body(self):
        self.assertEqual(plain_json('```json\n{"version":1}\n```'),{'version':1})
    def test_new_and_batch_repeat(self):
        p=next(n['id'] for n in ROWS if n['kind']=='domain' and '无线' in n['title'])
        n=record(title='synthetic zqxw experimental prototype',summary='zqxw calibration example',parent=p,event_key='synthetic-zqxw-20261222',source_url='https://example.org/synthetic',ontology_review=ontology_manifest(),insight='Research judgement',research='Verification question')
        r=run(n,n)
        self.assertEqual([x['decision'] for x in r['results']],['accepted_candidate','skipped_duplicate'])
        self.assertEqual(len(r['accepted']),1)
        self.assertEqual(r['accepted'][0]['kind'],'evidence')
    def test_metric_can_bind_to_indicator(self):
        p=next(n['id'] for n in ROWS if n['kind']=='domain' and '无线' in n['title'])
        m={'label':'数据中心季度营收','value':'89.0B 美元','context':'官方新闻稿','indicator':'accelerator-dc-revenue','number':89.0,'basis':'财报披露','subject':'Vendor DC','as_of':'2026-07-26'}
        n=record(title='synthetic zqxw bound metric',summary='zqxw metric binding example',parent=p,event_key='synthetic-zqxw-metric-20261222',source_url='https://example.org/synthetic-metric',ontology_review=ontology_manifest(),insight='Research judgement',research='Verification question',metrics=[m])
        r=run(n)
        self.assertEqual(r['results'][0]['decision'],'accepted_candidate')
        self.assertEqual(r['accepted'][0]['metrics'][0]['indicator'],'accelerator-dc-revenue')
        for bad in ({'number':90},{'indicator':'nope'},{'basis':'guess'}):
            r=run(record(**{**n,'metrics':[{**m,**bad}],'event_key':'synthetic-zqxw-metric-bad','source_url':'https://example.org/synthetic-bad'}))
            self.assertEqual(r['results'][0]['decision'],'rejected')
if __name__=='__main__':unittest.main(verbosity=2)
