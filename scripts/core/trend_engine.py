#!/usr/bin/env python3
"""Systematic trend pipeline (TRENDS.md).

signals (verified evidence + mapped indicator observations)
  -> signal clusters   (deterministic, structural; review prompts, never facts)
  -> candidate propositions (append-only trends/candidates/*.json)
  -> approved propositions (trend nodes carrying the `proposition` contract)
  -> tracking (evidence, indicators, horizon) -> verdict (independently reviewed).

Everything here is derived from the repository and recomputed by rebuild.py.
Clusters are produced from tree position and canonical entity resolution; they
only say "these verified signals should be reviewed together" and must never be
published as relations, trends or facts.
"""
import sys as _sys, pathlib as _pl  # scripts/ is grouped into subfolders; make sibling groups importable
_sys.path[:0] = [str(_pl.Path(__file__).resolve().parents[1] / _d) for _d in ('core', 'guards', 'pipeline', 'tests')]
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urlparse
import json, re
from signal_review import groups as review_groups, validate_analysis, member_current

# Research directions that predate the proposition contract. They may stay as
# scope labels but are shown as "待命题化"; any trend node not listed here must
# carry an approved proposition.
LEGACY_DIRECTIONS = frozenset('''
n-autonomy n-bus n-data n-kv1 n-kv2 n-kv3 n-kv4 n-kv5 n-protocol n-scaleout n-scaleup n-test n-wa n-world
o-auto o-cl o-dci o-coherent o-cpo o-dmb o-fst o-hcf o-inverse o-microled o-ocs o-physics o-sip
w-ai-ran w-spectrum w-core w-design w-edge w-lowpower w-mimo w-test w-token w-waveform w-world
'''.split())
PROP_FIELDS = {'claim', 'actors', 'mechanism', 'horizon', 'confirm', 'refute', 'indicators', 'approval'}
CAND_FIELDS = {'version', 'agent', 'created', 'parent', 'cluster', 'proposition', 'evidence_ids', 'rationale'}
VERDICTS = {'成立', '推翻', '延期', '部分成立'}
BASIS = {'标准规定', '厂商规格', '厂商自报', '厂商宣布计划', '独立实测', '监管文件', '财报披露', '论文自报'}
CLUSTER_DAYS, RECENT_DAYS, MIN_SIGNALS = 730, 180, 3
# A market-expectation position older than this needs a fresh look for exits, delays, deals, rules or results.
STALE_DAYS = 120
NUM = re.compile(r'\d+(?:\.\d+)?')
# How often a new value is normally published. An indicator is due for collection when it has
# no value, only one date, or its newest value is older than this many days.
CADENCE = {'季度': 100, '代际': 450, '发布': 90, '标准周期': 540, '年度': 400, '事件': 180}
BIND = {'indicator', 'number', 'basis', 'subject'}


def stated(value, number):
    return float(number) in [float(x) for x in NUM.findall(value.replace(',', '').replace('，', ''))]


def metric_binding(m, indicator_ids, where):
    """A leaf metric may name the indicator it measures; then the value lands on that indicator
    automatically once the leaf is merged. The number must appear literally in the metric text."""
    extra = set(m) - {'label', 'value', 'context'}
    if not extra:
        return None
    require(extra in (BIND, BIND | {'as_of'}), where + ': metric binding needs indicator, number, basis, subject (as_of optional)')
    require(m['indicator'] in indicator_ids, where + ': unknown indicator ' + str(m['indicator']))
    require(isinstance(m['number'], (int, float)) and not isinstance(m['number'], bool), where + ': number must be numeric')
    require(stated(m['value'], m['number']), where + f': number {m["number"]:g} not stated in metric "{m["value"]}"')
    require(m['basis'] in BASIS, where + ': basis must be one of ' + '/'.join(sorted(BASIS)))
    text(m['subject'], where + ' subject', 2)
    if 'as_of' in m:
        iso(m['as_of'], where + ' as_of')
    return m


def require(ok, message):
    if not ok:
        raise ValueError(message)


