// Candidate reference model; not production middleware.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';
function runPolicyModel(){
  const assert=(v,n)=>{if(!v)throw Error(n);passed.push(n)};
  const passed=[];
  // This is a pure reference model over hypothetical trusted facts, not a gateway.
  const eligible=x=>{
    if(x.mode==="DISABLED/SHADOW"||x.risk==="C4"||!x.identity||!x.tenant||!x.current||x.stop||x.unknown||x.materialRisk||!x.review||!x.customerAuthority||!x.targetFresh||x.triggerConsequential)return false;
    if(x.risk==="C3"||x.hazard||x.command&& !x.allowlisted)return false;
    if(x.mode==="SUPERVISED")return x.exact&&x.unused&&x.serial&&x.readback&&x.bounded;
    if(x.mode==="CONTROLLED_AUTONOMOUS")return x.standing&&x.independent&&x.readback&&x.bounded&&(x.risk!=="C2"||x.earned);
    return false;
  };
  const base={mode:"CONTROLLED_AUTONOMOUS",risk:"C1",identity:true,tenant:true,current:true,stop:false,unknown:false,materialRisk:false,review:true,customerAuthority:true,targetFresh:true,triggerConsequential:false,hazard:false,command:false,allowlisted:false,exact:true,unused:true,serial:true,readback:true,bounded:true,standing:true,independent:true,earned:false};
  const permit=p=>eligible({...base,...p});
  assert(permit({}),"M01 bounded routine standing");
  for(const [k,v] of Object.entries({identity:false,tenant:false,current:false,stop:true,unknown:true,materialRisk:true,review:false,customerAuthority:false,targetFresh:false,triggerConsequential:true,hazard:true,independent:false,readback:false,bounded:false,standing:false}))assert(!permit({[k]:v}),"M02 deny "+k);
  assert(!permit({risk:"C3",command:true,allowlisted:true}),"M03 consequential command");
  assert(!permit({risk:"C4"}),"M04 prohibited");
  assert(!permit({command:true}),"M05 unlisted command");
  assert(permit({command:true,allowlisted:true}),"M06 allowlisted noncritical");
  assert(!permit({risk:"C2"}),"M07 no unearned novel autonomy");
  assert(permit({risk:"C2",earned:true}),"M08 earned bounded novel");
  assert(permit({mode:"SUPERVISED",standing:false,independent:false}),"M09 exact serial supervised");
  for(const k of ["exact","unused","serial","readback","bounded"])assert(!permit({mode:"SUPERVISED",[k]:false}),"M10 supervised deny "+k);
  assert(!permit({mode:"DISABLED/SHADOW"}),"M11 shadow");
  const reserve=(cap,used,pending,n)=>[cap,used,pending,n].every(Number.isSafeInteger)&&[cap,used,pending,n].every(v=>v>=0)&&n<=cap-used-pending;
  assert(reserve(100,20,40,40),"M12 bounded aggregate");
  assert(!reserve(100,20,40,41),"M13 aggregate exceed");
  assert(!reserve(100,20,40,-1),"M14 invalid amount");
  assert(!reserve(100,20,40,NaN),"M15 unknown amount");
  const retry=(state,fresh)=>state==="definitely_not_executed"&&fresh;
  assert(!retry("unknown",true),"M16 unknown no retry");
  assert(!retry("definitely_not_executed",false),"M17 stale no retry");
  assert(retry("definitely_not_executed",true),"M18 fresh eligible retry");
  const close=(verified,justified,open,ack)=>!open&&ack&&(verified?"resolved":justified?"administrative":false);
  assert(close(true,false,false,true)==="resolved","M19 verified resolution");
  assert(close(false,true,false,true)==="administrative","M20 justified not resolved");
  assert(!close(false,true,true,true),"M21 no orphaned obligation");
  assert(!close(false,false,false,true),"M22 silence not resolution");
  assert(!close(true,false,false,false),"M23 missing acknowledgement");
  // XFI reconciliation (common revision 2026-11-28): synthetic policy facts only.
  const arbiter=a=>!!(a.owner&&a.deputy&&a.deadline&&a.escalation);
  const contact=m=>{
    if(!m.slot||m.receiptUnknown)return "hold";
    if(m.purpose==="essential")return m.qualifiedAuthority?"send":"escalate";
    return m.conflict||m.optOut||!arbiter(m.arb)?"hold":"send";
  };
  const arb={owner:1,deputy:1,deadline:1,escalation:1};
  const msg=p=>contact({purpose:"discretionary",slot:true,receiptUnknown:false,conflict:false,optOut:false,qualifiedAuthority:false,arb,...p});
  assert(msg({})==="send","M24 XFI-06 arbitrated discretionary send");
  assert(msg({conflict:true})==="hold","M25 XFI-06/S32 marketing or discretionary chasing held during unresolved complaint");
  assert(msg({purpose:"essential",qualifiedAuthority:true,conflict:true})==="send","M26 XFI-06/S32 qualified contractual notice proceeds during dispute");
  assert(msg({arb:{...arb,deputy:0}})==="hold","M27 XFI-06 no named deputy");
  assert(msg({purpose:"essential",qualifiedAuthority:true,optOut:true,conflict:true,arb:{}})==="send","M28 XFI-06 essential notice despite opt-out and absent commercial owner");
  assert(msg({purpose:"essential",optOut:true,arb:{}})==="escalate","M29 XFI-06 opt-out or absent owner does not qualify essential notice");
  assert(msg({purpose:"essential",qualifiedAuthority:true,receiptUnknown:true})==="hold","M30 XFI-06 unknown prior receipt no duplicate");
  const promise=r=>r.state==="firm"&&!r.expired&&r.revisionCurrent&&r.exposureReserved&&r.remaining>=r.qty;
  const r0={state:"firm",expired:false,revisionCurrent:true,exposureReserved:true,remaining:5,qty:5};
  assert(promise(r0),"M31 XFI-01 firm commitment may be promised");
  for(const [k,v] of Object.entries({state:"conditional",expired:true,revisionCurrent:false,exposureReserved:false,remaining:3}))assert(!promise({...r0,[k]:v}),"M32 XFI-01/S30 no promise "+k);
  const release=(qty,verifiedUnused,state)=>state!=="unknown"&&state!=="accepted"&&qty<=verifiedUnused;
  assert(!release(2,2,"unknown"),"M33 XFI-01/S30 unknown cancellation retains exposure");
  assert(!release(3,2,"cancelled"),"M34 XFI-01 release only verified unused");
  assert(release(2,2,"cancelled"),"M35 XFI-01 verified unused released");
  const done=e=>e.fulfilment==="confirmed"&&e.settlement==="confirmed"&&!e.residual;
  assert(!done({fulfilment:"confirmed",settlement:"accepted",residual:false}),"M36 XFI-03/S32 provider acceptance not settlement");
  assert(!done({fulfilment:"confirmed",settlement:"confirmed",residual:true}),"M37 XFI-03/S30 partial delivery stays open");
  assert(done({fulfilment:"confirmed",settlement:"confirmed",residual:false}),"M38 XFI-03 evidenced remedy outcome");
  const owns={payment:"finance",dispatch:"ops",liability:"legal"};
  const approved=(digest,need,apps)=>need.every(d=>apps.some(a=>a.decision===d&&a.by===owns[d]&&a.digest===digest));
  const apps=[{decision:"payment",by:"finance",digest:"i1"},{decision:"dispatch",by:"ops",digest:"i1"}];
  assert(approved("i1",["payment","dispatch"],apps),"M39 XFI-05/S32 one intent, each authority its own decision");
  assert(!approved("i1",["payment"],[{decision:"payment",by:"cx",digest:"i1"}]),"M40 XFI-05/S32 CX cannot approve payment");
  assert(!approved("i2",["payment","dispatch"],apps),"M41 XFI-05 changed intent invalidates approval");
  const reuse=(ev,n)=>ev.revision===n.revision&&ev.scope===n.scope&&ev.fresh&&ev.competent&&ev.independent;
  assert(reuse({revision:"r1",scope:"s",fresh:1,competent:1,independent:1},{revision:"r1",scope:"s"}),"M42 XFI-05 matching review evidence reused");
  assert(!reuse({revision:"r1",scope:"s",fresh:1,competent:1,independent:1},{revision:"r2",scope:"s"}),"M43 XFI-05 different revision needs review");
  const handoff=h=>h.holdSource==="current"&&!(h.inHoldScope&&!h.separable);
  assert(!handoff({holdSource:"current",inHoldScope:true,separable:false}),"M44 XFI-02/S31 held unit not replaced or returned");
  assert(!handoff({holdSource:"stale",inHoldScope:false}),"M45 XFI-02/S31 stale hold source blocks");
  assert(handoff({holdSource:"current",inHoldScope:false}),"M46 XFI-02 separable out-of-scope work proceeds");
  const containment=(transferred,custodyKnown,evidence)=>!transferred&&custodyKnown&&evidence?"contained":"not_confirmed_contained";
  assert(containment(true,true,true)==="not_confirmed_contained","M47 XFI-02/S31 transferred units not claimed contained");
  assert(containment(false,false,true)==="not_confirmed_contained","M48 XFI-02 unknown custody not contained");
  assert(containment(false,true,false)==="not_confirmed_contained","M49 XFI-02 acknowledged hold alone not containment");
  const afterLift=blocked=>blocked.map(()=>"fresh_checks");
  assert(afterLift(["a1"]).every(s=>s==="fresh_checks"),"M50 XFI-02 lift never replays");
  const nowOk=p=>p.cxConfirmed&&p.bauIncidentCovered&&p.withinBaseline;
  const needsDecision=w=>!w.inMandate||!w.withinBaseline;
  assert(!nowOk({cxConfirmed:false,bauIncidentCovered:true,withinBaseline:true}),"M51 XFI-04/S33 no Now without CX capacity confirmation");
  assert(needsDecision({inMandate:true,withinBaseline:false}),"M52 XFI-04/S33 cumulative excess needs explicit trade-off");
  assert(!needsDecision({inMandate:true,withinBaseline:true}),"M53 XFI-04/S33 ordinary in-mandate work no fresh approval");
  const oneOwner=ws=>ws.every(w=>w.owners.length===1);
  assert(oneOwner([{owners:["delivery"]},{owners:["cx"]}]),"M54 XFI-07 one accountable owner per work package");
  assert(!oneOwner([{owners:["cx","delivery"]}]),"M55 XFI-07 duplicate installation ownership rejected");
  // R10 and R11: synthetic facts for the new templates' stop conditions.
  const people=(perHour,minutes,occupancy)=>[perHour,minutes,occupancy].every(Number.isFinite)&&perHour>=0&&minutes>0&&occupancy>0&&occupancy<=1?Math.ceil(perHour*minutes/60/occupancy-1e-9):null;
  const promiseLevel=s=>s.needed!==null&&s.availableOnLeaveDay>=s.needed&&s.dependenciesAgreed===true&&s.contractingApproval===true;
  assert(people(8,12,0.8)===2&&people(8,12,0)===null,"M56 R10 peak workload floor, invalid input is unknown");
  assert(!promiseLevel({needed:2,availableOnLeaveDay:1,dependenciesAgreed:true,contractingApproval:true}),"M57 R10 no promise without cover on a leave day");
  assert(promiseLevel({needed:2,availableOnLeaveDay:2,dependenciesAgreed:true,contractingApproval:true})&&!promiseLevel({needed:null,availableOnLeaveDay:9,dependenciesAgreed:true,contractingApproval:true}),"M58 R10 promise needs known workload and approval");
  const NOTICE={terms:["legal","cx","recipientsDefined","leaveRouteShown"],renewal:["legal","cx","gtm","finance","recipientsDefined","leaveRouteShown"],price:["legal","cx","gtm","finance","recipientsDefined","leaveRouteShown","fixedPriceClauseExcluded"]};
  const notice=n=>!!NOTICE[n.kind]&&NOTICE[n.kind].every(k=>n[k]===true);
  const full=kind=>({kind,...Object.fromEntries(NOTICE[kind].map(k=>[k,true]))});
  assert(Object.keys(NOTICE).every(kind=>notice(full(kind))&&NOTICE[kind].every(k=>!notice({...full(kind),[k]:undefined})&&!notice({...full(kind),[k]:false})))&&!notice({...full("price"),kind:undefined}),"M59 R11 each kind of notice held while any of its approvals or checks is missing");
  const reviewerOk=r=>!!r.reviewer&&!!r.handler&&r.reviewer!==r.handler&&r.reviewerType==="person";
  assert(reviewerOk({reviewer:"a",handler:"b",reviewerType:"person"})&&!reviewerOk({reviewer:"a",handler:"a",reviewerType:"person"})&&!reviewerOk({reviewer:"x",handler:"b",reviewerType:"agent"})&&!reviewerOk({reviewer:"a",reviewerType:"person"}),"M60 R10 final quality score by a person who did not handle the case");
  return passed;
}
function verifyPackage(){
 const root=path.dirname(fileURLToPath(import.meta.url));
 const manifest={};
 for(const row of fs.readFileSync(path.join(root,'MANIFEST.sha256'),'utf8').trimEnd().split('\n')){
  const m=/^([a-f0-9]{64})  (.+)$/.exec(row);
  if(!m||Object.hasOwn(manifest,m[2]))throw Error('bad manifest row '+row);
  manifest[m[2]]=m[1];
 }
 // The release build adds these beside the package; they are not in its manifest.
 const added=['LICENSE','LICENSING.md','DISCLAIMER.md','LICENSES/Apache-2.0.txt','SOURCE.txt'];
 // Walk the whole package tree; every entry must be a regular file or directory (no symlinks, devices or sockets).
 const walk=(dir,rel)=>fs.readdirSync(dir).flatMap(n=>{
  const p=path.join(dir,n),r=rel?rel+'/'+n:n,st=fs.lstatSync(p);
  if(st.isSymbolicLink())throw Error('non-regular file '+r);
  if(st.isDirectory())return walk(p,r);
  if(!st.isFile())throw Error('non-regular file '+r);
  return [r];
 });
 const all=walk(root,'');
 // It also adds shared recipes, exactly those in RECIPES.sha256, which the manifest covers. In a release copy (SOURCE.txt
 // or a RECIPES folder present) every listed recipe must be here with its SHA-256, and no other recipe file may be.
 const pinned=fs.readFileSync(path.join(root,'RECIPES.sha256'),'utf8').trimEnd().split('\n').map(r=>{const m=/^([a-f0-9]{64}) {2}(recipes\/[A-Za-z0-9_.\/-]+)$/.exec(r);if(!m||m[2].split('/').includes('..'))throw Error('bad RECIPES.sha256 row');return [m[2],m[1]];});
 const release=all.includes('SOURCE.txt')||all.some(n=>n.startsWith('RECIPES/'));
 // RECIPES.sha256 names each recipe as in the repository (recipes/...); the ZIP holds the folder as RECIPES/.
 const recipes=new Map(release?pinned.map(([n,s])=>['RECIPES/'+n.slice('recipes/'.length),s]):[]);
 for(const [name,sum] of recipes){
  if(!all.includes(name)||crypto.createHash('sha256').update(fs.readFileSync(path.join(root,name))).digest('hex')!==sum)throw Error('recipe missing or changed '+name);
 }
 const files=all.filter(n=>n!=='MANIFEST.sha256'&&!added.includes(n)&&!recipes.has(n)).sort();
 if(JSON.stringify(files)!==JSON.stringify(Object.keys(manifest).sort()))throw Error('missing or extra files');
 for(const name of files){
  const p=path.join(root,...name.split('/'));
  const bytes=fs.readFileSync(p);
  const hash=crypto.createHash('sha256').update(bytes).digest('hex');
  if(hash!==manifest[name])throw Error('checksum '+name);
 }
 const profile=JSON.parse(fs.readFileSync(path.join(root,'PROFILE.template.json'),'utf8'));
 if(Object.keys(profile.routes).length!==11||Object.values(profile.routes).some(r=>r.external_writes!==false||r.mode!=='DISABLED/SHADOW'||r.autonomy!=='L0'||r.authority_ref!==null)||profile.host_reboot||profile.remote_command_allowlist.length||profile.coverage.verified)throw Error('unsafe defaults');
 // Practitioner layer: every route names its templates, every link resolves, every template is used and complete.
 const routes=fs.readFileSync(path.join(root,'ROUTES.md'),'utf8').split(/^### /m).filter(b=>/^R\d+ /.test(b));
 if(routes.length!==11)throw Error('expected routes R1 to R11');
 const linked=new Set();
 for(const b of routes){
  const line=b.split('\n').find(l=>l.startsWith('Forms:'));
  if(!line)throw Error('route without Forms line: '+b.split(' ')[0]);
  for(const m of line.matchAll(/\]\((FORMS\/[A-Z0-9_]+\.md)\)/g)){if(!files.includes(m[1]))throw Error('broken form link '+m[1]);linked.add(m[1]);}
 }
 const sections=['Purpose','When to use (and when not)','Inputs and evidence','Template','How an agent runs it','Quality checklist','Worked example','Common mistakes'];
 const templates=files.filter(f=>/^FORMS\/(?!README\.md$)[A-Z0-9_]+\.md$/.test(f));
 for(const t of templates){
  if(!linked.has(t))throw Error('form not linked from any route '+t);
  const text=fs.readFileSync(path.join(root,...t.split('/')),'utf8');
  for(const h of sections)if(!text.includes('\n## '+h+'\n'))throw Error('form '+t+' missing section '+h);
  if(!/\*Fictional example\./.test(text))throw Error('worked example not labelled fictional '+t);
 }
 for(const f of files.filter(f=>/\.(md|json|mjs)$/.test(f)))if(/[\u2013\u2014]/.test(fs.readFileSync(path.join(root,...f.split('/')),'utf8')))throw Error('en or em dash in '+f);
 console.log('PACKAGE PASS: '+files.length+' file checksums, disabled defaults, '+templates.length+' templates linked and complete');
}
if(process.argv.includes('--package'))verifyPackage();
else {const results=runPolicyModel();console.log(results.join('\n'));console.log('POLICY_MODEL PASS: '+results.length+' assertions');}
