import copy, json, unittest, tempfile
from pathlib import Path
from intake import process, plain_json, write_candidate
ROOT=Path(__file__).resolve().parents[1]
ROWS=json.loads((ROOT/'registry.json').read_text())['nodes']
ENTS=json.loads((ROOT/'entities.json').read_text())['entities']
SOURCE=next(x for x in ROWS if x['id']=='e-n-kv-llmd-tpu-20261222')
def record(**overrides):
    v={k:SOURCE[k] for k in ('title','parent','event_key','source_url','source_type','event_date','checked_date','summary')}
    v.update(facts='从项目原始资料提取的核实事实。',boundaries='仅为特定条件下的项目自测。',verification='测试数据，不写入主树。')
    v.update(overrides)
    return v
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
        n=record(title='synthetic zqxw experimental prototype',summary='zqxw calibration example',parent=p,event_key='synthetic-zqxw-20261222',source_url='https://example.org/synthetic',insight='Research judgement',research='Verification question')
        result=run(n)
        self.assertEqual(len(result['accepted']),1)
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'nodes').mkdir()
            write_candidate(root,result['accepted'][0],'test-agent',1,'0'*40)
            body=next((root/'nodes').glob('*.md')).read_text()
            self.assertIn('## 核心洞察（研究判断）\nResearch judgement',body)
            self.assertIn('## 研究机会与验证问题\nVerification question',body)
    def test_fenced_body(self):
        self.assertEqual(plain_json('```json\n{"version":1}\n```'),{'version':1})
    def test_new_and_batch_repeat(self):
        p=next(n['id'] for n in ROWS if n['kind']=='domain' and '无线' in n['title'])
        n=record(title='synthetic zqxw experimental prototype',summary='zqxw calibration example',parent=p,event_key='synthetic-zqxw-20261222',source_url='https://example.org/synthetic')
        r=run(n,n)
        self.assertEqual([x['decision'] for x in r['results']],['accepted_candidate','skipped_duplicate'])
        self.assertEqual(len(r['accepted']),1)
        self.assertEqual(r['accepted'][0]['kind'],'evidence')
if __name__=='__main__':unittest.main(verbosity=2)
