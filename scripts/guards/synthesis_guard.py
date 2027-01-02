#!/usr/bin/env python3
"""Validate a source-anchored, immutable periodic research synthesis."""
import sys as _sys, pathlib as _pl  # scripts/ is grouped into subfolders; make sibling groups importable
_sys.path[:0] = [str(_pl.Path(__file__).resolve().parents[1] / _d) for _d in ('core', 'guards', 'pipeline', 'tests')]
import calendar
import json
import re
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path
from dedup import normurl, normalize
from derived import registry_at
from structure_guard import git, require, text_field, normalized

ROOT=Path(__file__).resolve().parents[2]
from synthesis_cycle import REPORT, report_file, report_parts, published_periods, predecessor, verified_events
from synthesis_depth_guard import validate_depth, depth_refs, validate_theme_coverage
SECTIONS={'key_trends':(2,6),'clues':(1,8),'major_topics':(3,4)}
CHANGES={'新兴','增强','减弱','延续','待验证'}
FIELDS={'version','agent','cadence','period_start','period_end','review_date','base_sha','title','coverage','comparison','summary','stats',*SECTIONS}
ITEM={'title','change','assessment','boundary','next_check','evidence_ids','counter_evidence_ids','related_ids'}
# Contract v2 (required for reports reviewed on/after V2_FROM): reader-facing priority and implications.
ITEM_V2=ITEM|{'priority','headline','implication','signals','stages'}
STAGE_CURVES={'技术成熟':('原理探索','原型验证','现场试验','商用导入','规模部署'),
              '产业落地':('生态组建','试点项目','早期商用','规模复制','成熟分化'),
              '市场预期':('萌芽','期望升温','预期顶峰','回调低谷','理性爬坡','稳定成熟')}
STAGE={'curve','phase','previous','basis','evidence_ids'}
PRIORITIES={'高':3,'中':2,'低':1}
V2_FROM=date(2026,12,26)
# Contract v3 (TRENDS.md): every newly ingested verified leaf and every open signal
# cluster must be explicitly triaged, so late-ingested or back-dated signals cannot
# silently fall outside an event-date window.
V3_FROM=date(2026,12,27)
TRIAGE={'纳入研判','并入既有判断','暂不纳入'}
CLUSTER_DECISIONS={'提出候选命题','已有命题覆盖','暂不命题'}
MAX_HIGH=2
HEADLINE_MAX=36
# v3 items also carry `short`: the name drawn beside the item's dot on the stage curves.
ITEM_V3=ITEM_V2|{'short'}
# From HYPE_FROM, every high/medium v3 item must be located on the expectation curve, or say in
# `hype_gap` which public fact is missing, so the hype cycle is never silently empty.
HYPE_FROM=date(2026,12,27)
SHORT_MAX=24  # display width: a CJK character counts 2, other characters 1 (so at most 12 Chinese characters)

def display_width(s):
    return sum(1 if ord(ch)<0x2e80 else 2 for ch in s)

def validate_short(value,headline,names):
    require(isinstance(value,str) and value==value.strip() and value,'short must be a non-empty name')
    require(display_width(value)<=SHORT_MAX,'short must fit 12 Chinese characters (24 display width)')
    require(not value.endswith(('…','...','。','，','；')) and not any(c in value for c in '\r\n'),'short is a name, not a truncated sentence')
    require(value!=headline.strip(),'short must be shorter than the headline, not a copy of it')
    key=normalized(value);require(key not in names,'Duplicate short name in report');names.add(key)

def exact_date(value):
    require(isinstance(value,str) and bool(re.fullmatch(r'\d{4}-\d{2}-\d{2}',value)),'Full YYYY-MM-DD required')
    return date.fromisoformat(value)

def full_event_date(n):
    try:return exact_date(n.get('event_date',''))
    except (ValueError,TypeError):return None

