import sys as _sys, pathlib as _pl  # scripts/ is grouped into subfolders; make sibling groups importable
_sys.path[:0] = [str(_pl.Path(__file__).resolve().parents[1] / _d) for _d in ('core', 'guards', 'pipeline', 'tests')]
#!/usr/bin/env python3
import copy
import unittest
from dedup import resolve
from entity_review import review, near_ids

BASE='1'*40
E={'schema_version':1,'entities':[{'id':'org-example','name':'Example University','type':'organization','aliases':['Example University','EXU']}]}
N={'id':'e-test','kind':'evidence','status':'已核实','event_date':'2026-12-01','source_url':'https://example.org/paper','title':'Example University North with Ocean Lab','summary':'EXU and Ocean Lab measured a link','tags':['Ocean Lab']}
def record(name='Ocean Lab',**kw):
    return {'name':name,'type':'organization','aliases':[],'supports':[{'node_id':'e-test','mention':name,'source_url':N['source_url']}],
            'checked_date':'2026-12-23','verification':'Original public paper identifies the organization explicitly as an affiliation.','distinct_from':{},**kw}
def run(*records):
    return review({'version':1,'agent':'test','kind':'entity_review','records':list(records)},E,[N],BASE,1)
class EntityTests(unittest.TestCase):
    def test_accept_and_anchor(self):
        d,r=run(record())
        self.assertEqual(r['accepted_count'],1)
        self.assertEqual(d['entities'][0],E['entities'][0])
        self.assertIn(d['entities'][-1]['id'],[v['id'] for v in resolve(N,d['entities'])[0]])
    def test_existing(self):
        d,r=run(record('Example University'))
        self.assertEqual(r['results'][0]['decision'],'skipped_existing')
        self.assertEqual(d,E)
    def test_alias_collision(self):
        _,r=run(record(aliases=['EXU']))
        self.assertEqual(r['results'][0]['decision'],'held_identity')
    def test_near_held_then_reviewed(self):
        n='Example University North'
        self.assertIn('org-example',near_ids(n,[],E['entities']))
        _,r=run(record(n));self.assertEqual(r['results'][0]['decision'],'held_semantic')
        _,r=run(record(n,distinct_from={'org-example':'North is a separate named campus with a different affiliation.'}))
        self.assertEqual(r['accepted_count'],1)
    def test_unknown_mention(self):
        with self.assertRaises(ValueError):run(record('Imaginary Laboratory'))
    def test_wrong_source(self):
        r=record();r['supports'][0]['source_url']='https://example.org/other'
        with self.assertRaises(ValueError):run(r)
    def test_person_rejected(self):
        with self.assertRaises(ValueError):run(record(type='person'))
    def test_duplicate_in_batch(self):
        _,r=run(record(),record());self.assertEqual(r['accepted_count'],1)
        self.assertEqual(r['results'][1]['decision'],'skipped_existing')
    def test_short_alias_not_global(self):
        d,r=run(record(aliases=['OLab']))
        self.assertNotIn(d['entities'][-1]['id'],[v['id'] for v in resolve({'id':'other','title':'OLab'},d['entities'])[0]])
    def test_missing_fields(self):
        r=record();r['path']='nodes/invalid.md'
        with self.assertRaises(ValueError):run(r)
if __name__=='__main__':unittest.main(verbosity=2)
