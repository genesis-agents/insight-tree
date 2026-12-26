"""Reject promotion of a research topic to a formally verified trend without review evidence."""
import sys as _sys, pathlib as _pl  # scripts/ is grouped into subfolders; make sibling groups importable
_sys.path[:0] = [str(_pl.Path(__file__).resolve().parents[1] / _d) for _d in ('core', 'guards', 'pipeline', 'tests')]
from datetime import date
from dedup import normalize, normurl

FIELDS={'direction','period_start','period_end','reviewed_date','baseline','mechanism','boundary','falsifier','evidence_ids','counter_evidence_ids'}
DIRECTIONS={'新兴','增强','减弱','延续'}
def require(ok,message):
    if not ok: raise ValueError(message)

def exact_date(value):
    require(isinstance(value,str),'Trend date must be YYYY-MM-DD')
    parsed=date.fromisoformat(value)
    require(parsed.isoformat()==value,'Trend date must be YYYY-MM-DD')
    return parsed

def validate_trend_claims(registry):
    by={n['id']:n for n in registry['nodes']}
    relations=registry['ontology']['relations']
    for n in registry['nodes']:
        if n['kind']!='trend' or n['status']!='已核实':continue
        prefix=f"Verified trend {n['id']}: "
        claim=n.get('trend_assessment')
        require(isinstance(claim,dict) and set(claim)==FIELDS,prefix+'missing structured trend_assessment')
        require(claim['direction'] in DIRECTIONS,prefix+'must state a reviewed direction')
        start,end,checked=map(exact_date,(claim['period_start'],claim['period_end'],claim['reviewed_date']))
        require(start<=end<=checked,prefix+'invalid observation/review period')
        for field in ('baseline','mechanism','boundary','falsifier'):
            require(isinstance(claim[field],str) and bool(claim[field].strip()),prefix+'missing '+field)
        def anchors(key,minimum,predicates):
            ids=claim[key]
            require(isinstance(ids,list) and all(isinstance(i,str) for i in ids) and len(ids)==len(set(ids)) and len(ids)>=minimum,prefix+'invalid '+key)
            events=set(); urls=set(); dates=[]
            matching={r['subject'] for r in relations if r['object']==n['id'] and r['predicate'] in predicates and r.get('claim_level')=='research_judgment' and r.get('semantic_contract')=='structured' and r['subject'] in r['evidence_ids']}
            for i in ids:
                e=by.get(i,{})
                require(e.get('kind')=='evidence' and e.get('status')=='已核实' and e.get('event_key') and e.get('source_url','').startswith('https://'),prefix+'ineligible anchor '+i)
                require(i in matching,prefix+'missing reviewed explicit relation for '+i)
                actual=exact_date(e.get('event_date'))
                require(actual<=end,prefix+'anchor falls after observation period')
                dates.append(actual);events.add(normalize(e['event_key']));urls.add(normurl(e['source_url']))
            require(len(events)>=minimum and len(urls)>=minimum,prefix+'independent event and source minimum not met')
            return ids,dates
        supports,dates=anchors('evidence_ids',2,{'supports','validates'})
        counters,_=anchors('counter_evidence_ids',0,{'contradicts'})
        require(not set(supports)&set(counters),prefix+'support/counter conflict')
        require(any(start<=d<=end for d in dates),prefix+'no supporting event in observation period')