def snapshot_stats(reg,start,end):
    rows=reg['nodes']
    evidence=[n for n in rows if n['kind']=='evidence' and n['status']=='已核实']
    dated=[full_event_date(n) for n in evidence]
    return {'nodes':len(rows),'verified_evidence':len(evidence),'entities':len(reg['entities']),
            'themes':sum(n['kind']=='theme' for n in rows),'domains':sum(n['kind']=='domain' for n in rows),
            'branches':sum(n['kind']=='branch' for n in rows),'period_events':sum(d is not None and start<=d<=end for d in dated),
            'imprecise_event_dates':sum(d is None for d in dated)}

def period(cadence,start,end,review):
    require(start<=end<=review,'Invalid report date range')
    if cadence=='weekly':
        require(start.weekday()==0 and end-start==timedelta(days=6),'Week must cover Monday through Sunday')
    elif cadence=='monthly':
        require(start.day==1 and (start.year,start.month)==(end.year,end.month)
                and end.day==calendar.monthrange(end.year,end.month)[1],'Month must cover one full calendar month')
    elif cadence=='quarterly':
        require(start.month in (1,4,7,10) and start.day==1 and end.year==start.year
                and end.month==start.month+2 and end.day==calendar.monthrange(end.year,end.month)[1],
                'Quarter must cover one full calendar quarter')
    elif cadence=='yearly':
        require((start.month,start.day)==(1,1) and (end.month,end.day)==(12,31) and end.year==start.year,
                'Year must cover one full calendar year')
    else:
        require(cadence=='baseline','Unknown cadence')

def id_list(item,key,by,allowed):
    ids=item[key]
    require(isinstance(ids,list) and all(isinstance(i,str) for i in ids) and len(ids)==len(set(ids)),
            f'Invalid {key}')
    require(all(i in by and allowed(by[i]) for i in ids),f'{key} references unknown or ineligible node')
    return ids

def bucket(n,by):
    p=n.get('parent');domain=None
    while p in by:
        node=by[p]
        if node['kind']=='branch':return p
        if node['kind']=='domain':domain=p
        p=node.get('parent')
    return domain

def validate_stages(stages,support):
    require(isinstance(stages,list) and 1<=len(stages)<=3,'Each item must place itself on one to three stage curves')
    require(len({s.get('curve') for s in stages if isinstance(s,dict)})==len(stages),'Stage curves must be distinct')
    for st in stages:
        require(isinstance(st,dict) and set(st)==STAGE and st['curve'] in STAGE_CURVES,'Invalid stage placement')
        phases=STAGE_CURVES[st['curve']]
        require(st['phase'] in phases and (st['previous']=='' or st['previous'] in phases),'Unknown stage phase')
        text_field(st,'basis')
        ids=st['evidence_ids']
        require(isinstance(ids,list) and ids and all(isinstance(i,str) for i in ids) and len(ids)==len(set(ids)) and set(ids)<=set(support),
                'Stage placement must cite its own supporting evidence')

ADDENDUM=re.compile(r'synthesis/stages/((?:baseline|weekly|monthly|quarterly|yearly)-\d{4}-\d{2}-\d{2}(?:-r\d{3,})?)\.json')
ADD_FIELDS={'version','agent','report','review_date','base_sha','method','items'}
ADD_ITEM={'section','index','title','priority','stages'}  # optional 'short' (same rule as v3 items)

def validate_addendum(report,add,base_sha,path):
    """Append-only stage placement for a published v1 report; never edits the report itself."""
    m=ADDENDUM.fullmatch(path)
    require(m and isinstance(add,dict) and set(add)==ADD_FIELDS,'Invalid stage addendum fields')
    require(add['version']==1 and add['agent']=='periodic-synthesis' and add['base_sha']==base_sha,'Invalid or stale stage addendum')
    require(add['report']==f'synthesis/{m.group(1)}.json','Addendum must name the report it annotates')
    require(report.get('version')==1,'Only v1 reports take a stage addendum; v2 reports carry stages themselves')
    require(exact_date(add['review_date'])>=exact_date(report['review_date']),'Addendum cannot predate its report')
    text_field(add,'method')
    items=add['items'];require(isinstance(items,list) and items,'Addendum must place at least one item')
    seen=set();highs=0;shorts=set()
    for it in items:
        require(isinstance(it,dict) and set(it) in (ADD_ITEM,ADD_ITEM|{'short'}) and it['section'] in SECTIONS,'Invalid addendum item')
        if 'short' in it:validate_short(it['short'],it['title'],shorts)
        rows=report[it['section']];idx=it['index']
        require(isinstance(idx,int) and 0<=idx<len(rows) and rows[idx]['title']==it['title'],'Addendum item must match a report item exactly')
        require((it['section'],idx) not in seen,'Duplicate addendum item');seen.add((it['section'],idx))
        require(it['priority'] in PRIORITIES,'Priority must be 高, 中 or 低');highs+=it['priority']=='高'
        validate_stages(it['stages'],rows[idx]['evidence_ids'])
    require(highs<=MAX_HIGH,'At most two items per report may be high priority')
    return len(items)

