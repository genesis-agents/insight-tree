import sys,pathlib,unittest,copy,json
sys.path[:0]=[str(pathlib.Path(__file__).resolve().parents[1]/d) for d in ('core','pipeline','guards','tests')]
from datetime import date
from layer_growth import tasks,choose,close_layer
from scheduler_state import initial,dispatch,close,Hold,reserve_converted_trial
from synthesis_cycle import plan
from synthesis_depth_guard import validate_theme_coverage
from trend_work_guard import validate_review,validate_adoption
from source_daily import run_batch,initial as collector_initial,SLOT_CAP,DAILY_CAP
D='2026-12-31';BASE='a'*40
R={'root':'root','nodes':[{'id':t,'kind':'theme','parent':'root','title':t} for t in ('security','ai','communication')]}
for t,c in [('security',3),('ai',4),('communication',5)]:
 for i in range(c):
  R['nodes'].append({'id':f'e-{t}-{i}','kind':'evidence','parent':t,'status':'已核实','event_key':f'{t}-{i}','source_url':f'https://{t}{i}.example.com/news','event_date':'2026-12-20'})
R['trends']={'clusters':[{'id':t,'kind':'node','state':'待命题化','evidence_ids':[x['id'] for x in R['nodes'] if x.get('parent')==t]} for t in ('security','ai','communication')],'candidates':[],'propositions':[]}
RAD={'groups':[{'id':'network','seeds':['security0.example.com','communication0.example.com']},{'id':'compute','seeds':['ai0.example.com']}]}
Q={'action':'initial','cadence':'quarterly','period_start':'2026-07-01','period_end':'2026-09-30','path':'synthesis/quarterly-2026-09-30.json','base_sha':BASE}
class FourLayer(unittest.TestCase):
 def test_independent_rotation_quota(self):
  s=initial('2026-12-24');roles=[]
  for day in ('2026-12-31','2027-01-01','2027-01-02'):
   for h in (7,10,13,16):
    now=f'{day}T{h+5:02d}:00:00Z';slot=f'{day}T{h:02d}:00'
    s=dispatch(s,slot=slot,owner='test-'+slot.replace(':','-'),now=now,registry=R,radar=RAD,base_sha=BASE,synthesis_units=[Q])
    l=s['lease'];roles.append(l['role']);kw={}
    if l.get('layer_plan'):kw['layer_receipt']={'status':'not_attempted','reason':'fixture no source access'}
    if l.get('synthesis_plan'):kw['synthesis_receipt']={'status':'not_attempted','reason':'fixture no source access'}
    if l.get('growth_plan'):
     p=l['growth_plan'];kw['growth_receipt']={**{k:p[k] for k in ('theme','domain','lane','audit_group','window_days')},'status':'not_attempted','query':'','opened_urls':[],'reason':'fixture','work_ids':[],'deferred':[]}
    s=close(s,owner=l['owner'],now=now,requests=3,outcome='paused',note='isolated fixture',**kw)
   self.assertEqual(s['days'][day]['reserved'],80)
  self.assertEqual(set(roles),{'structure','trend','synthesis'})
  self.assertEqual(roles.count('discovery'),0)
  self.assertEqual([roles[i] for i in (0,4,8)],['synthesis']*3)  # a due report gets each day's first turn
 def test_single_converted_maintenance_trial_no_new_daily_budget(self):
  day='2026-12-31';slot=day+'T17:00';now=day+'T22:00:00Z';at=day+'T21:00:00Z'
  s=initial('2026-12-24');s['days'][day]={'reserved':180,'slots':[],'maintenance_reservations':[{'kind':'operator-cleanup','reserved':100,'at':at}]}
  args=dict(slot=slot,owner='test-converted-001',now=now,registry=R,base_sha=BASE,authorization='manual-converted-research-001',source_at=at,used_before_conversion=35)
  with self.assertRaises(Hold):dispatch(s,slot=slot,owner=args['owner'],now=now,registry=R,radar=RAD,base_sha=BASE,synthesis_units=[])
  with self.assertRaises(Hold):reserve_converted_trial(s,**{**args,'used_before_conversion':81})
  x=reserve_converted_trial(s,**args);self.assertEqual(x['days'][day]['reserved'],180);self.assertEqual(x['lease']['layer_plan']['theme'],'security')
  self.assertEqual(x['lease']['role'],'trend');self.assertIsNone(s['lease']);self.assertEqual(len(x['days'][day]['trial_transfers']),1)
  with self.assertRaises(Hold):reserve_converted_trial(x,**args)
  with self.assertRaises(Hold):close(x,owner=args['owner'],now=now,requests=21,outcome='budget',note='overflow')
  y=close(x,owner=args['owner'],now=now,requests=15,outcome='budget',note='source review; publication pending',layer_receipt={'status':'not_attempted','reason':'not published'})
  self.assertFalse(y['halted']);self.assertIsNone(y['lease']);self.assertNotIn('trial',y);self.assertEqual(y['days'][day]['reserved'],180)
  with self.assertRaises(Hold):reserve_converted_trial(y,**{**args,'slot':day+'T17:01','owner':'test-converted-002','authorization':'manual-converted-research-002'})
  z=close(x,owner=args['owner'],now=now,requests=3,outcome='429',note='verified termination recovery only',previous_terminated=True)
  self.assertTrue(z['halted']);self.assertIn('trial',z)
 def test_no_repeated_review_on_daily_main_change(self):
  s=initial('2026-12-24');u=tasks(R,BASE,s,'trend')[0]
  self.assertEqual(u['theme'],'security')
  # A terminal gap in the control ledger alone cannot hide an open cluster.
  with self.assertRaises(ValueError):close_layer(copy.deepcopy(s),u,{'status':'gap','reviewed_ids':u['evidence_ids'],'reason':'Independent validation still missing','unblock_condition':'Field data'},'2026-12-31T12:00:00Z')
  i=u['evidence_ids'][0];check={'evidence_id':i,'source_url':u['source_urls'][i],'finding':'Verified factual observation','boundary':'Restricted to fixture subject'}
  close_layer(s,u,{'status':'partial','source_checks':[check],'reason':'One source reviewed; await remaining budget'},'2026-12-31T12:00:00Z')
  again=next(x for x in tasks(R,'b'*40,s,'trend') if x['key']==u['key'])
  self.assertEqual(again['source_checks'],[check]);self.assertNotIn(i,again['remaining_evidence_ids'])
  with self.assertRaises(ValueError):close_layer(s,again,{'status':'partial','source_checks':[check],'reason':'Duplicate source'},'2026-12-31T12:00:00Z')
  r=copy.deepcopy(R);n=copy.deepcopy(r['nodes'][3]);n.update(id='e-new',event_key='new',source_url='https://new.example.org/')
  r['nodes'].append(n);r['trends']['clusters'][0]['evidence_ids'].append(n['id'])
  # A new leaf joining the group keeps the per-leaf source checks; only the newcomer is pending.
  grown=next(x for x in tasks(r,'b'*40,s,'trend') if x['key']==u['key'])
  self.assertEqual(grown['source_checks'],[check]);self.assertIn('e-new',grown['remaining_evidence_ids']);self.assertNotIn(i,grown['remaining_evidence_ids'])
 def test_recently_verified_leaves_need_no_second_read(self):
  r=copy.deepcopy(R);s=initial('2026-12-24');u=tasks(r,BASE,s,'trend')[0]
  for n in r['nodes']:
   if n['id'] in u['evidence_ids']:n['checked_date']='2026-12-20'
  r['trends']['as_of']='2026-12-31'
  x=next(t for t in tasks(r,BASE,s,'trend') if t['key']==u['key'])
  self.assertEqual(x['remaining_evidence_ids'],[]);self.assertEqual(x['fresh_evidence_ids'],u['evidence_ids'])
  r['trends']['as_of']='2027-12-31'
  self.assertEqual(next(t for t in tasks(r,BASE,s,'trend') if t['key']==u['key'])['remaining_evidence_ids'],u['evidence_ids'])
 def test_binding_queue_is_first_trend_work_and_publishes_bindings(self):
  r=copy.deepcopy(R);s=initial('2026-12-24');i=tasks(R,BASE,s,'trend')[0]['evidence_ids'][0]
  pid=r['trends']['clusters'][0]['id'];theme_node=next(n for n in r['nodes'] if n['id']==i)['parent']
  r['trends']['binding_queue']=[{'evidence_id':i,'id':theme_node,'event_date':'2026-12-01','title':'t'}]
  u=tasks(r,BASE,s,'trend')[0]
  self.assertEqual(u['subject'],'bind|'+theme_node);self.assertNotIn('source_urls',u)
  with self.assertRaises(ValueError):close_layer(copy.deepcopy(s),u,{'status':'published','reviewed_ids':u['evidence_ids'],'reason':'Bound to proposition','path':'trends/candidates/x.json','merge_commit':'c'*40},'2026-12-31T12:00:00Z')
  close_layer(s,u,{'status':'published','reviewed_ids':u['evidence_ids'],'reason':'Bound to proposition','path':'trends/bindings/2026-12-31-x.json','merge_commit':'c'*40},'2026-12-31T12:00:00Z')
 def test_joint_group_no_signal_loss_and_scope_split(self):
  from signal_review import groups,validate_analysis,member_current,exact_group
  r=copy.deepcopy(R);cs=r['trends']['clusters'];cs.append({'id':'pqc','kind':'entity','state':'待命题化','evidence_ids':cs[0]['evidence_ids'][:]})
  by={n['id']:n for n in r['nodes']};gs=groups(cs,by)
  self.assertEqual(len(gs),3)
  self.assertEqual(sorted(m['key'] for g in gs for m in g['members']),sorted(c['kind']+'|'+c['id'] for c in cs))
  g=next(g for g in gs if g['theme']=='security');self.assertEqual(len(g['members']),2)
  a={k:g[k] for k in ('members','fingerprint')}
  a.update(evidence_checks=[{'evidence_id':i,'source_url':by[i]['source_url'],'finding':'Source-specific verified finding','boundary':'Fixture observed scope only'} for i in g['evidence_ids']],
           member_reviews=[{'key':m['key'],'decision':'joint' if m['key']=='node|security' else 'separate','reason':'Independent scope remains separately tracked'} for m in g['members']])
  for k in ('contradiction','mechanism','strategic_judgment','research_layout','alternative','boundary','reason'):a[k]='Substantive distinct fixture analysis '+k
  self.assertEqual(validate_analysis(a,by),g['evidence_ids']);self.assertIs(exact_group(a,gs),g)
  self.assertTrue(member_current(a,cs[0]));self.assertFalse(member_current(a,cs[-1]))
  d=copy.deepcopy(a);d['evidence_checks'].pop()
  with self.assertRaises(ValueError):validate_analysis(d,by)
  d=copy.deepcopy(a);d['member_reviews'].pop()
  with self.assertRaises(ValueError):validate_analysis(d,by)
  from trend_work_guard import validate_disposition
  d={'version':1,'agent':'trend-proposal-agent','review_date':D,'base_sha':BASE,'decision':'暂不命题','group_review':a,'existing_ids':[],'reopen_condition':'Independent real production outcome'}
  self.assertEqual(validate_disposition('trends/dispositions/2026-12-31-test.json',d,by,[]),set(g['evidence_ids']))
  with self.assertRaises(ValueError):validate_disposition('trends/dispositions/2026-12-31-test.json',{**d,'decision':'已有命题覆盖'},by,[])
 def test_trend_never_served_group_before_repeated_blocked_work(self):
  r=copy.deepcopy(R)
  for k in range(5):
   nid=f'comm-branch-{k}';r['nodes'].append({'id':nid,'kind':'branch','parent':'communication'})
   ids=[]
   for i in range(3):
    e=f'e-comm-{k}-{i}';ids.append(e);r['nodes'].append({'id':e,'kind':'evidence','parent':nid,'status':'已核实','event_key':e,'source_url':f'https://{e}.example.org/news','event_date':'2026-12-20'})
   r['trends']['clusters'].append({'id':nid,'kind':'node','state':'待命题化','evidence_ids':ids})
  s=initial('2026-12-24');all_keys={u['key'] for u in tasks(r,BASE,s,'trend')};seen=[]
  for k in range(len(all_keys)):
   u=tasks(r,BASE,s,'trend')[0];seen.append(u['key'])
   close_layer(s,u,{'status':'not_attempted','reason':'Fixture blocked; never claim completion'},f'2026-12-31T12:{k:02}:00Z')
  self.assertEqual(set(seen),all_keys)
  self.assertEqual(len(seen),len(set(seen)))
 def test_checkpoint_publication_once_then_fair(self):
  s=initial('2026-12-24');u=tasks(R,BASE,s,'trend')[0]
  checks=[{'evidence_id':i,'source_url':u['source_urls'][i],'finding':'Actual fixture observation','boundary':'Limited to this sample'} for i in u['evidence_ids']]
  close_layer(s,u,{'status':'partial','source_checks':checks,'reason':'Ready for real publication in later slot'},'2026-12-31T12:00:00Z')
  ready=tasks(R,BASE,s,'trend')[0];self.assertEqual(ready['key'],u['key']);self.assertEqual(ready['remaining_evidence_ids'],[])
  close_layer(s,ready,{'status':'not_attempted','reason':'Publication blocked, preserve source checks'},'2026-12-31T15:00:00Z')
  self.assertNotEqual(tasks(R,BASE,s,'trend')[0]['key'],u['key'])
 def test_wrong_receipt_rejected(self):
  s=initial('2026-12-24');u=tasks(R,BASE,s,'structure')[0]
  with self.assertRaises(ValueError):close_layer(s,u,{'status':'published','reviewed_ids':[],'reason':'fake','path':'proposals/structure-x.json','merge_commit':BASE},'now')
 def test_first_quarter_not_lost_at_year_rollover(self):
  r=copy.deepcopy(R);units=plan(date(2027,1,1),BASE,{},r,lambda _:r,initial('2026-12-24'))
  self.assertIn('synthesis/quarterly-2026-09-30.json',[u['path'] for u in units])
  self.assertIn('synthesis/quarterly-2026-12-31.json',[u['path'] for u in units])
 def test_all_themes_required(self):
  r={'deep_insights':[],'theme_review':[{'theme':i,'status':'证据缺口','insights':[],'reason':'Insufficient independent evidence','next_research':'Compare source evidence'} for i in ('security','ai','communication')]}
  validate_theme_coverage(R,r)
  with self.assertRaises(ValueError):validate_theme_coverage(R,{**r,'theme_review':r['theme_review'][:-1]})
 def test_review_not_human_approval(self):
  c={'agent':'trend-proposal-agent','created':'2026-12-25','path':'trends/candidates/2026-12-25-test.json','evidence_ids':['e-security-0','e-security-1','e-security-2']}
  by={x['id']:x for x in R['nodes']}
  r=dict(version=1,reviewer='trend-review-agent',review_date=D,base_sha=BASE,candidate=c['path'],decision='Agent研究追踪',
  evidence_checks=[{'evidence_id':i,'source_url':by[i]['source_url'],'finding':'Observed documented mechanism','boundary':'Limited to original configuration'} for i in c['evidence_ids']],
  counter_evidence_ids=[],counter_search={'query':'Independent counter evidence','opened_urls':['https://example.org/study'],'result':'No confirmed counter signals in limited sample'},
  alternative='Different workload explains the signal',boundary='Restricted deployment contexts',confirm_check='Observable production adoption',refute_check='No deployment by deadline',reason='Independent testable hypothesis')
  self.assertEqual(len(validate_review('trends/reviews/2026-12-31-test.json',r,c,by)),3)
  r['evidence_checks'].pop()
  with self.assertRaises(ValueError):validate_review('trends/reviews/2026-12-31-test.json',r,c,by)
 def test_autonomous_adoption_preserves_review_and_evidence(self):
  c={'path':'trends/candidates/2026-12-25-test.json','parent':'security','headline':'Identity delegation runtime','evidence_ids':['e-security-0','e-security-1','e-security-2'],'proposition':{'claim':'A testable claim about deployment','actors':['A'],'mechanism':'Mechanism is independently tested','confirm':'Confirm after production tests','refute':'Refute if deployments absent','horizon':'2027-12-31','indicators':[]}}
  review={'path':'trends/reviews/2026-12-31-test.json','candidate':c['path'],'review_date':D,'decision':'Agent研究追踪','reviewed_ids':c['evidence_ids']}
  by={x['id']:x for x in R['nodes']}
  node={'id':'security-trend','kind':'trend','status':'待核实','parent':'security','title':c['headline'],'related':c['evidence_ids'],'proposition':{**c['proposition'],'approval':{'date':D,'basis':'Independent source-backed review','mode':'agent','review':review['path']}}}
  self.assertTrue(validate_adoption(node,c,review,by))
  bad=copy.deepcopy(node);bad['proposition']['claim']='Different claim'
  with self.assertRaises(ValueError):validate_adoption(bad,c,review,by)
  with self.assertRaises(ValueError):validate_adoption(node,c,{**review,'decision':'继续补证'},by)
  bad=copy.deepcopy(node);bad['related'].pop()
  with self.assertRaises(ValueError):validate_adoption(bad,c,review,by)
  r=copy.deepcopy(R);r['trends']['candidates']=[{**c,'cluster':{'kind':'node','id':'security'},'review_state':'Agent研究追踪','latest_review':review}]
  units=tasks(r,BASE,initial('2026-12-24'),'trend')
  self.assertIn('adopt|'+c['path'],[u['subject'] for u in units])
 def test_262_sources_with_redirects_same_quota(self):
  domains=[f's{i:03}.example.com' for i in range(262)];s=collector_initial()
  calls=[];saves=[]
  def fetch(url,h):
   calls.append(url)
   if url.endswith('robots.txt'):return 200,{},b'User-agent: *\nAllow: /\n',False
   if url.endswith('/'):return 302,{'Location':'/news'},b'',False
   return 200,{'Content-Type':'text/html'},b'<a href="/news/item">Sample</a>',False
  def save(st,path,q):saves.append(copy.deepcopy(st))
  for h in ('07:00','10:00','13:00','16:00'):
   s=run_batch(s,domains,D,h,h,save,fetch,gap=0)
   self.assertLessEqual(s['rounds'][-1]['requests'],SLOT_CAP)
  self.assertEqual(len(s['day']['attempts']),262)
  self.assertLessEqual(len(calls),DAILY_CAP);self.assertEqual(s['day']['reserved'],DAILY_CAP)
  self.assertTrue(any(x['status']=='partial' for x in s['day']['attempts'].values()))
if __name__=='__main__':unittest.main()
