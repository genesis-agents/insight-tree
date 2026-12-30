import sys as _sys, pathlib as _pl  # scripts/ is grouped into subfolders; make sibling groups importable
_sys.path[:0] = [str(_pl.Path(__file__).resolve().parents[1] / _d) for _d in ('core', 'guards', 'pipeline', 'tests')]
import json, tempfile, unittest
from copy import deepcopy
from pathlib import Path
from datetime import date
from trend_engine import build, LEGACY_DIRECTIONS, NUM

PROP = {'claim': 'Operators deliver managed dedicated optical networks to AI campuses', 'actors': ['Zayo'],
        'mechanism': 'Bundled fiber, optics and operations', 'horizon': '2027-12-31',
        'confirm': 'Another operator launches a comparable product', 'refute': 'No new operator or customer contract',
        'indicators': ['link-cap']}


def ev(i, parent, day, host, ents=(), metrics=()):
    return {'id': f'e-{i}', 'parent': parent, 'kind': 'evidence', 'status': '已核实', 'title': f'E{i}',
            'event_date': day, 'event_key': f'k{i}', 'source_url': f'https://{host}/{i}',
            'resolved_entities': [{'id': e} for e in ents], 'metrics': list(metrics)}


def tree(extra=()):
    rows = [{'id': 'root', 'parent': None, 'kind': 'root', 'title': 'R'},
            {'id': 'dom', 'parent': 'root', 'kind': 'domain', 'title': 'D'},
            {'id': 'o-dci', 'parent': 'dom', 'kind': 'trend', 'title': 'Scope label'},
            ev(1, 'o-dci', '2025-10-17', 'a.com', ['mofn', 'org-a']),
            ev(2, 'o-dci', '2026-05-14', 'b.com', ['mofn', 'org-b'], [{'label': 'Cap', 'value': '>7 Tbps', 'context': 'vendor'}]),
            ev(3, 'o-dci', '2026-12-04', 'c.com', ['mofn', 'org-c']),
            ev(4, 'dom', '2026-12-20', 'd.com')]
    return rows + list(extra)