HYPE_ADDENDUM=re.compile(r'synthesis/stages/((?:baseline|weekly|monthly|quarterly|yearly)-\d{4}-\d{2}-\d{2}(?:-r\d{3,})?)\.hype\.json')
HYPE_ITEM={'section','index','title','stage'}

def validate_hype_addendum(report,add,base_sha,path):
    """Append-only expectation-curve (市场预期) placement for a published report of any version.

    One file per report. Each placement cites the item's own verified evidence; items the
    report already placed on the expectation curve cannot be re-placed here."""
    m=HYPE_ADDENDUM.fullmatch(path)
    require(m and isinstance(add,dict) and set(add)==ADD_FIELDS,'Invalid expectation addendum fields')
    require(add['version']==1 and add['agent']=='periodic-synthesis' and add['base_sha']==base_sha,'Invalid or stale expectation addendum')
    require(add['report']==f'synthesis/{m.group(1)}.json','Expectation addendum must name the report it annotates')
    require(exact_date(add['review_date'])>=exact_date(report['review_date']),'Addendum cannot predate its report')
    text_field(add,'method')
    items=add['items'];require(isinstance(items,list) and items,'Expectation addendum must place at least one item')
    seen=set();shorts=set()
    for it in items:
        require(isinstance(it,dict) and set(it) in (HYPE_ITEM,HYPE_ITEM|{'short'}) and it['section'] in SECTIONS,'Invalid expectation addendum item')
        if 'short' in it:validate_short(it['short'],it['title'],shorts)
        rows=report[it['section']];idx=it['index']
        require(isinstance(idx,int) and 0<=idx<len(rows) and rows[idx]['title']==it['title'],'Addendum item must match a report item exactly')
        require((it['section'],idx) not in seen,'Duplicate addendum item');seen.add((it['section'],idx))
        require(isinstance(it['stage'],dict) and it['stage'].get('curve')=='市场预期','Expectation addendum places only the 市场预期 curve')
        require(not any(st.get('curve')=='市场预期' for st in rows[idx].get('stages',[])),'Item is already on the expectation curve')
        validate_stages([it['stage']],rows[idx]['evidence_ids'])
    return len(items)

def validate_triage(reg,report,newly):
    """v3: explicit disposition of every newly ingested leaf and every open signal cluster."""
    cited={i for s in SECTIONS for it in report[s] for i in it['evidence_ids']+it['counter_evidence_ids']}|depth_refs(report)
    seen=set()
    for t in report['intake_triage']:
        require(isinstance(t,dict) and set(t)=={'id','decision','reason'} and t['decision'] in TRIAGE,'Invalid intake_triage entry')
        require(t['id'] in newly and t['id'] not in seen,'intake_triage must list newly ingested leaves once: '+str(t['id']))
        text_field(t,'reason');seen.add(t['id'])
    missing=sorted(set(newly)-seen-cited)
    require(not missing,'Newly ingested verified leaves lack triage: '+', '.join(missing[:8]))
    open_clusters={c['id'] for c in reg.get('trends',{}).get('clusters',[]) if c['state']=='待命题化'}
    done=set()
    for c in report['cluster_review']:
        require(isinstance(c,dict) and set(c)=={'cluster_id','decision','reason'} and c['decision'] in CLUSTER_DECISIONS,'Invalid cluster_review entry')
        require(c['cluster_id'] in open_clusters and c['cluster_id'] not in done,'cluster_review must list open clusters once: '+str(c['cluster_id']))
        text_field(c,'reason');done.add(c['cluster_id'])
    require(done==open_clusters,'Open signal clusters lack review: '+', '.join(sorted(open_clusters-done)[:8]))

