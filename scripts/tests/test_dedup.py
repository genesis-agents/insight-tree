#!/usr/bin/env python3
"""Regression tests for identity, multilingual candidate retrieval, entity context, batch audit."""
import sys as _sys, pathlib as _pl  # scripts/ is grouped into subfolders; make sibling groups importable
_sys.path[:0] = [str(_pl.Path(__file__).resolve().parents[1] / _d) for _d in ('core', 'guards', 'pipeline', 'tests')]
from pathlib import Path
import json,unittest
from dedup import audit,compare,resolve,normurl,canonical_source
ROOT=Path(__file__).resolve().parents[2]
R=json.loads((ROOT/'registry.json').read_text(encoding='utf-8'))['nodes']
E=json.loads((ROOT/'entities.json').read_text(encoding='utf-8'))['entities']
BY={n['id']:n for n in R}
def q(**kwargs):
 return dict(id='synthetic-test',kind='evidence',title='Synthetic regression case',summary='',tags=[],parent='n-kv2',source_key='',source_url='',event_key='',event_date='',**{})|kwargs
class DedupTest(unittest.TestCase):
 def test_current_audit(self):self.assertEqual(audit(R,E),[])
 def test_tracking_and_url_case(self):
  self.assertEqual(normurl('http://www.Example.org/Paper?utm_source=x&v=2#section'),'https://example.org/Paper?v=2')
  self.assertNotEqual(normurl('https://example.org/Paper'),normurl('https://example.org/paper'))
 def test_exact_url(self):
  old=BY['e-n-dynamo-disaggregation'];x=q(title='Different title',source_key='url:'+old['source_url']+'?utm_source=copy',source_url=old['source_url']+'?utm_campaign=x')
  o=compare(x,R,E);self.assertTrue(any(a['id']==old['id'] and a['action']=='skip_duplicate_source' for a in o['identity_matches']))
 def test_exact_event_different_url(self):
  old=BY['e-n-uec-11-20261012'];x=q(title='Another report about the release',source_url='https://example.org/uec-copy',event_key=old['event_key'])
  o=compare(x,R,E);self.assertTrue(any(a['id']==old['id'] and a['action']=='attach_or_skip_same_event' for a in o['identity_matches']))
 def test_paraphrase_candidate(self):
  x=q(title='llm-d introduces tiered key value cache on Google TPU',summary='HBM, host memory and shared POSIX storage for prefix cache',tags=['TPU','KV Cache'],event_date='2026-12-22',source_url='https://example.org/new-article')
  o=compare(x,R,E);self.assertEqual(o['decision'],'semantic_review_required');self.assertIn('e-n-kv-llmd-tpu-20261222',[a['id'] for a in o['semantic_candidates']])
 def test_distinct_event_not_hard_duplicate(self):
  x=q(title='New NVIDIA CPO lab demonstration',summary='Separate optical link experiment on a different date',parent='o-cpo',tags=['CPO'],source_url='https://example.org/distinct',event_date='2026-12-29',event_key='distinct-cpo-event')
  o=compare(x,R,E);self.assertEqual(o['identity_matches'],[])
 def test_entity_ambiguity(self):
  hits,issues=resolve(q(title='Dynamo numerical engine',summary='A simulation of fluid mechanics',parent='o-physics'),E)
  self.assertNotIn('project-nvidia-dynamo',[i['id'] for i in hits]);self.assertIn('project-nvidia-dynamo',[i['id'] for i in issues])
  hits,issues=resolve(q(title='Dynamo inference NIXL',summary='NVIDIA KV Cache transfer'),E)
  self.assertIn('project-nvidia-dynamo',[i['id'] for i in hits])
 def test_uniq_source_and_event_audit(self):
  orig=BY['e-n-dynamo-disaggregation']
  dup=q(id='synthetic-dup',source_url=orig['source_url']+'?utm_source=x',event_key=orig['event_key'])
  errors=audit(R+[dup],E)
  self.assertIn('duplicate_source',[a['type'] for a in errors]);self.assertIn('duplicate_event_key',[a['type'] for a in errors])
 def test_doi(self):self.assertEqual(canonical_source('doi:HTTPS://doi.org/10.1000/ABC'),'doi:10.1000/abc')
from test_ontology import OntologyTest
from test_ui_scaling import UIScalingTest
from test_research import ResearchTest
from test_indexed_ontology import IndexedOntologyTest
if __name__=='__main__':unittest.main(verbosity=2)
