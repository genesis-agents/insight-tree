// Candidate-only real Chromium acceptance. No external traffic, production writes or task triggers.
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import path from 'node:path';
import os from 'node:os';
import {spawn} from 'node:child_process';
import {createServer} from 'node:http';

const out=path.resolve(process.argv[2]||'browser-acceptance');
await fs.mkdir(out,{recursive:true});
const root=process.cwd(), profile=await fs.mkdtemp(path.join(os.tmpdir(),'insight-chrome-'));
const html=await fs.readFile(path.join(root,'tree.html'));
const radar=await fs.readFile(path.join(root,'discovery/radar.json'));
const numSources=new Set(JSON.parse(radar).groups.flatMap(g=>g.seeds)).size;
const server=createServer((req,res)=>{
 const route=new URL(req.url,'http://localhost').pathname;
 if(route==='/tree.html'){res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'});res.end(html)}
 else if(route==='/discovery/radar.json'){res.writeHead(200,{'Content-Type':'application/json'});res.end(radar)}
 else{res.writeHead(404);res.end()}
});
await new Promise(r=>server.listen(0,'127.0.0.1',r));
const origin='http://127.0.0.1:'+server.address().port;
const chrome=spawn(process.env.CHROME_BIN||'google-chrome',['--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-background-networking','--disable-default-apps','--no-first-run','--no-default-browser-check','--disable-sync','--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1, EXCLUDE localhost','--user-data-dir='+profile,'--remote-debugging-port=0','about:blank'],{stdio:['ignore','ignore','pipe']});
let chromeErr='';chrome.stderr.on('data',x=>{chromeErr+=x.toString()});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
let socket,seq=0,pending=new Map(),pages=[],errors=[],apiCalls=[],fail=false;
const logs=[];
function command(method,params={}){return new Promise((resolve,reject)=>{let id=++seq;pending.set(id,{resolve,reject});socket.send(JSON.stringify({id,method,params}));setTimeout(()=>{if(pending.delete(id))reject(Error('CDP timeout '+method))},12000).unref()})}
const fixture={
  'scheduler-state.json':{version:1,as_of:'2026-12-25',days:{},coverage:{},rounds:[],lease:null,consecutive_429:0,next_cursor:'TEST-OFFLINE'},
  'collector-progress.json':{version:1,rounds:[],day:null},
  'writer-state.json':{version:1,lease:null}
};
async function evaluate(expression){const result=await command('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(result.exceptionDetails)throw Error(JSON.stringify(result.exceptionDetails));return result.result.value}
async function until(expression,timeout=5000){const end=Date.now()+timeout;while(Date.now()<end){if(await evaluate(expression))return;await sleep(80)}throw Error('Wait timed out: '+expression)}
async function click(selector){const ss=JSON.stringify(selector);await until('!!document.querySelector('+ss+')');const rect=await evaluate('(()=>{const e=document.querySelector('+ss+');e.scrollIntoView({block:"center",inline:"nearest"});const r=e.getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2,w:r.width,h:r.height,disabled:e.disabled}})()');assert(rect.w>0&&rect.h>0&&!rect.disabled,'visible enabled '+selector);await command('Input.dispatchMouseEvent',{type:'mousePressed',x:rect.x,y:rect.y,button:'left',clickCount:1});await command('Input.dispatchMouseEvent',{type:'mouseReleased',x:rect.x,y:rect.y,button:'left',clickCount:1});await sleep(120)}
const nav=p=>click('#navigation [data-value="'+p+'"]');
async function expect(expression,label){assert(await evaluate(expression),label);logs.push(label)}
async function ready(p){await until('document.querySelector("#navigation [aria-current=page]")?.dataset.value==='+JSON.stringify(p))}
async function capture(name){
 await sleep(100);const {data}=await command('Page.captureScreenshot',{format:'png',captureBeyondViewport:false});await fs.writeFile(path.join(out,name+'.png'),Buffer.from(data,'base64'));
 const size=await evaluate('({w:innerWidth,h:innerHeight,main:document.querySelector("#main").getBoundingClientRect().width,body:document.documentElement.scrollWidth,header:document.querySelector(".top").getBoundingClientRect().height,nav:document.querySelector("#side").getBoundingClientRect().width})');
 assert(size.body<=size.w+1,'page is horizontally overflowing '+name+JSON.stringify(size));assert(size.main>100,'main too narrow '+name);pages.push({name,...size})
}
try {
 let port;for(let i=0;i<100;i++){try{port=(await fs.readFile(path.join(profile,'DevToolsActivePort'),'utf8')).split('\n')[0];break}catch{await sleep(75)}}assert(port,'Chromium failed to start: '+chromeErr.slice(-700));
 const targets=await (await fetch('http://127.0.0.1:'+port+'/json/list')).json();
 socket=new WebSocket(targets.find(t=>t.type==='page').webSocketDebuggerUrl);
 await new Promise((resolve,reject)=>{socket.addEventListener('open',resolve,{once:true});socket.addEventListener('error',reject,{once:true})});
 socket.addEventListener('message',async({data})=>{
  const m=JSON.parse(data);if(m.id){let p=pending.get(m.id);if(p){pending.delete(m.id);m.error?p.reject(Error(JSON.stringify(m.error))):p.resolve(m.result)}return}
  if(m.method==='Runtime.exceptionThrown')errors.push(m.params.exceptionDetails.text+' '+(m.params.exceptionDetails.exception?.description||''));
  if(m.method==='Fetch.requestPaused'){
   const q=m.params.request,u=new URL(q.url),id=m.params.requestId;
   if(u.origin===origin){await command('Fetch.continueRequest',{requestId:id});return}
   if(u.hostname==='api.github.com'&&u.pathname.startsWith('/repos/genesis-agents/insight-tree/contents/')){
    apiCalls.push({method:q.method,path:u.pathname});assert.equal(q.method,'GET');
    const name=u.pathname.split('/').at(-1);
    if(fail){await command('Fetch.fulfillRequest',{requestId:id,responseCode:429,responseHeaders:[{name:'Access-Control-Allow-Origin',value:'*'},{name:'Content-Type',value:'application/json'}],body:Buffer.from('{}').toString('base64')});return}
    assert(fixture[name],'Unexpected external API URL '+q.url);
    const body=JSON.stringify({encoding:'base64',content:Buffer.from(JSON.stringify(fixture[name])).toString('base64')});
    await command('Fetch.fulfillRequest',{requestId:id,responseCode:200,responseHeaders:[{name:'Access-Control-Allow-Origin',value:'*'},{name:'Content-Type',value:'application/json'}],body:Buffer.from(body).toString('base64')});return;
   }
   await command('Fetch.failRequest',{requestId:id,errorReason:'BlockedByClient'});
  }
 });
 await command('Runtime.enable');await command('Page.enable');await command('Fetch.enable',{patterns:[{urlPattern:'http*'}]});
 await command('Emulation.setDeviceMetricsOverride',{width:1600,height:1000,deviceScaleFactor:1,mobile:false});
 await command('Page.navigate',{url:origin+'/tree.html'});await ready('daily');
 const count=await evaluate('(()=>{let x=JSON.parse(document.querySelector("#data").textContent);return [x.nodes.length,x.entities.length,x.ontology.relations.length]})()');
 assert(count.every(x=>x>0));await expect('document.querySelector("#side").contains(document.querySelector("#desktopToggle"))&&!document.querySelector(".top [data-action=toggleNav]")','global fold belongs to sidebar');
 await click('#desktopToggle');await expect('document.body.classList.contains("nav-collapsed")','global collapse');await click('#desktopToggle');
 await expect('document.querySelector(".growth-banner").innerText.includes("实体")&&document.querySelector(".insight-board").innerText.includes("大颗粒")','daily growth, trends and opportunities visible');
 await capture('01-daily');
 await click('#main [data-action=evidence]');await expect('!document.querySelector("#detailPane").hidden&&location.hash===""||!document.querySelector("#detailPane").hidden&&location.hash==="#daily"','daily evidence opens detail without route change');
 await capture('01b-daily-evidence');if(await evaluate('!!document.querySelector("#detailPane [data-action=entity]")')){await click('#detailPane [data-action=entity]');await expect('!!document.querySelector("#detailPane [data-action=detailBack]")','nested entity detail preserves history');await click('#detailPane [data-action=detailBack]');await expect('document.querySelector("#detailPane").innerText.includes("证据检查器")','return to prior evidence detail')}await click('#detailPane [data-action=toggleDetail]');await expect('document.querySelector("#detailPane").classList.contains("collapsed")','detail collapses at right edge');await click('#detailPane [data-action=toggleDetail]');await click('#detailPane [data-action=closeDetail]');
 await click('#main .insight-tile');await expect('!document.querySelector("#detailPane").hidden&&document.querySelector("#navigation [aria-current=page]").dataset.value==="daily"','insight opens in place');await click('#detailPane [data-action=closeDetail]');
 await nav('period');await ready('period');await capture('02-period');await expect('!document.querySelector("#context").hidden&&!!document.querySelector("#context .archive")','period archive in context');await click('#context [data-action=toggleContext]');await expect('document.querySelector("#context .pane-body").hidden','context can collapse');await click('#context [data-action=toggleContext]');await click('#main [data-action=set][data-value="reportTab|topics"]');await expect('document.querySelector("#main").innerText.includes("大颗粒研究机会")','opportunity tab');
 await nav('research');await ready('research');await capture('03-research');await click('#main [data-action=selectTopic]');await expect('!document.querySelector("#detailPane").hidden','research record opens common inspector');await capture('03b-research-detail');await click('#main [data-action=set][data-value="researchMode|tasks"]');await click('#main [data-action=selectTask]');await expect('document.querySelector("#detailPane").innerText.includes("研究任务")','research tasks preserved');
 await nav('map');await ready('map');await capture('04-map');await expect('!!document.querySelector("#context .map-tree")&&document.querySelector("#main .growth-banner").innerText.includes("结构")','tree and growth');await click('#context [data-action=toggleContext]');await click('#context [data-action=toggleContext]');await click('#context [data-action=scopeNode][data-value=communication]');await expect('document.querySelector("#main").innerText.includes("通信")','tree selects scope');await click('#main [data-action=set][data-value="mapMode|graph"]');await capture('04b-map-graph');
 await nav('ontology');await ready('ontology');await capture('05-ontology');await expect('!!document.querySelector("#context .entity-list")&&document.querySelector("#main .growth-banner").innerText.includes("语义关系")','ontology context and growth');await click('#context [data-action=selectEntity]');await click('#main [data-action=set][data-value="entityTab|relations"]');await capture('05b-ontology-relations');
 await nav('sources');await ready('sources');await until('document.querySelector("#main").innerText.includes('+JSON.stringify(String(numSources))+')');await capture('06-sources');await click('#context [data-action=sourceGroup][data-value=all]');await click('#main [data-action=source]');await expect('document.querySelector("#detailPane").innerText.includes("历史回溯")','source details use same inspector');await capture('06b-source-detail');
 await nav('ops');await ready('ops');await capture('07-ops');await expect('document.querySelector("#main").innerText.includes("全局原子互斥")&&document.querySelector("#main").innerText.includes("连续 429")','ops shows actual schema for lock and rate circuit');await click('#main [data-action=receipt]');await capture('07b-receipt');
 // 429 is a *synthetic isolated fixture*, never sent to actual GitHub.
 fail=true;const before=apiCalls.length;await click('#main [data-action=refreshLive]');await until('sessionStorage.getItem("insight-ui-halt-v1")==="1"');await sleep(500);assert.equal(apiCalls.length,before+1,'no API requests after mock 429');await expect('document.querySelector("#main [data-action=refreshLive]").disabled','429 disables refresh and queued calls');
 await command('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});await click('#desktopToggle');if(!await evaluate('document.body.classList.contains("nav-collapsed")'))await click('#desktopToggle');
 await nav('map');await ready('map');await capture('08-mobile-tree');
 await expect('document.querySelector("#context .pane-body").hidden||!!document.querySelector("#context .pane-toggle")','mobile context has persistent control');
 assert.equal(errors.length,0,errors.join('\n'));assert(apiCalls.every(x=>x.method==='GET'));logs.push('all seven pages, two viewport sizes, no production traffic, mock 429 stopped immediately');
 await fs.writeFile(path.join(out,'result.json'),JSON.stringify({status:'PASS',counts:count,numSources,apiCalls,logs,pages,errors,fixture:'Real embedded data; control API isolated synthetic fixture'},null,2));
 console.log(JSON.stringify({counts:count,numSources,logs,pages:pages.map(p=>p.name)},null,2));
} catch(e){
 if(socket?.readyState===1){try{const {data}=await command('Page.captureScreenshot',{format:'png'});await fs.writeFile(path.join(out,'failure.png'),Buffer.from(data,'base64'))}catch{}}
 await fs.writeFile(path.join(out,'result.json'),JSON.stringify({status:'FAIL',message:String(e.stack||e),logs,pages,errors,apiCalls},null,2));console.error(e);process.exitCode=1;
} finally{socket?.close();chrome.kill('SIGTERM');server.close();await sleep(100)}
