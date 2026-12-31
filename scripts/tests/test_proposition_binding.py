import sys as _sys, pathlib as _pl
_sys.path[:0] = [str(_pl.Path(__file__).resolve().parents[1] / _d) for _d in ('core', 'guards', 'pipeline', 'tests')]
import json, tempfile, unittest
from datetime import date
from pathlib import Path
from proposition_binding import scope, relevant, check_review, collect
from intake import proposition_issue

ENTS = [{'id': 'org-acme', 'name': 'Acme Networks', 'type': 'organization', 'aliases': ['Acme Networks', 'Acme']},
        {'id': 'tech-ualink', 'name': 'UALink', 'type': 'concept', 'aliases': ['UALink']}]
PROP = {'claim': '至 2027-12-31 没有厂商量产专用 UALink 交换芯片并点名客户。', 'actors': ['Acme Networks'],
        'mechanism': '客户选择以太网承载纵向扩展语义。', 'horizon': '2027-12-31', 'confirm': '期限内无量产公告并有两家以太网交换出货。',
        'refute': '期限内一家厂商公告专用 UALink 交换量产。', 'indicators': [],
        'approval': {'date': '2026-12-25', 'basis': 'maintainer approved'}}


def leaf(i, parent, title, ents=(), day='2026-12-20', **extra):
    return {'id': i, 'kind': 'evidence', 'status': '已核实', 'event_key': 'k-' + i, 'parent': parent, 'title': title,
            'summary': title, 'tags': [], 'entities': list(ents), 'event_date': day, 'checked_date': day,
            'source_url': 'https://' + i + '.example.com/', **extra}


ROWS = [{'id': 'root', 'kind': 'root', 'parent': None, 'title': 'r'},
        {'id': 'net', 'kind': 'domain', 'parent': 'root', 'title': 'net'},
        {'id': 'scaleup', 'kind': 'branch', 'parent': 'net', 'title': 'scale-up'},
        {'id': 'other', 'kind': 'branch', 'parent': 'net', 'title': 'other'},
        {'id': 'p-eth', 'kind': 'trend', 'parent': 'scaleup', 'title': '纵向扩展以以太网为主', 'proposition': PROP},
        leaf('e-under', 'p-eth', '已挂在命题下的证据'),
        leaf('e-branch', 'scaleup', '同一分支下的新证据'),
        leaf('e-entity', 'other', 'Acme Networks 发布交换芯片', ['org-acme']),
        leaf('e-far', 'other', '无关证据')]
BY = {n['id']: n for n in ROWS}


class Binding(unittest.TestCase):
    def test_relevance_is_branch_or_specific_entity(self):
        sc = scope(ROWS, ENTS)
        self.assertEqual(set(sc), {'p-eth'})
        self.assertEqual(relevant(BY['e-branch'], BY, sc), ['p-eth'])
        self.assertEqual(relevant(BY['e-entity'], BY, sc), ['p-eth'])
        self.assertEqual(relevant(BY['e-far'], BY, sc), [])
        self.assertEqual(relevant(BY['e-under'], BY, sc), [], 'a leaf under the proposition already counts')

    def test_review_contract(self):
        ok = [{'id': 'p-eth', 'stance': '反证', 'rationale': '原文称量产的是 PCIe fabric 交换，而非以太网。'}]
        self.assertEqual(check_review(ok, {'p-eth'}, 'x')['p-eth']['stance'], '反证')
        for bad in ([{'id': 'p-eth', 'stance': '部分', 'rationale': ok[0]['rationale']}],
                    [{'id': 'p-eth', 'stance': '支持', 'rationale': '短'}],
                    [{'id': 'p-x', 'stance': '支持', 'rationale': ok[0]['rationale']}],
                    ok + ok):
            with self.assertRaises(ValueError):
                check_review(bad, {'p-eth'}, 'x')

    def test_intake_holds_until_every_relevant_proposition_has_a_stance(self):
        sc = scope(ROWS, ENTS)
        n = dict(leaf('e-new', 'scaleup', '新证据'))
        self.assertIn('p-eth', proposition_issue(n, BY, sc, set(), relevant, check_review))
        n['proposition_review'] = [{'id': 'p-eth', 'stance': '无关', 'rationale': '本条只涉及横向扩展网卡，不涉及纵向扩展交换。'}]
        self.assertIsNone(proposition_issue(n, BY, sc, set(), relevant, check_review))
        far = dict(leaf('e-new2', 'other', '无关证据'))
        self.assertIsNone(proposition_issue(far, BY, sc, set(), relevant, check_review))

    def test_collect_counts_support_and_counter_and_queues_the_rest(self):
        rows = [dict(n) for n in ROWS]
        rows[7]['proposition_review'] = [{'id': 'p-eth', 'stance': '支持', 'rationale': '原文称其新交换芯片面向以太网纵向扩展。'}]
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d) / 'trends' / 'bindings'
            folder.mkdir(parents=True)
            (folder / '2026-12-31-p-eth.json').write_text(json.dumps({'version': 1, 'agent': 'trend', 'review_date': '2026-12-31',
                'base_sha': 'a' * 40, 'items': [{'evidence_id': 'e-branch', 'id': 'p-eth', 'stance': '反证',
                'rationale': '原文称量产的是 PCIe fabric 交换，而非以太网。'}]}), encoding='utf-8')
            stances, queue = collect(d, rows, ENTS, date(2026, 12, 31))
            self.assertEqual([x['evidence_id'] for x in stances['p-eth']['支持']], ['e-entity'])
            self.assertEqual([x['evidence_id'] for x in stances['p-eth']['反证']], ['e-branch'])
            self.assertEqual(queue, [])
            (folder / '2026-12-31-dup.json').write_text(json.dumps({'version': 1, 'agent': 'trend', 'review_date': '2026-12-31',
                'base_sha': 'a' * 40, 'items': [{'evidence_id': 'e-branch', 'id': 'p-eth', 'stance': '支持',
                'rationale': '重复判断同一证据与同一命题，应被拒绝。'}]}), encoding='utf-8')
            with self.assertRaises(ValueError):
                collect(d, rows, ENTS, date(2026, 12, 31))
        with tempfile.TemporaryDirectory() as d:
            _, queue = collect(d, ROWS, ENTS, date(2026, 12, 31))
            self.assertEqual([(q['evidence_id'], q['id']) for q in queue], [('e-branch', 'p-eth'), ('e-entity', 'p-eth')])


if __name__ == '__main__':
    unittest.main()