def validate(reg,report,base_sha,path,newly=None,previous=None,previous_path=None):
    cadence,end_day,number=report_parts(path)
    fields=FIELDS|({'intake_triage','cluster_review'} if report.get('version') in (3,4,5) else set())
    if report.get('version') in (4,5):fields|={'deep_insights','depth_gap'}
    if report.get('version')==5:fields|={'theme_review'}
    if number>1:fields|={'revision'}
    require(isinstance(report,dict) and set(report)==fields,'Invalid synthesis fields')
    require(report.get('version') in (1,2,3,4,5) and report.get('agent')=='periodic-synthesis','Invalid synthesis author/version')
    if number>1:validate_revision(reg,report,path,newly,previous,previous_path)
    else:require(previous is None and previous_path is None,'Initial publication must not replace a predecessor')
    review_day=exact_date(report['review_date'])
    require(report['version']>=2 or review_day<V2_FROM,'Reports reviewed from 2026-12-26 must use synthesis contract v2')
    require(report['version']>=3 or review_day<V3_FROM,'Reports reviewed from 2026-12-27 must use synthesis contract v3 (intake_triage, cluster_review)')
    fields=ITEM_V3 if report['version']>=3 else ITEM_V2 if report['version']>=2 else ITEM
    highs=0;shorts=set()
    require(report['base_sha']==base_sha,'Stale synthesis base')
    m=REPORT.fullmatch(path)
    require(m and m.group(1)==report['cadence'] and m.group(2)==report['period_end'],'Report path/cadence mismatch')
    start,end,review=(exact_date(report[x]) for x in ('period_start','period_end','review_date'))
    period(report['cadence'],start,end,review)
    if report['version']>=4:require(report['cadence']=='baseline' or end<review,'Calendar period must close before publication')
    for field in ('title','coverage','comparison','summary'):text_field(report,field)
    require(report['stats']==snapshot_stats(reg,start,end),'Snapshot statistics must be recomputed from base registry')
    by={n['id']:n for n in reg['nodes']}
    verified=lambda n:n['kind']=='evidence' and n['status']=='已核实' and bool(n.get('event_key')) and n.get('source_url','').startswith('https://')
    names=set()
    for section,(minimum,limit) in SECTIONS.items():
        items=report[section]
        require(isinstance(items,list) and len(items)<=limit,f'Too many {section}')
        for item in items:
            gap=report['version']>=3 and isinstance(item,dict) and 'hype_gap' in item
            require(isinstance(item,dict) and set(item)==(fields|{'hype_gap'} if gap else fields),'Invalid synthesis item fields')
            if report['version']>=2:
                for f in ('headline','implication','signals'):text_field(item,f)
                require(len(item['headline'].strip())<=HEADLINE_MAX,'Headline must state the judgment in at most 36 characters')
                if report['version']>=3:validate_short(item['short'],item['headline'],shorts)
                require(item['priority'] in PRIORITIES,'Priority must be 高, 中 or 低')
                highs+=item['priority']=='高'
                validate_stages(item['stages'],item['evidence_ids'])
                hyped=any(st['curve']=='市场预期' for st in item['stages'])
                if gap:
                    text_field(item,'hype_gap')
                    require(not hyped,'hype_gap is only for items not located on the expectation curve')
                if report['version']>=3 and review_day>=HYPE_FROM and item['priority'] in ('高','中'):
                    require(hyped or gap,'High/medium items must be located on the expectation curve (市场预期) or state the missing public fact in hype_gap')
            for f in ('title','assessment','boundary','next_check'):text_field(item,f)
            title=normalized(item['title'])
            require(title and title not in names,'Duplicate synthesis title');names.add(title)
            require(item['change'] in CHANGES,'Invalid research judgment status')
            refs=id_list(item,'evidence_ids',by,verified)
            counters=id_list(item,'counter_evidence_ids',by,verified)
            id_list(item,'related_ids',by,lambda n:n['kind']!='evidence')
            require(not set(refs)&set(counters),'Support and counter-evidence must not be the same node')
            events={normalize(by[i]['event_key']) for i in refs}
            urls={normurl(by[i]['source_url']) for i in refs}
            require(min(len(events),len(urls))>=minimum,f'{section} needs {minimum} distinct verified evidence events')
            if section=='major_topics':
                require(len({bucket(by[i],by) for i in refs}-{None})>=2,
                        'Major topic must connect at least two structural buckets')
        if report['version']>=2:
            ranks=[PRIORITIES[i['priority']] for i in items]
            require(ranks==sorted(ranks,reverse=True),f'{section} must be ordered from highest to lowest priority')
    require(highs<=MAX_HIGH,'At most two items per report may be high priority')
    if report['version']>=4:validate_depth(reg,report)
    if report['version']==5:validate_theme_coverage(reg,report)
    if report['version']>=3:validate_triage(reg,report,set(newly or ()))
    return sum(len(report[s]) for s in SECTIONS)

