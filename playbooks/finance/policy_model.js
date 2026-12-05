// Synthetic serial, in-memory model only. Boolean inputs are fixtures, not authentication.
function run(){
 const assert=(x,m)=>{if(!x)throw Error(m)};
 const state=()=>({entity:"A",epoch:2,stop:false,cap:100,realised:20,open:40,rows:new Map(),used:new Set()});
 const op=(over={})=>({id:"one",entity:"A",epoch:2,mode:"CONTROLLED_AUTONOMOUS",kind:"reserve",amount:30,currency:"GBP",actor:"executor",authority:"auth",use:"row1",type:"STANDING",expires:10,verified:true,independent:true,bound:true,eligible:true,fence:3,...over});
 function reserve(s,o,now=5){
  if(s.rows.has(o.id))return "duplicate";
  if(s.stop||o.entity!==s.entity||o.epoch!==s.epoch||!o.verified||!o.independent||!o.bound||!o.eligible||o.actor!=="executor"||o.fence!==3||o.expires<=now||o.currency!=="GBP"||!Number.isSafeInteger(o.amount)||o.amount<=0||!o.authority||!o.use||s.used.has(o.use))return "blocked";
  if(!["reserve","journal"].includes(o.kind)||!["SUPERVISED","CONTROLLED_AUTONOMOUS"].includes(o.mode)||!["EXACT","STANDING"].includes(o.type)||o.mode==="SUPERVISED"&&o.type!=="EXACT")return "blocked";
  const held=[...s.rows.values()].reduce((a,r)=>a+r.held,0);
  if(s.realised+s.open+held+o.amount>s.cap)return "blocked";
  s.rows.set(o.id,{held:o.amount,status:"reserved",epoch:o.epoch});s.used.add(o.use);return "reserved";
 }
 function dispatch(s,id,timeout){const r=s.rows.get(id);if(!r||r.status!=="reserved"||s.stop||s.epoch!==r.epoch)return "blocked";r.status=timeout?"unknown":"confirmed";return r.status}
 function settle(s,id,amount,proof){const r=s.rows.get(id);if(!r||!["unknown","confirmed"].includes(r.status)||!proof||!Number.isSafeInteger(amount)||amount<0||amount>r.held)return "blocked";s.realised+=amount;r.held=0;r.status="reconciled";return "reconciled"}
 // XFI fixtures: firm promise flag, release evidence, invoice trigger, approvals and contact are synthetic inputs, not verified sources.
 function convert(s,id,amount,firm){const r=s.rows.get(id);if(!r||r.status!=="reserved"||s.stop||s.epoch!==r.epoch||!firm||!Number.isSafeInteger(amount)||amount<=0||amount>r.held)return "blocked";r.held-=amount;s.open+=amount;return "converted"}
 function release(s,id,amount,evidence){const r=s.rows.get(id);if(!r||r.status!=="reserved"||evidence!=="verified_unused"||!Number.isSafeInteger(amount)||amount<=0||amount>r.held)return "blocked";r.held-=amount;return "released"}
 const invoice=(t={})=>t.trigger==="contract"&&t.verified===true&&t.contract==="c1"?"issued":"blocked";
 const owners={exposure:"finance",purchase:"ops_spender",contract:"contracting_owner",remedy:"cx",payment:"human_checker"};
 const authorised=(pack,needed,approvals)=>needed.every(d=>approvals.some(a=>a.decision===d&&a.by===owners[d]&&a.pack===pack.id&&a.rev===pack.rev));
 const ap=(decision,by=owners[decision],rev=3)=>({decision,by,pack:"pack1",rev});
 const contact=(c)=>c.purpose==="essential"?(c.qualified&&c.slot?"send":"blocked"):(c.owner&&c.slot&&!c.dispute&&!c.optOut?"send":"held");
 const close=(e={})=>e.fulfilment===true&&e.settlement===true?"resolved":"open";
 // One-signer route fixtures: days are business-day indices; roles, flags and decisions are synthetic inputs, not verified identities.
 const osCfg=(over={})=>({enabled:true,epoch:4,generalLimit:5000,period:20,reconDays:5,coolDays:10,lookback:250,caps:{payment:1000,run:2000,period:3000,beneficiary:1500},roles:{owner:"owner",preparer:"agent",maker:"bookkeeper",verifier:"verifier",reconciler:"accountant",reviewer:"board_member"},decision:{by:"board_member",role:"independent_board_member",epoch:4,issued:0,expiry:60,caps:{payment:1000,run:2000,period:3000,beneficiary:1500}},...over});
 const osLine=(over={})=>({payee:"s1",account:"a1",amount:500,approvedBeforeRun:true,setupDay:-100,bankChangeDay:-100,related:false,outOfCycle:false,urgent:false,manual:false,prior:[{day:-30,amount:600}],...over});
 const osRun=(lines=[osLine()],over={})=>({day:30,inCycle:true,preparer:"agent",maker:"bookkeeper",verifier:"verifier",checker:"owner",approver:"owner",lines,...over});
 const ENABLERS=["independent_board_member","qualified_finance_owner","external_adviser"];
 const posInt=x=>Number.isSafeInteger(x)&&x>0;
 function osGate(c,hist,exc,r){
  const d=c.decision,R=c.roles,REQ=["payment","run","period","beneficiary"],k=REQ;
  const exactKeys=o=>!!o&&typeof o==="object"&&Object.keys(o).length===REQ.length&&REQ.every(x=>Object.prototype.hasOwnProperty.call(o,x));
  if(!exactKeys(c.caps)||!d||!exactKeys(d.caps)||!posInt(c.generalLimit))return "bounds";
  if(!c.enabled||!d||!ENABLERS.includes(d.role)||[R.owner,R.maker,R.preparer].includes(d.by)||d.epoch!==c.epoch||!(d.issued<=r.day&&r.day<d.expiry)||d.expiry-d.issued>65)return "enablement";
  if(!k.every(x=>posInt(c.caps[x])&&c.caps[x]===d.caps[x])||!posInt(c.period)||!posInt(c.reconDays)||k.some(x=>c.caps[x]>=c.generalLimit))return "bounds";
  if(r.checker!==R.owner||r.preparer!==R.preparer||r.maker!==R.maker||r.verifier!==R.verifier||new Set([R.owner,R.preparer,R.maker,R.verifier,R.reconciler,R.reviewer]).size!==6)return "segregation";
  if(hist.some(h=>h.reconciledDay==null))return "prior unreconciled";
  if(exc.some(e=>!e.closed))return "open exception";
  return null;
 }
 function oneSigner(c,hist,exc,r){
  const g=osGate(c,hist,exc,r);if(g)return {run:"HOLD "+g,lines:r.lines.map(()=>"HOLD")};
  let runTotal=0;const paid=[];const inPeriod=h=>h.day>r.day-c.period;
  const out=r.lines.map(l=>{
   const recent=l.prior.filter(p=>p.day>r.day-c.lookback);
   if(!posInt(l.amount)||!l.approvedBeforeRun)return "HOLD approval";
   if(r.day-l.setupDay<c.coolDays||r.day-l.bankChangeDay<c.coolDays)return "HOLD cooling-off";
   if(l.related)return "HOLD related party";
   if(l.outOfCycle||l.urgent||l.manual||!r.inCycle)return "HOLD out of cycle";
   if(recent.length===0||l.amount>Math.max(...recent.map(p=>p.amount)))return "HOLD unusual";
   const all=[...hist.filter(inPeriod),...paid];
   const sameBen=all.filter(h=>h.payee===l.payee||h.account===l.account).reduce((a,h)=>a+h.amount,0);
   if(l.amount>c.caps.payment)return "HOLD payment cap";
   if(runTotal+l.amount>c.caps.run)return "HOLD run cap";
   if(all.reduce((a,h)=>a+h.amount,0)+l.amount>c.caps.period)return "HOLD period cap";
   if(sameBen+l.amount>c.caps.beneficiary)return "HOLD beneficiary cap";
   runTotal+=l.amount;paid.push({payee:l.payee,account:l.account,amount:l.amount,day:r.day});return "PAY";
  });
  return {run:"RELEASE",lines:out};
 }
 const overdue=(c,hist,today)=>hist.filter(h=>h.reconciledDay==null&&today>h.day+c.reconDays).map(h=>({line:h,implicatesOwner:true,to:c.roles.reviewer,closed:false}));
 const closeExc=(c,e,by)=>e.implicatesOwner&&(by!==c.roles.reviewer||by===c.roles.owner)?"blocked":(e.closed=true,"closed");
 const hist1=(over={})=>({payee:"s1",account:"a1",amount:600,day:25,reconciledDay:27,...over});
 const cases=[
 ["P01 within headroom",()=>reserve(state(),op())==="reserved"],
 ["P02 aggregate overspend",()=>{let s=state();return reserve(s,op())==="reserved"&&reserve(s,op({id:"two",use:"row2",amount:11}))==="blocked"}],
 ["P03 duplicate event",()=>{let s=state();reserve(s,op());return reserve(s,op())==="duplicate"&&s.rows.size===1}],
 ["P04 approval replay",()=>{let s=state();reserve(s,op());return reserve(s,op({id:"two",amount:1}))==="blocked"}],
 ["P05 stale epoch",()=>reserve(state(),op({epoch:1}))==="blocked"],
 ["P06 wrong entity",()=>reserve(state(),op({entity:"B"}))==="blocked"],
 ["P07 missing independent verifier",()=>reserve(state(),op({independent:false}))==="blocked"],
 ["P08 missing hard bound",()=>reserve(state(),op({bound:false}))==="blocked"],
 ["P09 invalid money",()=>[-1,0,NaN,Infinity,2.5].every(amount=>reserve(state(),op({amount}))==="blocked")],
 ["P10 unknown currency",()=>reserve(state(),op({currency:"XXX"}))==="blocked"],
 ["P11 L1 standing blocked",()=>reserve(state(),op({mode:"SUPERVISED"}))==="blocked"],
 ["P12 L1 exact",()=>reserve(state(),op({mode:"SUPERVISED",type:"EXACT"}))==="reserved"],
 ["P13 agent money release prohibited",()=>["payment","beneficiary","payroll","filing","investment"].every(kind=>reserve(state(),op({kind}))==="blocked")],
 ["P14 expired authority",()=>reserve(state(),op({expires:5}))==="blocked"],
 ["P15 stop after reservation",()=>{let s=state();reserve(s,op());s.stop=true;return dispatch(s,"one",false)==="blocked"}],
 ["P16 revoke after reservation",()=>{let s=state();reserve(s,op());s.epoch++;return dispatch(s,"one",false)==="blocked"}],
 ["P17 timeout retains exposure",()=>{let s=state();reserve(s,op());return dispatch(s,"one",true)==="unknown"&&dispatch(s,"one",false)==="blocked"&&s.rows.get("one").held===30&&reserve(s,op({id:"two",use:"row2",amount:11}))==="blocked"}],
 ["P18 unproven settlement blocked",()=>{let s=state();reserve(s,op());dispatch(s,"one",true);return settle(s,"one",0,false)==="blocked"&&s.rows.get("one").held===30}],
 ["P19 final verified reconciliation",()=>{let s=state();reserve(s,op());dispatch(s,"one",true);return settle(s,"one",15,true)==="reconciled"&&s.realised===35&&s.rows.get("one").held===0&&s.used.has("row1")}],
 ["P20 stale fence",()=>reserve(state(),op({fence:2}))==="blocked"],
 ["P21 unverified eligibility",()=>reserve(state(),op({eligible:false}))==="blocked"],
 ["P22 invalid authority type",()=>reserve(state(),op({type:"OTHER"}))==="blocked"],
 ["P23 oversettlement",()=>{let s=state();reserve(s,op());dispatch(s,"one",false);return settle(s,"one",31,true)==="blocked"}],
 ["P24 unauthorised actor",()=>reserve(state(),op({actor:"worker"}))==="blocked"],
 ["P25 XFI-01 partial conversion no double count",()=>{let s=state();reserve(s,op());return convert(s,"one",20,true)==="converted"&&s.open===60&&s.rows.get("one").held===10&&reserve(s,op({id:"two",use:"row2",amount:11}))==="blocked"}],
 ["P26 XFI-01 firm promise needs contracting owner and current guards",()=>{let s=state();reserve(s,op());const a=convert(s,"one",10,false);s.stop=true;return a==="blocked"&&convert(s,"one",10,true)==="blocked"&&s.rows.get("one").held===30}],
 ["P27 XFI-01 unknown cancellation or expiry retains exposure",()=>{let s=state();reserve(s,op());return ["unknown","expired","timeout",undefined].every(e=>release(s,"one",10,e)==="blocked")&&s.rows.get("one").held===30}],
 ["P28 XFI-01 release only verified unused, never accepted",()=>{let s=state();reserve(s,op());convert(s,"one",20,true);return release(s,"one",11,"verified_unused")==="blocked"&&release(s,"one",10,"verified_unused")==="released"&&s.open===60&&s.rows.get("one").held===0}],
 ["P29 XFI-03 no invoice on task state, acknowledgement or delivery proof alone",()=>[{task:"completed"},{acknowledged:true},{deliveryProof:true},{trigger:"contract",verified:false,contract:"c1"},{trigger:"contract",verified:true,contract:"c2"}].every(t=>invoice(t)==="blocked")],
 ["P30 XFI-03 invoice on verified contract trigger",()=>invoice({trigger:"contract",verified:true,contract:"c1"})==="issued"],
 ["P31 XFI-05 reservation is not purchase or payment approval",()=>{const p={id:"pack1",rev:3};return reserve(state(),op())==="reserved"&&!authorised(p,["purchase"],[ap("exposure")])&&!authorised(p,["payment"],[ap("exposure"),ap("payment","finance")])}],
 ["P32 XFI-05 one frozen pack, each authority own decision",()=>{const all=["exposure","purchase","contract"].map(d=>ap(d));return authorised({id:"pack1",rev:3},["exposure","purchase","contract"],all)&&!authorised({id:"pack1",rev:4},["exposure"],all)}],
 ["P33 XFI-06 contact arbitration",()=>contact({purpose:"chase",owner:true,slot:true,dispute:true})==="held"&&contact({purpose:"chase",owner:false,slot:true})==="held"&&contact({purpose:"essential",qualified:true,slot:true,optOut:true})==="send"&&contact({purpose:"essential",qualified:false,slot:true})==="blocked"],
 ["P34 XFI-03 administrative closure is not resolution",()=>close({task:"completed"})==="open"&&close({fulfilment:true})==="open"&&close({fulfilment:true,settlement:true})==="resolved"],
 ["P35 S30 installation: competing reservations, partial delivery, unknown cancellation",()=>{let s=state();const first=reserve(s,op());const rival=reserve(s,op({id:"two",use:"row2",amount:11}));convert(s,"one",20,true);return first==="reserved"&&rival==="blocked"&&invoice({deliveryProof:true})==="blocked"&&release(s,"one",10,"unknown")==="blocked"&&s.rows.get("one").held===10&&s.realised+s.open+s.rows.get("one").held===90&&authorised({id:"pack1",rev:3},["exposure","contract"],[ap("exposure"),ap("contract")])}],
 ["P36 S32 complaint, disputed invoice and refund collide",()=>{let s=state();const p={id:"pack1",rev:3};return contact({purpose:"chase",owner:true,slot:true,dispute:true})==="held"&&reserve(s,op({kind:"payment"}))==="blocked"&&authorised(p,["remedy","payment"],[ap("remedy"),ap("payment")])&&!authorised(p,["remedy","payment"],[ap("remedy"),ap("payment","cx")])&&close({fulfilment:true,settlement:false})==="open"}],
 ["P37 one-signer within caps, enabled, reconciled, eligible payee",()=>{const r=oneSigner(osCfg(),[hist1()],[],osRun([osLine(),osLine({payee:"s2",account:"a2",amount:400,prior:[{day:-40,amount:450}]})]));return r.run==="RELEASE"&&r.lines.every(x=>x==="PAY")}],
 ["P38 one-signer default config (blank or zero caps, disabled) unusable",()=>{const c=osCfg({enabled:false,caps:{payment:0,run:0,period:0,beneficiary:0}});const z=osCfg({caps:{payment:0,run:0,period:0,beneficiary:0},decision:{...osCfg().decision,caps:{payment:0,run:0,period:0,beneficiary:0}}});return oneSigner(c,[],[],osRun()).run!=="RELEASE"&&oneSigner(z,[],[],osRun()).run==="HOLD bounds"&&oneSigner(osCfg({reconDays:0}),[],[],osRun()).run==="HOLD bounds"}],
 ["P39 one-signer per-payment and per-run caps; cap not stricter than general limit",()=>{const big=oneSigner(osCfg(),[],[],osRun([osLine({amount:1001,prior:[{day:-30,amount:2000}]})]));const run=oneSigner(osCfg(),[],[],osRun([osLine({amount:900,prior:[{day:-30,amount:900}]}),osLine({payee:"s2",account:"a2",amount:900,prior:[{day:-30,amount:900}]}),osLine({payee:"s3",account:"a3",amount:900,prior:[{day:-30,amount:900}]})]));const loose=osCfg({generalLimit:1000});return big.lines[0]==="HOLD payment cap"&&run.lines.join()==="PAY,PAY,HOLD run cap"&&oneSigner(loose,[],[],osRun()).run==="HOLD bounds"}],
 ["P40 one-signer split payments to one beneficiary aggregate across runs, invoices and accounts",()=>{const h=[hist1({amount:900,day:22})];const a=oneSigner(osCfg(),h,[],osRun([osLine({amount:700,prior:[{day:-30,amount:900}]})]));const b=oneSigner(osCfg(),[],[],osRun([osLine({amount:800,prior:[{day:-30,amount:900}]}),osLine({payee:"s1-alias",amount:800,prior:[{day:-30,amount:900}]})]));const c=oneSigner(osCfg(),[hist1({amount:900,day:5})],[],osRun([osLine({amount:700,prior:[{day:-30,amount:900}]})]));return a.lines[0]==="HOLD beneficiary cap"&&b.lines.join()==="PAY,HOLD beneficiary cap"&&c.lines[0]==="PAY"}],
 ["P41 one-signer rolling period aggregate cap",()=>{const h=[hist1({payee:"x",account:"x",amount:1000,day:20}),hist1({payee:"y",account:"y",amount:1000,day:24}),hist1({payee:"z",account:"z",amount:600,day:26})];return oneSigner(osCfg(),h,[],osRun()).lines[0]==="HOLD period cap"}],
 ["P42 one-signer stale or expired enablement",()=>{const d=osCfg().decision;return oneSigner(osCfg({decision:{...d,expiry:30}}),[],[],osRun()).run==="HOLD enablement"&&oneSigner(osCfg({decision:{...d,epoch:3}}),[],[],osRun()).run==="HOLD enablement"&&oneSigner(osCfg({decision:{...d,expiry:70}}),[],[],osRun()).run==="HOLD enablement"&&oneSigner(osCfg({caps:{...d.caps,payment:2000}}),[],[],osRun()).run==="HOLD bounds"}],
 ["P43 one-signer enabler must be independent of owner, maker and preparer",()=>{const d=osCfg().decision;return ["owner","bookkeeper","agent"].every(by=>oneSigner(osCfg({decision:{...d,by}}),[],[],osRun()).run==="HOLD enablement")&&oneSigner(osCfg({decision:{...d,role:"finance_owner"}}),[],[],osRun()).run==="HOLD enablement"}],
 ["P44 one-signer changed or new beneficiary in cooling-off, first payment, above recent max",()=>{const r=oneSigner(osCfg(),[],[],osRun([osLine({bankChangeDay:25}),osLine({payee:"n",account:"n",setupDay:22}),osLine({payee:"f",account:"f",prior:[]}),osLine({payee:"m",account:"m",amount:700}),osLine({payee:"o",account:"o",prior:[{day:-300,amount:900}]})]));return r.lines.join()==="HOLD cooling-off,HOLD cooling-off,HOLD unusual,HOLD unusual,HOLD unusual"&&oneSigner(osCfg(),[],[],osRun([osLine({bankChangeDay:20})])).lines[0]==="PAY"}],
 ["P45 one-signer related party and out-of-cycle payments ineligible",()=>{const r=oneSigner(osCfg(),[],[],osRun([osLine({related:true}),osLine({payee:"u",account:"u",outOfCycle:true})]));return r.lines.join()==="HOLD related party,HOLD out of cycle"&&oneSigner(osCfg(),[],[],osRun([osLine()],{inCycle:false})).lines[0]==="HOLD out of cycle"}],
 ["P49 one-signer: EVERY route cap must be below the general limit (adversarial review fixture)",()=>{const caps={payment:1000,run:6000,period:7000,beneficiary:6500};const mia=osCfg({caps,decision:{...osCfg().decision,caps}});const each=["payment","run","period","beneficiary"].map(x=>{const c2={payment:1000,run:2000,period:3000,beneficiary:1500,[x]:5000};return oneSigner(osCfg({caps:c2,decision:{...osCfg().decision,caps:c2}}),[],[],osRun()).run});return oneSigner(mia,[],[],osRun()).run==="HOLD bounds"&&each.every(r=>r==="HOLD bounds")&&oneSigner(osCfg(),[],[],osRun()).run!=="HOLD bounds"}],
 ["P50 one-signer: urgent and manual payments are explicitly ineligible",()=>{const r=oneSigner(osCfg(),[],[],osRun([osLine({urgent:true}),osLine({payee:"m",account:"m",manual:true})]));return r.lines.join()==="HOLD out of cycle,HOLD out of cycle"}],
 ["P51 one-signer fails closed on missing, malformed or extra cap fields and on a missing general limit (adversarial review finding)",()=>{const base=osCfg();const variants=[];for(const x of ["payment","run","period","beneficiary"]){const c2={...base.caps};delete c2[x];variants.push(osCfg({caps:c2,decision:{...base.decision,caps:c2}}));const m={...base.caps,[x]:"1000"};variants.push(osCfg({caps:m,decision:{...base.decision,caps:m}}));}const extra={...base.caps,daily:100};variants.push(osCfg({caps:extra,decision:{...base.decision,caps:extra}}));const g={...base};delete g.generalLimit;variants.push(g);variants.push(osCfg({generalLimit:0}));variants.push(osCfg({generalLimit:"5000"}));return variants.every(v=>oneSigner(v,[],[],osRun()).run==="HOLD bounds")&&oneSigner(base,[],[],osRun()).run!=="HOLD bounds"}],
 ["P46 one-signer late reconciliation blocks next run and escalates to reviewer",()=>{const c=osCfg();const h=[hist1({reconciledDay:null,day:22})];const ex=overdue(c,h,30);return oneSigner(c,h,[],osRun()).run==="HOLD prior unreconciled"&&ex.length===1&&ex[0].to==="board_member"&&overdue(c,[hist1({reconciledDay:null,day:27})],30).length===0&&oneSigner(c,[hist1({reconciledDay:null,day:27})],[],osRun()).run==="HOLD prior unreconciled"}],
 ["P47 one-signer owner-implicated exception never self-closed; open exception blocks run",()=>{const c=osCfg();const e=overdue(c,[hist1({reconciledDay:null,day:22})],30)[0];const blockedRun=oneSigner(c,[hist1()],[e],osRun()).run==="HOLD open exception";const self=closeExc(c,e,"owner")==="blocked"&&closeExc(c,e,"bookkeeper")==="blocked"&&!e.closed;return blockedRun&&self&&closeExc(c,e,"board_member")==="closed"&&oneSigner(c,[hist1()],[e],osRun()).run==="RELEASE"}],
 ["P48 one-signer segregation: owner never prepares or keys; roles distinct",()=>{const c=osCfg();return oneSigner(c,[],[],osRun([osLine()],{preparer:"owner"})).run==="HOLD segregation"&&oneSigner(c,[],[],osRun([osLine()],{maker:"owner"})).run==="HOLD segregation"&&oneSigner(osCfg({roles:{...c.roles,reconciler:"bookkeeper"}}),[],[],osRun()).run==="HOLD segregation"&&oneSigner(c,[],[],osRun([osLine({approvedBeforeRun:false})])).lines[0]==="HOLD approval"}]
 ];for(const [name,fn] of cases)assert(fn(),name);return `${cases.length}/${cases.length} policy-model cases PASS`;
}
console.log(run());