class Engine(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.root = Path(self.tmp.name)
        (self.root / 'metrics' / 'observations').mkdir(parents=True); (self.root / 'trends' / 'candidates').mkdir(parents=True)
        ents = [{'id': 'mofn', 'name': 'MOFN', 'type': 'concept'}] + [{'id': f'org-{x}', 'name': x, 'type': 'organization'} for x in 'abc']
        (self.root / 'entities.json').write_text(json.dumps({'entities': ents}), encoding='utf-8')
        self.cat = {'version': 1, 'indicators': [{'id': 'link-cap', 'name': 'Link capacity', 'unit': 'Tb/s', 'definition': 'Single optical link design capacity',
                    'anchor': 'o-dci', 'comparability': 'Design vs lit capacity differ', 'watch': [{'name': 'x', 'url': 'https://x.org'}]}]}
        self.write('metrics/indicators.json', self.cat)

    def tearDown(self): self.tmp.cleanup()

    def write(self, rel, obj): (self.root / rel).write_text(json.dumps(obj, ensure_ascii=False), encoding='utf-8')

    def test_legacy_set_is_frozen_snapshot(self):
        self.assertIn('o-dci', LEGACY_DIRECTIONS); self.assertEqual(len(LEGACY_DIRECTIONS), 38)

    def test_clusters_surface_unpropositioned_signals(self):
        out = build(self.root, tree())
        kinds = {(c['kind'], c['id']): c for c in out['clusters']}
        self.assertEqual(kinds[('node', 'o-dci')]['state'], '待命题化')
        self.assertEqual(kinds[('entity', 'mofn')]['signals'], 3)
        self.assertEqual(kinds[('entity', 'mofn')]['organizations'], ['org-a', 'org-b', 'org-c'])

    def test_stale_cluster_needs_recent_signal(self):
        rows = tree(); rows[5]['event_date'] = '2026-01-01'  # latest cluster signal then predates as_of by >180 days
        self.assertFalse(build(self.root, rows)['clusters'])

    def test_new_trend_requires_human_approved_proposition(self):
        rows = tree([{'id': 'new-t', 'parent': 'o-dci', 'kind': 'trend', 'title': 'T'}])
        with self.assertRaises(ValueError): build(self.root, rows)
        rows[-1]['proposition'] = {k: v for k, v in PROP.items()}
        with self.assertRaises(ValueError): build(self.root, rows)
        rows[-1]['proposition']['approval'] = {'date': '2026-12-25', 'basis': 'human review'}
        rows.append(ev(9, 'new-t', '2026-12-21', 'e.com'))
        out = build(self.root, rows)
        self.assertEqual(out['propositions'][0]['evidence_ids'], ['e-9'])
        bad = deepcopy(rows); bad[-2]['proposition']['indicators'] = ['nope']
        with self.assertRaises(ValueError): build(self.root, bad)

    def test_candidate_marks_cluster_and_needs_independent_evidence(self):
        cand = {'version': 1, 'agent': 'a', 'created': '2026-12-25', 'parent': 'o-dci', 'cluster': {'kind': 'entity', 'id': 'mofn'},
                'proposition': PROP, 'evidence_ids': ['e-1', 'e-3'], 'rationale': 'Three operators ship the same delivery form'}
        self.write('trends/candidates/2026-12-25-mofn.json', cand)
        out = build(self.root, tree())
        self.assertEqual({c['id']: c['state'] for c in out['clusters']}['mofn'], '候选待批')
        cand['evidence_ids'] = ['e-1']
        self.write('trends/candidates/2026-12-25-mofn.json', cand)
        with self.assertRaises(ValueError): build(self.root, tree())

    def test_independent_review_then_adopt_and_link_without_moving_evidence(self):
        rows=tree(); by={n['id']:n for n in rows}
        ids=['e-1','e-2','e-3']; cp='trends/candidates/2026-12-25-mofn.json';rp='trends/reviews/2026-12-31-mofn.json'
        cand={'version':1,'agent':'proposal-agent','created':'2026-12-25','parent':'o-dci','cluster':{'kind':'entity','id':'mofn'},'proposition':PROP,'evidence_ids':ids,'rationale':'Three independent source events describe this mechanism'}
        self.write(cp,cand);(self.root/'trends'/'reviews').mkdir()
        review={'version':1,'reviewer':'trend-review-agent','review_date':'2026-12-31','base_sha':'a'*40,'candidate':cp,'decision':'Agent研究追踪','evidence_checks':[{'evidence_id':i,'source_url':by[i]['source_url'],'finding':'Real mechanism under study','boundary':'Only the reported source context'} for i in ids],
          'counter_evidence_ids':[],'counter_search':{'query':'Independent counter evidence','opened_urls':['https://example.org/counter'],'result':'No verified refutation in sample'},'alternative':'Market demand rather than technical advantage','boundary':'Reported use cases only','confirm_check':'Additional production use','refute_check':'No new deployment by horizon','reason':'Independent review qualifies testable claim'}
        self.write(rp,review)
        self.assertEqual(build(self.root,rows)['candidates'][0]['review_state'],'Agent研究追踪')
        rows.append({'id':'adopted-t','kind':'trend','parent':'o-dci','title':'New independent proposition','status':'待核实','related':ids,'proposition':{**PROP,'approval':{'date':'2026-12-31','basis':'Independent Agent approval','mode':'agent','review':rp}}})
        result=build(self.root,rows)
        self.assertEqual(result['candidates'][0]['review_state'],'已批准')
        self.assertEqual(set(result['propositions'][0]['evidence_ids']),set(ids))
        self.assertEqual(by['e-1']['parent'],'o-dci')
        bad=deepcopy(rows);bad[-1]['proposition']['approval']['review']='trends/reviews/absent.json'
        with self.assertRaises(ValueError):build(self.root,bad)

    def test_observation_value_must_be_stated_by_source_metric(self):
        obs = {'indicator': 'link-cap', 'evidence_id': 'e-2', 'metric_label': 'Cap', 'value': 7, 'subject': 'Op', 'basis': '厂商自报'}
        self.write('metrics/observations/2026-12-25-a.json', {'version': 1, 'agent': 'a', 'review_date': '2026-12-25', 'items': [obs]})
        ind = build(self.root, tree())['indicators'][0]
        self.assertEqual((ind['coverage']['state'], ind['observations'][0]['date']), ('单时点', '2026-05-14'))
        self.write('metrics/observations/2026-12-25-a.json', {'version': 1, 'agent': 'a', 'review_date': '2026-12-25', 'items': [{**obs, 'value': 7.0}]})
        self.assertEqual(build(self.root, tree())['indicators'][0]['coverage']['state'], '单时点')
        for bad in ({'value': 8}, {'metric_label': 'Other'}, {'evidence_id': 'e-1'}, {'basis': 'guess'}):
            self.write('metrics/observations/2026-12-25-a.json', {'version': 1, 'agent': 'a', 'review_date': '2026-12-25', 'items': [{**obs, **bad}]})
            with self.assertRaises(ValueError): build(self.root, tree())

    def test_leaf_metric_binding_lands_on_indicator_and_queue_rotates(self):
        rows = tree()
        e2 = next(r for r in rows if r['id'] == 'e-2')
        m = dict(e2['metrics'][0])
        e2['metrics'].append({**m, 'label': 'Cap2', 'indicator': 'link-cap', 'number': float(NUM.findall(m['value'])[0]),
                              'basis': '厂商自报', 'subject': 'Op', 'as_of': '2026-04-30'})
        out = build(self.root, rows)
        ind = out['indicators'][0]
        self.assertEqual([(o['date'], o['file']) for o in ind['observations']], [('2026-04-30', 'leaf')])
        self.assertEqual(out['indicator_queue'][0]['state'], '单时点')
        bad = deepcopy(rows); bad_m = next(r for r in bad if r['id'] == 'e-2')['metrics'][-1]; bad_m['number'] = 999
        with self.assertRaises(ValueError): build(self.root, bad)
        bad = deepcopy(rows); next(r for r in bad if r['id'] == 'e-2')['metrics'][-1].pop('basis')
        with self.assertRaises(ValueError): build(self.root, bad)

    def test_queue_puts_least_recently_checked_first(self):
        from trend_engine import indicator_queue
        view = [{'id': x, 'name': x, 'watch': [], 'cadence': '季度', 'coverage': {'state': '未覆盖', 'last': None}} for x in ('a', 'b')]
        q = indicator_queue(view, date(2026, 12, 27), {'a': {'date': '2026-12-26', 'outcome': '无新数值'}})
        self.assertEqual([x['id'] for x in q], ['b', 'a'])
        view = [{'id': 'c', 'name': 'c', 'watch': [], 'cadence': '季度', 'coverage': {'state': '时间序列', 'last': '2026-01-01'}}]
        self.assertIn('超过季度更新周期', indicator_queue(view, date(2026, 12, 27))[0]['reason'])


    def test_expectation_queue_feeds_daily_market_checks(self):
        rows = tree([{'id': 'new-t', 'parent': 'o-dci', 'kind': 'trend', 'title': 'T',
                      'proposition': {**PROP, 'approval': {'date': '2026-12-25', 'basis': 'human review'}}},
                     ev(9, 'new-t', '2026-12-21', 'e.com')])
        (self.root / 'synthesis' / 'stages').mkdir(parents=True)
        old = {'evidence_ids': ['e-1'], 'curve': '市场预期', 'phase': '期望升温'}
        rep = {'cadence': 'weekly', 'review_date': '2026-12-28',
               'key_trends': [{'title': 'placed', 'priority': '高', 'stages': [{**old, 'evidence_ids': ['e-3']}]},
                              {'title': 'stale', 'priority': '中', 'stages': [old]}],
               'major_topics': [{'title': 'gap', 'priority': '中', 'hype_gap': 'look for orders'}],
               'clues': [{'title': 'low', 'priority': '低'}, {'title': 'addendum', 'priority': '高'}]}
        self.write('synthesis/weekly-2026-12-27.json', rep)
        self.write('synthesis/weekly-2026-12-20.json', {**rep, 'review_date': '2026-12-21', 'key_trends': [], 'clues': [], 'major_topics': [{'title': 'superseded'}]})
        self.write('synthesis/stages/weekly-2026-12-27.hype.json', {'items': [{'section': 'clues', 'index': 1, 'stage': {**old, 'evidence_ids': ['e-3']}}]})
        q = {x['id']: x for x in build(self.root, rows)['expectation_queue']}
        self.assertEqual(set(q), {'prop:new-t', 'stale:weekly-2026-12-27:key_trends:1', 'gap:weekly-2026-12-27:major_topics:0'})
        self.assertEqual(q['gap:weekly-2026-12-27:major_topics:0']['look_for'], 'look for orders')
        (self.root / 'discovery' / 'runs').mkdir(parents=True)
        self.write('discovery/runs/2026-12-28-x.json', {'date': '2026-12-28', 'expectation_checks': [{'item': 'gap:weekly-2026-12-27:major_topics:0', 'outcome': '无新事实'}]})
        order = [x['id'] for x in build(self.root, rows)['expectation_queue']]
        self.assertEqual(order[-1], 'gap:weekly-2026-12-27:major_topics:0')
        self.assertEqual(order[0], 'stale:weekly-2026-12-27:key_trends:1')


if __name__ == '__main__':
    unittest.main()