def base_reports(base):
    return {p:json.loads(git('show',f'{base}:{p}')) for p in git('ls-tree','-r','--name-only',base,'synthesis').splitlines() if report_file(p)}

def newly_ingested(base,reg,path,reports=None):
    reports=base_reports(base) if reports is None else reports
    prev=predecessor(reports,path);ids=lambda g:set(verified_events(g))
    if prev is None:return ids(reg)
    old=registry_at(reports[prev]['base_sha'])
    return ids(reg)-ids(old)

REV_FIELDS={'number','previous_report','change_summary','new_evidence_ids'}
MATERIAL_FIELDS={'title','headline','change','assessment','boundary','implication','signals','stages','next_check','priority','hype_gap'}
def material_signature(report):
    def item_fields(item):
        v={k:w for k,w in item.items() if k in MATERIAL_FIELDS}
        if 'stages' in v:v['stages']=[{k:w for k,w in st.items() if k!='evidence_ids'} for st in v['stages']]
        return v
    result={s:sorted(json.dumps(item_fields(it),ensure_ascii=False,sort_keys=True) for it in report[s]) for s in SECTIONS}
    result['deep_insights']=sorted(json.dumps({'claim':i['strategic_judgment']['claim'],'decision':i['strategic_judgment']['decision'],
       'control_points':sorted(q['control_point'] for q in i['research_layout'])},ensure_ascii=False,sort_keys=True) for i in report.get('deep_insights',[]))
    return result

def validate_revision(reg,report,path,newly,previous,previous_path):
    c,e,n=report_parts(path);rev=report.get('revision')
    require(report.get('version') in (4,5) and isinstance(rev,dict) and set(rev)==REV_FIELDS,'Revision must use v4+ and explicit metadata')
    require(type(rev['number']) is int and rev['number']==n and previous is not None and rev['previous_report']==previous_path,
            'Wrong revision or predecessor')
    require(report_parts(previous_path)==(c,e,n-1),'Predecessor must be same period and exact preceding revision')
    require(previous['period_start']==report['period_start'] and previous['period_end']==report['period_end'] and
            previous['cadence']==report['cadence'] and exact_date(previous['review_date'])<=exact_date(report['review_date']),'Revision may not change period or predate predecessor')
    text_field(rev,'change_summary');ids=rev['new_evidence_ids']
    require(isinstance(ids,list) and ids and all(isinstance(i,str) for i in ids) and len(ids)==len(set(ids)),'Revision requires new evidence')
    events=verified_events(reg);start=exact_date(report['period_start'])
    require(all(i in set(newly or ()) and events.get(i) is not None and start<=events[i]<=e for i in ids),'Revision triggers must be newly verified dated evidence in the exact period')
    require(material_signature(previous)!=material_signature(report),'No material change: record review instead')
    cited={i for s in SECTIONS for it in report[s] for i in it['evidence_ids']+it['counter_evidence_ids']}|depth_refs(report)
    included={t['id'] for t in report.get('intake_triage',[]) if t.get('decision') in ('纳入研判','并入既有判断')}
    require(set(ids)<=(cited|included),'Revision trigger not used in judgment')