def iso(value, label):
    require(isinstance(value, str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}', value), label + ' must be YYYY-MM-DD')
    return date.fromisoformat(value)


def text(value, label, minimum=8):
    require(isinstance(value, str) and len(value.strip()) >= minimum, label + f' needs at least {minimum} characters')


def host(url):
    return (urlparse(url).hostname or '').removeprefix('www.')


def verified(n):
    return n['kind'] == 'evidence' and n.get('status') == '已核实' and len(n.get('event_date') or '') == 10


def load_json_dir(root, rel):
    d = root / rel
    return [(str(p.relative_to(root)).replace('\\', '/'), json.loads(p.read_text(encoding='utf-8')))
            for p in sorted(d.glob('*.json'))] if d.is_dir() else []


# ---------------------------------------------------------------- indicators
def load_indicators(root, by):
    path = root / 'metrics' / 'indicators.json'
    if not path.exists():
        return [], []
    cat = json.loads(path.read_text(encoding='utf-8'))
    require(cat.get('version') == 1 and isinstance(cat.get('indicators'), list), 'metrics/indicators.json: invalid catalog')
    seen = set()
    for i in cat['indicators']:
        base = {'id', 'name', 'unit', 'definition', 'anchor', 'comparability', 'watch'}
        require(base <= set(i) <= base | {'cadence', 'collect'}, 'indicator fields mismatch: ' + str(i.get('id')))
        require(i.get('cadence', '事件') in CADENCE, 'indicator cadence must be one of ' + '/'.join(CADENCE) + ': ' + i['id'])
        if 'collect' in i:
            text(i['collect'], 'indicator collect', 8)
        require(re.fullmatch(r'[a-z0-9][a-z0-9-]{2,63}', i['id']) and i['id'] not in seen, 'invalid/duplicate indicator id ' + str(i['id']))
        seen.add(i['id'])
        text(i['name'], 'indicator name', 4); text(i['definition'], 'indicator definition', 12); text(i['comparability'], 'indicator comparability', 8)
        require(isinstance(i['unit'], str) and i['unit'].strip(), 'indicator unit')
        require(i['anchor'] in by and by[i['anchor']]['kind'] in {'domain', 'branch', 'trend'}, 'indicator anchor must be an existing domain/branch/trend: ' + i['id'])
        require(isinstance(i['watch'], list) and i['watch'] and all(set(w) == {'name', 'url'} and w['url'].startswith('https://') for w in i['watch']), 'indicator watch sources must be public HTTPS: ' + i['id'])
    obs, keys = [], set()
    for path, f in load_json_dir(root, 'metrics/observations'):
        require(re.fullmatch(r'metrics/observations/\d{4}-\d{2}-\d{2}-[a-z0-9-]+\.json', path), 'bad observation file name ' + path)
        require(set(f) == {'version', 'agent', 'review_date', 'items'} and f['version'] == 1 and isinstance(f['items'], list) and f['items'], 'bad observation file ' + path)
        iso(f['review_date'], path + ' review_date')
        for o in f['items']:
            require(set(o) == {'indicator', 'evidence_id', 'metric_label', 'value', 'subject', 'basis'}, path + ': observation fields mismatch')
            require(o['indicator'] in seen, path + ': unknown indicator ' + str(o['indicator']))
            e = by.get(o['evidence_id'])
            require(e is not None and verified(e), path + ': observation must cite a verified, exactly dated leaf ' + str(o['evidence_id']))
            m = next((m for m in e.get('metrics', []) if m['label'] == o['metric_label']), None)
            require(m is not None, path + ': metric label not on evidence ' + o['evidence_id'])
            require(isinstance(o['value'], (int, float)) and not isinstance(o['value'], bool), path + ': value must be numeric')
            require(stated(m['value'], o['value']), path + f': value {o["value"]:g} not stated in metric "{m["value"]}"')
            require(o['basis'] in BASIS, path + ': basis must be one of ' + '/'.join(sorted(BASIS)))
            text(o['subject'], path + ' subject', 2)
            k = (o['indicator'], o['evidence_id'], o['subject'])
            require(k not in keys, path + ': duplicate observation ' + str(k))
            keys.add(k)
            obs.append({**o, 'date': e['event_date'], 'file': path, 'context': m['context']})
    for e in sorted((n for n in by.values() if verified(n)), key=lambda n: n['id']):
        for m in e.get('metrics', []):
            b = metric_binding(m, seen, 'Evidence ' + e['id'] + ' metric ' + m['label'])
            if not b:
                continue
            k = (b['indicator'], e['id'], b['subject'])
            if k in keys:
                continue
            keys.add(k)
            obs.append({'indicator': b['indicator'], 'evidence_id': e['id'], 'metric_label': m['label'], 'value': b['number'],
                        'subject': b['subject'], 'basis': b['basis'], 'date': b.get('as_of', e['event_date']), 'file': 'leaf', 'context': m['context']})
    return cat['indicators'], obs


def indicator_checks(root):
    """Latest recorded collection attempt per indicator, from immutable discovery runs."""
    last = {}
    for _, r in load_json_dir(root, 'discovery/runs'):
        for c in r.get('indicator_checks') or []:
            k = c.get('indicator')
            if isinstance(k, str) and (k not in last or r.get('date', '') >= last[k]['date']):
                last[k] = {'date': r.get('date', ''), 'outcome': c.get('outcome', '')}
    return last


def expectation_checks(root):
    """Latest recorded market-fact check per expectation item, from immutable discovery runs."""
    last = {}
    for _, r in load_json_dir(root, 'discovery/runs'):
        for c in r.get('expectation_checks') or []:
            k = c.get('item')
            if isinstance(k, str) and (k not in last or r.get('date', '') >= last[k]['date']):
                last[k] = {'date': r.get('date', ''), 'outcome': c.get('outcome', '')}
    return last


REPORT_FILE = re.compile(r'(baseline|weekly|monthly|quarterly|yearly)-\d{4}-\d{2}-\d{2}(?:-r\d{3,})?\.json')
REPORT_SECTIONS = ('key_trends', 'major_topics', 'clues')


def expectation_queue(root, by, props, asof, checks=None):
    """Market-fact tasks for the daily agents, so expectation positions grow from the daily loop
    instead of a one-off manual sweep:
      - every approved, open proposition: look for facts meeting its confirm/refute criteria;
      - each non-low item of the newest report of each cadence with no market-expectation position yet
        (neither in the report nor in its hype addendum); its hype_gap text says what to look for;
      - each placed item whose position rests only on evidence older than STALE_DAYS.
    Items checked longest ago come first, so nothing starves."""
    checks = checks or {}
    out = []
    for p in props:
        if p.get('verdict'):
            continue
        out.append({'id': 'prop:' + p['id'], 'kind': '命题检验', 'title': p['title'], 'node': p['id'],
                    'reason': '核查是否出现满足成立或推翻判据的新公开事实（期限 ' + p['horizon'] + '）',
                    'look_for': '成立：' + p['confirm'] + ' 推翻：' + p['refute']})
    reports = [(rel, r) for rel, r in load_json_dir(root, 'synthesis') if REPORT_FILE.fullmatch(rel.split('/')[-1])]
    latest = {}
    for rel, r in reports:  # the newest report of each cadence; older ones are superseded
        k = r.get('cadence', rel.split('/')[-1].split('-')[0])
        if k not in latest or (r.get('period_end',''), r.get('revision',{}).get('number',1), r.get('review_date','')) > (latest[k][1].get('period_end',''), latest[k][1].get('revision',{}).get('number',1), latest[k][1].get('review_date','')):
            latest[k] = (rel, r)
    for rel, r in sorted(latest.values()):
        stem = rel.split('/')[-1][:-5]
        placed = {}
        hp = root / 'synthesis' / 'stages' / (stem + '.hype.json')
        if hp.exists():
            placed = {(x['section'], x['index']): x['stage'] for x in json.loads(hp.read_text(encoding='utf-8')).get('items', [])}
        for sec in REPORT_SECTIONS:
            for i, it in enumerate(r.get(sec) or []):
                if it.get('priority') == '低' and not it.get('hype_gap'):
                    continue
                title = it.get('short') or it.get('title', '')
                st = placed.get((sec, i)) or next((x for x in it.get('stages') or [] if x.get('curve') == '市场预期'), None)
                if not st:
                    out.append({'id': f'gap:{stem}:{sec}:{i}', 'kind': '期望定位缺口', 'title': title, 'node': None,
                                'reason': stem + ' 中这一项还没有可放上期望曲线的公开事实',
                                'look_for': it.get('hype_gap') or '能说明期望升降的公开市场事实：订单、商用或规模部署、融资与并购、推迟、退出、监管决定、财报披露'})
                    continue
                ds = [by[e]['event_date'] for e in st.get('evidence_ids', []) if e in by and by[e].get('event_date')]
                age = (asof - date.fromisoformat(max(ds))).days if ds else None
                if age is None or age > STALE_DAYS:
                    out.append({'id': f'stale:{stem}:{sec}:{i}', 'kind': '期望依据过旧', 'title': title, 'node': None,
                                'reason': f'当前定位“{st.get("phase", "")}”的依据最新距今 {age} 天' if age is not None else '当前定位没有带日期的依据',
                                'look_for': '退出、推迟、并购、监管、财报等能说明期望升降的新公开事实'})
    for x in out:
        ck = checks.get(x['id'], {})
        x['last_checked'] = ck.get('date'); x['last_outcome'] = ck.get('outcome')
    kind = {'期望定位缺口': 0, '期望依据过旧': 1, '命题检验': 2}
    return sorted(out, key=lambda x: (x['last_checked'] or '', kind[x['kind']], x['id']))


def indicator_queue(view, asof, checks=None):
    """Collection tasks for the daily agents: what is missing or stale, and where to look.
    Within a state, indicators checked longest ago come first, so no item starves."""
    checks = checks or {}
    rank = {'未覆盖': 0, '单时点': 1, '时间序列': 2}
    out = []
    for i in view:
        c, cad = i['coverage'], i.get('cadence', '事件')
        due = CADENCE[cad]
        age = (asof - date.fromisoformat(c['last'])).days if c['last'] else None
        if c['state'] == '未覆盖':
            why = '还没有任何数值'
        elif c['state'] == '单时点':
            why = '只有一个时点，需要补上一代/上一期或等下一期'
        elif age is not None and age > due:
            why = f'最新数值距今 {age} 天，超过{cad}更新周期（{due} 天）'
        else:
            continue
        ck = checks.get(i['id'], {})
        out.append({'id': i['id'], 'name': i['name'], 'state': c['state'], 'cadence': cad, 'last': c['last'], 'age_days': age,
                    'reason': why, 'collect': i.get('collect', ''), 'watch': i['watch'],
                    'last_checked': ck.get('date'), 'last_outcome': ck.get('outcome')})
    return sorted(out, key=lambda x: (rank[x['state']], x['last_checked'] or '', -(x['age_days'] or 0), x['id']))


def indicator_view(indicators, obs):
    out = []
    for i in indicators:
        pts = sorted((o for o in obs if o['indicator'] == i['id']), key=lambda o: (o['date'], o['value']))
        subjects = sorted({o['subject'] for o in pts})
        days = len({o['date'] for o in pts})
        out.append({**i, 'observations': pts, 'coverage': {
            'points': len(pts), 'subjects': len(subjects), 'dates': days,
            'first': pts[0]['date'] if pts else None, 'last': pts[-1]['date'] if pts else None,
            # A series needs observations at two or more distinct dates; several values on one day are a snapshot.
            'state': '未覆盖' if not pts else ('单时点' if days == 1 else '时间序列')}})
    return out


# -------------------------------------------------------------- propositions
def validate_proposition(n, by, indicator_ids):
    p = n.get('proposition')
    pre = 'Proposition ' + n['id'] + ': '
    require(isinstance(p, dict) and set(p) == PROP_FIELDS, pre + 'fields must be ' + ','.join(sorted(PROP_FIELDS)))
    text(p['claim'], pre + 'claim', 20); text(p['mechanism'], pre + 'mechanism', 12)
    text(p['confirm'], pre + 'confirm', 12); text(p['refute'], pre + 'refute', 12)
    require(isinstance(p['actors'], list) and p['actors'] and all(isinstance(a, str) and a.strip() for a in p['actors']), pre + 'actors must name concrete actors')
    iso(p['horizon'], pre + 'horizon')
    require(isinstance(p['indicators'], list) and all(i in indicator_ids for i in p['indicators']), pre + 'unknown indicator')
    a = p['approval']
    require(isinstance(a, dict) and set(a) in ({'date', 'basis'}, {'date','basis','mode','review'}) and a['basis'].strip(), pre + 'approval must record traceable date/basis')
    iso(a['date'], pre + 'approval date')
    if 'mode' in a: require(a['mode']=='agent' and isinstance(a['review'],str), pre + 'Agent approval requires an exact review artifact')
    v = n.get('verdict')
    if v is not None:
        require(isinstance(v, dict) and set(v) == {'result', 'date', 'basis', 'evidence_ids'} and v['result'] in VERDICTS, pre + 'invalid verdict')
        iso(v['date'], pre + 'verdict date'); text(v['basis'], pre + 'verdict basis', 12)
        require(all(verified(by.get(i, {'kind': ''})) for i in v['evidence_ids']), pre + 'verdict must cite verified evidence')


def validate_candidate(path, c, by, indicator_ids):
    pre = path + ': '
    require(re.fullmatch(r'trends/candidates/\d{4}-\d{2}-\d{2}-[a-z0-9-]+\.json', path), pre + 'bad candidate file name')
    require(CAND_FIELDS <= set(c) <= CAND_FIELDS | {'headline','group_review'} and c['version'] in (1,2), pre + 'fields must be ' + ','.join(sorted(CAND_FIELDS)) + ' (+ optional headline)')
    if 'headline' in c:
        require(isinstance(c['headline'], str) and 6 <= len(c['headline'].strip()) <= 36, pre + 'headline must be 6-36 characters')
    iso(c['created'], pre + 'created')
    require(c['parent'] in by and by[c['parent']]['kind'] in {'domain', 'branch', 'trend'}, pre + 'parent must exist')
    cl = c['cluster']
    require(isinstance(cl, dict) and set(cl) == {'kind', 'id'} and cl['kind'] in {'node', 'entity'}, pre + 'cluster must be {kind,id}')
    p = c['proposition']
    require(isinstance(p, dict) and set(p) == PROP_FIELDS - {'approval'}, pre + 'proposition fields (no approval in a candidate)')
    validate_proposition({'id': path, 'proposition': {**p, 'approval': {'date': c['created'], 'basis': 'candidate'}}}, by, indicator_ids)
    ids = c['evidence_ids']
    require(isinstance(ids, list) and len(ids) >= 2 and len(set(ids)) == len(ids) and all(verified(by.get(i, {'kind': ''})) for i in ids), pre + 'needs >=2 distinct verified evidence')
    require(len({by[i]['event_key'] for i in ids}) == len(ids) and len({host(by[i]['source_url']) for i in ids}) >= 2, pre + 'evidence must be independent events from >=2 publishers')
    text(c['rationale'], pre + 'rationale', 20)
    if c['version']==2:
        reviewed=validate_analysis(c.get('group_review'),by)
        require(set(ids)<=set(reviewed),pre+'candidate anchors outside reviewed group')
        require(any(m['key']==cl['kind']+'|'+cl['id'] and m['decision']=='joint' for m in c['group_review']['member_reviews']),pre+'candidate is not anchored to reviewed group')
    else:require('group_review' not in c,pre+'legacy candidate cannot claim group review')


def descendants(by, kids, nid):
    out, stack = [], list(kids.get(nid, []))
    while stack:
        x = stack.pop(); out.append(x); stack.extend(kids.get(x['id'], []))
    return out


def quarters(evs, asof):
    bins = [0, 0, 0, 0]
    for n in evs:
        d = (asof - date.fromisoformat(n['event_date'])).days
        if 0 <= d < 365:
            bins[3 - min(3, d // 92)] += 1
    return bins


# ------------------------------------------------------------------ clusters
def clusters(rows, by, kids, ents, asof):
    lo = asof - timedelta(days=CLUSTER_DAYS)
    recent = asof - timedelta(days=RECENT_DAYS)
    ev = [n for n in rows if verified(n) and lo <= date.fromisoformat(n['event_date']) <= asof]
    in_window = {n['id'] for n in ev}
    etype = {e['id']: e['type'] for e in ents}
    total = max(1, sum(verified(n) for n in rows))
    def org_ids(L):
        return sorted({x['id'] for n in L for x in n.get('resolved_entities', []) if etype.get(x['id']) == 'organization'})
    def summary(kind, cid, title, L, covered):
        L = sorted(L, key=lambda n: n['event_date'])
        return {'kind': kind, 'id': cid, 'title': title, 'signals': len(L),
                'publishers': len({host(n['source_url']) for n in L}), 'organizations': org_ids(L),
                'first': L[0]['event_date'], 'last': L[-1]['event_date'], 'quarters': quarters(L, asof),
                'evidence_ids': [n['id'] for n in L], 'covered_by': covered,
                'state': '已有命题' if covered else '待命题化'}
    def qualifies(L):
        return (len(L) >= MIN_SIGNALS and len({n['event_key'] for n in L}) >= MIN_SIGNALS
                and len({host(n['source_url']) for n in L}) >= 2 and any(date.fromisoformat(n['event_date']) >= recent for n in L))
    out = []
    # 1) Structural: a scope label (legacy direction / branch / domain) whose own
    #    direct verified signals are not attached to any approved proposition.
    for nid, n in by.items():
        if n['kind'] not in {'trend', 'branch'} or n.get('proposition'):
            continue
        L = [c for c in kids.get(nid, []) if c['id'] in in_window]
        if qualifies(L):
            props = [c['id'] for c in kids.get(nid, []) if c['kind'] == 'trend' and c.get('proposition') and set(x['id'] for x in L)<=set(x['id'] for x in descendants(by,kids,c['id']) if verified(x))]
            out.append(summary('node', nid, n['title'], L, props))
    # 2) Entity: a specific (non-organization) canonical entity recurring across
    #    independent publishers and organizations. Very common entities are scope
    #    labels, not emerging signals, and are skipped.
    by_ent = {}
    for n in ev:
        for x in n.get('resolved_entities', []):
            if etype.get(x['id']) in {'technology', 'concept', 'product', 'standard', 'method'}:
                by_ent.setdefault(x['id'], []).append(n)
    common = max(5, int(0.06 * total))
    name = {e['id']: e['name'] for e in ents}
    for eid, L in by_ent.items():
        if len(L) > common or not qualifies(L) or len(org_ids(L)) < 2:
            continue
        props = sorted({a['id'] for n in L for a in ancestors(by, n) if a['kind'] == 'trend' and a.get('proposition')})
        covered = props if props and all(any(a['id'] in props for a in ancestors(by, n)) for n in L) else []
        out.append(summary('entity', eid, name.get(eid, eid), L, covered))
    rank = lambda c: (c['state'] != '待命题化', -(c['signals'] + len(c['organizations']) + c['quarters'][3] * 2), c['id'])
    return sorted(out, key=rank)


def ancestors(by, n):
    out, p = [], n.get('parent')
    while p:
        out.append(by[p]); p = by[p].get('parent')
    return out


# --------------------------------------------------------------------- build
def build(root, rows):
    by = {n['id']: n for n in rows}
    kids = {}
    for n in rows:
        kids.setdefault(n['parent'], []).append(n)
    ents = json.loads((root / 'entities.json').read_text(encoding='utf-8'))['entities']
    indicators, obs = load_indicators(root, by)
    ids = {i['id'] for i in indicators}
    for n in rows:
        if n['kind'] == 'trend' and n['id'] not in LEGACY_DIRECTIONS:
            validate_proposition(n, by, ids)
        elif 'proposition' in n:
            raise ValueError('Only trend nodes may carry a proposition: ' + n['id'])
    candidates = []
    for path, c in load_json_dir(root, 'trends/candidates'):
        validate_candidate(path, c, by, ids)
        candidates.append({'path': path, **c})
    from trend_work_guard import validate_review
    candidates_by_path={c['path']:c for c in candidates};reviews={}
    for path,r in load_json_dir(root,'trends/reviews'):
        require(r.get('candidate') in candidates_by_path,'review candidate must exist')
        reviewed=validate_review(path,r,candidates_by_path[r['candidate']],by)
        reviews.setdefault(r['candidate'],[]).append({'path':path,'reviewed_ids':reviewed,**r})
    dated = [date.fromisoformat(n['event_date']) for n in rows if verified(n)]
    asof = max(dated) if dated else date(1970, 1, 1)
    from proposition_binding import collect as collect_bindings
    stances, binding_queue = collect_bindings(root, rows, ents, asof)
    props = []
    for n in rows:
        if not n.get('proposition'):
            continue
        evs = sorted((x for x in descendants(by, kids, n['id']) if verified(x)), key=lambda x: x['event_date'])
        p = n['proposition']
        if p['approval'].get('mode')=='agent':
            from trend_work_guard import validate_adoption
            review=next((r for rs in reviews.values() for r in rs if r['path']==p['approval']['review']),None)
            require(review is not None,'Agent proposition review does not exist')
            candidate=candidates_by_path[review['candidate']]
            validate_adoption(n,candidate,review,by)
            evs=sorted({x['id']:x for x in evs+[by[i] for i in review['reviewed_ids']]}.values(),key=lambda x:x['event_date'])
        st = stances.get(n['id'], {'支持': [], '反证': [], '无关': []})
        # Support reviewed against the proposition counts like a child leaf; counter-evidence is kept apart.
        counter_ids = {x['evidence_id'] for x in st['反证']}
        evs = sorted({x['id']: x for x in evs + [by[x['evidence_id']] for x in st['支持']] if x['id'] not in counter_ids}.values(), key=lambda x: x['event_date'])
        counter = sorted(st['反证'], key=lambda x: x['event_date'])
        left = (date.fromisoformat(p['horizon']) - asof).days
        props.append({'id': n['id'], 'title': n['title'], 'parent': n['parent'], **p,
                      'evidence_ids': [x['id'] for x in evs], 'publishers': len({host(x['source_url']) for x in evs}),
                      'last_signal': max([x['event_date'] for x in evs] + [x['event_date'] for x in counter], default=None), 'quarters': quarters(evs, asof),
                      'counter_evidence': counter, 'support_reviews': sorted(st['支持'], key=lambda x: x['event_date']),
                      'not_relevant': len(st['无关']), 'pending_bindings': sum(q['id'] == n['id'] for q in binding_queue),
                      'days_to_horizon': left, 'verdict': n.get('verdict'),
                      'state': '已结案' if n.get('verdict') else ('已到期待结案' if left < 0 else ('临近期限' if left <= 90 else '追踪中'))})
    # Existing candidate files are historical, not a pending approval queue.
    # Exact parent and all proposition fields must match an approved real node.
    for c in candidates:
        matched=[p['id'] for p in props if p['parent']==c['parent'] and all(p.get(k)==v for k,v in c['proposition'].items())]
        latest=sorted(reviews.get(c['path'],[]),key=lambda x:(x['review_date'],x['path']))
        c['approved_proposition_id']=matched[0] if matched else None
        c['review_state']='已批准' if matched else latest[-1]['decision'] if latest else '待Agent复核'
        c['latest_review']=latest[-1] if latest else None
    dispositions=[]
    from trend_work_guard import validate_disposition
    for path,d in load_json_dir(root,'trends/dispositions'):
        validate_disposition(path,d,by,props)
        dispositions.append({'path':path,**d})
    cl = clusters(rows, by, kids, ents, asof)
    for c in cl:
        linked=[p['id'] for p in props if p['approval'].get('mode')=='agent' and set(c['evidence_ids'])<=set(p['evidence_ids'])]
        if linked:
            c['covered_by']=sorted(set(c['covered_by'])|set(linked));c['state']='已有命题'
        c['candidates'] = [x['path'] for x in candidates if (x.get('group_review') and member_current(x['group_review'],c)) or (not x.get('group_review') and x['cluster']['kind']==c['kind'] and x['cluster']['id']==c['id'])]
        active=[x for x in candidates if x['path'] in c['candidates'] and x['review_state'] not in ('已批准','明确拒绝')]
        if c['state']=='待命题化' and active:
            c['state']='Agent研究追踪' if any(x['review_state']=='Agent研究追踪' for x in active) else '候选待批'
        rejected=[x for x in candidates if x['path'] in c['candidates'] and x['review_state']=='明确拒绝' and x.get('group_review')]
        if rejected and c['state']=='待命题化':
            rr=max(rejected,key=lambda x:(x['latest_review']['review_date'],x['path']))['latest_review']
            c['disposition']={'path':rr['path'],'decision':'暂不命题','reason':rr['reason'],'review_date':rr['review_date']}
            c['state']='暂不命题'
        current=[d for d in dispositions if member_current(d['group_review'],c)]
        if current and c['state']=='待命题化':
            d=max(current,key=lambda x:(x['review_date'],x['path']))
            c['disposition']={'path':d['path'],'decision':d['decision'],'reason':d['group_review']['reason'],'review_date':d['review_date']}
            c['state']='已有命题' if d['decision']=='已有命题覆盖' else '暂不命题'
    pending_groups=review_groups(cl,by)
    legacy = [{'id': i, 'title': by[i]['title'], 'signals': sum(verified(x) for x in descendants(by, kids, i))}
              for i in sorted(LEGACY_DIRECTIONS) if i in by and by[i]['kind'] == 'trend']
    return {'as_of': asof.isoformat(), 'propositions': sorted(props, key=lambda p: p['days_to_horizon']),
            'candidates': sorted(candidates, key=lambda c: c['path'], reverse=True),
            'clusters': cl, 'review_groups':pending_groups, 'dispositions':dispositions, 'legacy_directions': legacy,
            'indicators': (view := indicator_view(indicators, obs)),
            'indicator_queue': indicator_queue(view, asof, indicator_checks(root)),
            'expectation_queue': expectation_queue(root, by, props, asof, expectation_checks(root)),
            'binding_queue': binding_queue,
            'rules': {'cluster_days': CLUSTER_DAYS, 'recent_days': RECENT_DAYS, 'min_signals': MIN_SIGNALS}}


def append_guard(root):
    """On non-main branches, candidate and observation files are append-only and the
    indicator catalog may only gain indicators (existing id/unit/definition frozen)."""
    import subprocess
    def git(*a):
        return subprocess.check_output(['git', '-C', str(root), *a], text=True)
    base = git('merge-base', 'HEAD', 'refs/remotes/origin/main').strip()
    changes = [l.split('\t') for l in git('diff', '--no-renames', '--name-status', base, 'HEAD').splitlines()]
    for st, path in changes:
        if path.startswith('trends/candidates/') and st == 'M':
            old = json.loads(git('show', base + ':' + path)); new = json.loads((root / path).read_text(encoding='utf-8'))
            require('headline' not in old and {k: v for k, v in new.items() if k != 'headline'} == old, 'candidate files are append-only (only adding a headline is allowed): ' + path)
            continue
        if path.startswith(('trends/candidates/', 'trends/reviews/', 'trends/dispositions/', 'trends/bindings/', 'metrics/observations/')):
            require(st == 'A', 'append-only file changed: ' + path)
        if path == 'metrics/indicators.json' and st == 'M':
            old = {i['id']: i for i in json.loads(git('show', base + ':' + path))['indicators']}
            new = {i['id']: i for i in json.loads((root / path).read_text(encoding='utf-8'))['indicators']}
            for k, v in old.items():
                require(k in new and all(new[k][f] == v[f] for f in ('unit', 'definition', 'comparability')), 'indicator definition frozen: ' + k)


if __name__ == '__main__':
    import sys
    root = Path(__file__).resolve().parents[2]
    if '--append-guard' in sys.argv:
        append_guard(root); print('trend/indicator append guard passed')
