"""Bind verified evidence to approved propositions: support, counter-evidence or not relevant.

An approved proposition only grows if new facts are actually compared against it. Evidence
placed under a branch never reached the proposition node, so counter-evidence was invisible
and propositions froze at approval time. Two inputs close that gap:

* intake: a new leaf that is *relevant* to an approved proposition must carry
  `proposition_review` (held otherwise), written by the Agent that has just read the source;
* history: older verified leaves that are relevant but unreviewed form `binding_queue`; the
  trend role answers them in append-only `trends/bindings/<date>-<slug>.json` files.

Relevance is deterministic and deliberately simple: the leaf sits under the proposition's
parent branch, or shares a canonical entity with the proposition text. Entities attached to
a large share of all evidence (NVIDIA, KV cache, ...) are too broad to signal relevance.
Relevance only asks for a judgement; the stance itself is always the Agent's reading.
"""
import json, re
from collections import Counter
from pathlib import Path

STANCES = ('支持', '反证', '无关')
BROAD_SHARE = 0.08
BROAD_FLOOR = 10
QUEUE_DAYS = 365
FILE = re.compile(r'trends/bindings/\d{4}-\d{2}-\d{2}-[a-z0-9-]+\.json')


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def verified(n):
    return n.get('kind') == 'evidence' and n.get('status') == '已核实' and bool(n.get('event_key'))


def broad_entities(rows):
    ev = [n for n in rows if verified(n)]
    pop = Counter(e for n in ev for e in n.get('entities', []))
    cut = max(BROAD_FLOOR, BROAD_SHARE * len(ev))
    return {e for e, c in pop.items() if c > cut}


def scope(rows, entities):
    """Approved proposition id -> (parent branch id, specific canonical entity ids)."""
    from dedup import resolve
    broad = broad_entities(rows)
    entities = [{'aliases': [], **e} for e in entities]
    out = {}
    for n in rows:
        p = n.get('proposition')
        if not (n.get('kind') == 'trend' and isinstance(p, dict) and p.get('approval')) or n.get('verdict'):
            continue
        pseudo = {'id': n['id'], 'title': n['title'], 'summary': p['claim'] + ' ' + p['mechanism'],
                  'parent': n['parent'], 'tags': list(p['actors'])}
        hits = resolve(pseudo, entities)[0]
        out[n['id']] = (n['parent'], {e['id'] for e in hits} - broad)
    return out


def ancestors(by, i):
    seen = []
    while i in by and i not in seen:
        seen.append(i)
        i = by[i].get('parent')
    return seen


def relevant(n, by, scopes, entity_ids=None):
    """Proposition ids a leaf must be compared with (never the ones it already sits under)."""
    up = ancestors(by, n['parent'])
    ents = set(n.get('entities', []) if entity_ids is None else entity_ids)
    return sorted(pid for pid, (parent, ids) in scopes.items()
                  if pid not in up and (parent in up or ents & ids))


def check_review(value, allowed, where):
    """Validate a list of {id, stance, rationale}; returns {id: entry}."""
    require(isinstance(value, list), where + ': proposition_review must be a list')
    out = {}
    for x in value:
        require(isinstance(x, dict) and set(x) == {'id', 'stance', 'rationale'}, where + ': entries are {id, stance, rationale}')
        require(x['id'] in allowed, where + ': unknown or unapproved proposition ' + str(x['id']))
        require(x['id'] not in out, where + ': duplicate proposition ' + x['id'])
        require(x['stance'] in STANCES, where + ': stance must be 支持, 反证 or 无关')
        require(isinstance(x['rationale'], str) and len(x['rationale'].strip()) >= 20,
                where + ': rationale must quote or paraphrase the deciding fact (>=20 characters)')
        out[x['id']] = {'id': x['id'], 'stance': x['stance'], 'rationale': x['rationale'].strip()}
    return out


def load_bindings(root, by, allowed):
    """Append-only history answers: (evidence_id, proposition_id) -> entry with path/date."""
    found = {}
    folder = Path(root) / 'trends' / 'bindings'
    for f in sorted(folder.glob('*.json')) if folder.exists() else []:
        path = 'trends/bindings/' + f.name
        require(FILE.fullmatch(path), path + ': bad binding file name')
        b = json.loads(f.read_text(encoding='utf-8'))
        require(isinstance(b, dict) and set(b) == {'version', 'agent', 'review_date', 'base_sha', 'items'} and b['version'] == 1,
                path + ': fields are version, agent, review_date, base_sha, items')
        require(re.fullmatch(r'\d{4}-\d{2}-\d{2}', str(b['review_date'])) and re.fullmatch(r'[0-9a-f]{40}', str(b['base_sha'])),
                path + ': review_date and exact base_sha required')
        require(isinstance(b['items'], list) and b['items'], path + ': items required')
        for x in b['items']:
            require(isinstance(x, dict) and set(x) == {'evidence_id', 'id', 'stance', 'rationale'}, path + ': items are {evidence_id, id, stance, rationale}')
            require(verified(by.get(x['evidence_id'], {})), path + ': evidence must be verified: ' + str(x['evidence_id']))
            entry = check_review([{k: x[k] for k in ('id', 'stance', 'rationale')}], allowed, path)[x['id']]
            key = (x['evidence_id'], x['id'])
            require(key not in found, path + ': evidence already bound to this proposition: ' + str(key))
            found[key] = {**entry, 'path': path, 'review_date': b['review_date']}
    return found


def collect(root, rows, entities, asof):
    """Return (per-proposition stance lists, binding queue)."""
    from datetime import date, timedelta
    by = {n['id']: n for n in rows}
    scopes = scope(rows, entities)
    allowed = set(scopes)
    history = load_bindings(root, by, allowed)
    stances = {pid: {'支持': [], '反证': [], '无关': []} for pid in scopes}
    queue = []
    lo = asof - timedelta(days=QUEUE_DAYS)
    for n in rows:
        if not verified(n):
            continue
        answered = {}
        for x in n.get('proposition_review', []) or []:
            if x.get('id') in allowed:
                answered[x['id']] = {**x, 'path': 'nodes/' + n['id'] + '.md', 'review_date': n.get('checked_date')}
        for (eid, pid), x in history.items():
            if eid == n['id']:
                require(pid not in answered, n['id'] + ': already reviewed against ' + pid + ' at intake')
                answered[pid] = x
        for pid, x in answered.items():
            stances[pid][x['stance']].append({'evidence_id': n['id'], 'event_date': n['event_date'],
                                              'rationale': x['rationale'], 'path': x['path']})
        try:
            recent = date.fromisoformat(n['event_date']) >= lo
        except (TypeError, ValueError):
            recent = False
        ids = set(n.get('entities', [])) | {e['id'] for e in n.get('resolved_entities', []) if isinstance(e, dict)}
        for pid in relevant(n, by, scopes, ids):
            if pid not in answered and recent:
                queue.append({'evidence_id': n['id'], 'id': pid, 'event_date': n['event_date'], 'title': n['title']})
    queue.sort(key=lambda x: (x['id'], x['event_date'], x['evidence_id']))
    return stances, queue


def append_guard(changes):
    for st, path in changes:
        if path.startswith('trends/bindings/'):
            require(st == 'A', 'binding files are append-only: ' + path)