def changed_paths(changes):
    added=[p for status,p in changes if status=='A' and (report_file(p) or ADDENDUM.fullmatch(p) or HYPE_ADDENDUM.fullmatch(p))]
    # Derived views are generated by Pages, not committed; legacy branches may still carry them.
    rest=set(map(tuple,changes))-{('A',added[0]) if added else None}
    require(len(added)==1 and rest<={('M','registry.json'),('M','TREE.md'),('M','tree.html')},
            'Synthesis PR must add exactly one report or stage addendum and nothing else')
    return added[0]

SNAPSHOT_MAX_AGE_DAYS=3

def snapshot_base(declared,live):
    """A report is a snapshot of main at its declared base_sha. Other lanes (evidence,
    discovery) keep merging while it is written, so the declared base is accepted when it
    is on main, recent, and no synthesis file changed since; otherwise the exact live main
    is required as before."""
    if not isinstance(declared,str) or declared==live:return live
    if subprocess.run(['git','merge-base','--is-ancestor',declared,live],cwd=ROOT,capture_output=True).returncode!=0:return live
    if git('diff','--name-only','--no-renames',declared,live,'--','synthesis'):return live
    from datetime import datetime,timezone
    age=datetime.now(timezone.utc)-datetime.fromisoformat(git('show','-s','--format=%cI',declared))
    return declared if age.days<SNAPSHOT_MAX_AGE_DAYS else live

def main():
    live=git('rev-parse','refs/remotes/origin/main')
    base=live
    require(git('merge-base',live,'HEAD')==live,'Main is not ancestor of synthesis branch')
    changes=[line.split('\t',1) for line in git('diff','--name-status','--no-renames',live,'HEAD').splitlines()]
    path=changed_paths(changes)
    if HYPE_ADDENDUM.fullmatch(path):
        add=json.loads((ROOT/path).read_text(encoding='utf-8'))
        base=snapshot_base(add.get('base_sha'),live)
        report=json.loads(git('show',f"{base}:{add.get('report','')}"))
        count=validate_hype_addendum(report,add,base,path)
        print(f'Synthesis gate: {count} expectation-curve placements appended to {add["report"]}, exact base {base}; report unchanged.')
        return
    if path.startswith('synthesis/baseline-') and not ADDENDUM.fullmatch(path):
        old=git('ls-tree','-r','--name-only',base,'synthesis')
        require(not any(line.startswith('synthesis/baseline-') for line in old.splitlines()),'Baseline already exists')
    if ADDENDUM.fullmatch(path):
        add=json.loads((ROOT/path).read_text(encoding='utf-8'))
        base=snapshot_base(add.get('base_sha'),live)
        report=json.loads(git('show',f"{base}:{add.get('report','')}"))
        count=validate_addendum(report,add,base,path)
        print(f'Synthesis gate: {count} stage placements appended to {add["report"]}, exact base {base}; report unchanged.')
        return
    report=json.loads((ROOT/path).read_text(encoding='utf-8'))
    base=snapshot_base(report.get('base_sha'),live)
    registry=registry_at(base)
    require(report.get('version')==5,'New reports/revisions require v5 explicit strategic review of every root theme')
    reports=base_reports(base);prior=predecessor(reports,path)
    revision=report_parts(path)[2]>1
    count=validate(registry,report,base,path,newly_ingested(base,registry,path,reports),
                   reports[prior] if revision else None,prior if revision else None)
    print(f'Synthesis gate: {count} anchored research items; {len(report["deep_insights"])} deep insights; exact base {base}; no knowledge nodes edited.')

if __name__=='__main__':
    try:main()
    except (ValueError,TypeError,KeyError,OSError,subprocess.CalledProcessError) as e:
        sys.exit(f'Synthesis gate failed: {e}')
