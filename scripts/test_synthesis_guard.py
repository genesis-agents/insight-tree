import unittest
from copy import deepcopy
from datetime import date
from synthesis_guard import validate, changed_paths, snapshot_stats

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
class SynthesisTests(unittest.TestCase):
    def test_valid(self):self.assertEqual(validate(R,REPORT,'base',PATH),1)
    def test_bad_scope(self):
        self.assertEqual(changed_paths([('A',PATH),('M','tree.html')]),PATH)
        with self.assertRaises(ValueError):changed_paths([('A',PATH),('M','tree.html'),('M','nodes/a.md')])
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
        p=deepcopy(REPORT);p['major_topics']=[{**ITEM,'title':'Major','evidence_ids':['e-1','e-2','e-3']}]
        self.assertEqual(validate(R,p,'base',PATH),2)
        r=deepcopy(R);r['nodes'][-1]['parent']='a'
        with self.assertRaises(ValueError):validate(r,p,'base',PATH)
    def test_counter_conflict(self):
        p=deepcopy(REPORT);p['key_trends'][0]['counter_evidence_ids']=['e-1']
        with self.assertRaises(ValueError):validate(R,p,'base',PATH)
    def test_bad_period(self):
        p=deepcopy(REPORT);p['period_start']='2026-12-20'
        with self.assertRaises(ValueError):validate(R,p,'base',PATH)
    def test_empty_allowed(self):
        p=deepcopy(REPORT);p['key_trends']=[]
        self.assertEqual(validate(R,p,'base',PATH),0)
if __name__=='__main__':unittest.main(verbosity=2)
