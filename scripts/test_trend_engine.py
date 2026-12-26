import json, tempfile, unittest
from copy import deepcopy
from pathlib import Path
from trend_engine import build, LEGACY_DIRECTIONS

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


if __name__ == '__main__':
    unittest.main()
