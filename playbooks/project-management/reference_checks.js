// Synthetic reference logic; no provider access or enforcement.
function ready(x){return Boolean(x.owner&&x.deps&&x.capacity&&x.fresh&&x.policy&&!x.hold&&x.holdSource&&x.tenant);}
function dispatch(x){if(!x.live||!x.tenant||!x.policy||x.revoked||x.unknown||x.consumed||x.hold||!x.trigger||!x.revision||!x.review||!x.limit||x.reservedDomain||x.risk==="PROHIBITED")return false;
if(x.mode==="SUPERVISED")return x.authority==="EXACT"&&x.serial&&x.readback&&x.stop;
if(x.mode==="CONTROLLED_AUTONOMOUS")return x.authority==="STANDING"&&x.independent&&x.atomic&&x.readback&&x.stop;
return false;}
function complete(x){return x.verified&&x.ack&&x.domain&&!x.hold&&x.revision;}
function reserve(n,requests){return requests.map(k=>{if(k<=0||k>n)return false;n-=k;return true;});}
// XFI-01 reservation lifecycle: promise only on unexpired firm capacity; release only verified unused; unknown retained.
function promise(c,now){return c.state==="firm"&&c.expiry>now&&c.remaining>0;}
function release(c,verifiedUnused){if(c.state==="unknown")return c.remaining;return Math.max(0,c.remaining-Math.min(verifiedUnused,c.remaining));}
// XFI-03 PM closure is administrative; outcome and invoice need domain evidence and contract trigger.
function close(x){return {admin:Boolean(x.evidence&&x.residualAssigned),resolved:Boolean(x.domainOutcome),invoice:Boolean(x.contractTrigger)};}
// XFI-02 Quality-owned hold: transferred or unknown custody is not confirmed contained; lift never replays.
function containment(u){return u.transferred||u.custodyUnknown?"not_confirmed_contained":"contained";}
function afterLift(x){return x.freshChecks?ready({...x,hold:false}):false;}
// XFI-04 portfolio against last approved baseline; XFI-05 evidence reuse; XFI-06 contact; XFI-07 one owner.
function portfolio(x){if(x.coverageUnknown)return "unknown";return x.cumulative>x.approvedBaseline?"executive_decision":"proceed";}
function reuse(e,i){return e.revision===i.revision&&e.scope===i.scope&&e.fresh&&e.independent;}
function chase(x){return x.purpose==="essential"?Boolean(x.qualifiedAuthority):!x.contactUnresolved&&Boolean(x.relationshipOwnerSlot);}
function packageOwner(p){return p.executionOwners.length===1;}
function forecast(x){return x.fresh&&!x.blocked&&x.owner&&x.capacity?"forecast":"unknown_or_blocked";}
function run(){const r={owner:true,deps:true,capacity:true,fresh:true,policy:true,hold:false,holdSource:true,tenant:true};
const g={live:true,tenant:true,policy:true,revoked:false,unknown:false,consumed:false,hold:false,trigger:true,revision:true,review:true,limit:true,reservedDomain:false,risk:"ROUTINE_BOUNDED",mode:"CONTROLLED_AUTONOMOUS",authority:"STANDING",independent:true,atomic:true,readback:true,stop:true};
let cases=[["ready",ready(r),true],["no owner",ready({...r,owner:false}),false],["blocked predecessor",ready({...r,deps:false}),false],["expired capacity",ready({...r,fresh:false}),false],["ack alone",ready({...r,capacity:false}),false],["eligible",dispatch(g),true]];
for(const k of ["live","tenant","policy","trigger","revision","review","limit","independent","atomic","readback","stop"])cases.push([k,dispatch({...g,[k]:false}),false]);
for(const k of ["revoked","unknown","consumed","hold","reservedDomain"])cases.push([k,dispatch({...g,[k]:true}),false]);
cases.push(["prohibited",dispatch({...g,risk:"PROHIBITED"}),false],["supervised exact",dispatch({...g,mode:"SUPERVISED",authority:"EXACT",serial:true}),true],["supervised standing",dispatch({...g,mode:"SUPERVISED",serial:true}),false],["competing writer",dispatch({...g,mode:"SUPERVISED",authority:"EXACT",serial:false}),false],["complete",complete({verified:true,ack:true,domain:true,hold:false,revision:true}),true],["false progress",complete({verified:false,ack:true,domain:true,hold:false,revision:true}),false],["ack not resolution",complete({verified:true,ack:true,domain:false,hold:false,revision:true}),false],["double reservation",JSON.stringify(reserve(5,[4,4])),JSON.stringify([true,false])],["stale forecast",forecast({fresh:false,blocked:false,owner:true,capacity:true}),"unknown_or_blocked"]);
const c={state:"firm",expiry:10,remaining:3};
cases.push(["S30 firm unexpired promise",promise(c,5),true],["S30 expired reservation no promise",promise(c,11),false],["S30 conditional no promise",promise({...c,state:"conditional"},5),false],
["S30 partial delivery releases only verified unused",release(c,1),2],["S30 unknown cancellation retained",release({...c,state:"unknown"},3),3],
["S30 task closed no invoice",close({evidence:true,residualAssigned:true,contractTrigger:false}).invoice,false],["S30 contract trigger invoice",close({evidence:true,residualAssigned:true,contractTrigger:true}).invoice,true],
["S30 reuse matching evidence",reuse({revision:2,scope:"site",fresh:true,independent:true},{revision:2,scope:"site"}),true],["S30 changed revision repeats review",reuse({revision:2,scope:"site",fresh:true,independent:true},{revision:3,scope:"site"}),false],
["S30 one execution owner",packageOwner({executionOwners:["project_delivery"]}),true],["S30 shared owner rejected",packageOwner({executionOwners:["ops","pm"]}),false],
["S31 held node not ready",ready({...r,hold:true}),false],["S31 missing hold source blocks",ready({...r,holdSource:false}),false],
["S31 transferred not confirmed contained",containment({transferred:true}),"not_confirmed_contained"],["S31 unknown custody",containment({custodyUnknown:true}),"not_confirmed_contained"],["S31 untransferred contained",containment({}),"contained"],
["S31 lift no replay",afterLift({...r,hold:true,freshChecks:false}),false],["S31 lift with fresh checks",afterLift({...r,hold:true,freshChecks:true}),true],
["S32 admin closure not resolution",close({evidence:true,residualAssigned:true,domainOutcome:false}).resolved,false],["S32 residual unassigned no closure",close({evidence:true,residualAssigned:false}).admin,false],
["S32 marketing held while contact unresolved",chase({purpose:"marketing",contactUnresolved:true,relationshipOwnerSlot:true}),false],["S32 essential notice qualified",chase({purpose:"essential",contactUnresolved:true,qualifiedAuthority:true}),true],
["S33 cumulative over baseline",portfolio({cumulative:12,approvedBaseline:10}),"executive_decision"],["S33 in mandate proceeds",portfolio({cumulative:9,approvedBaseline:10}),"proceed"],["S33 unknown coverage",portfolio({coverageUnknown:true,cumulative:1,approvedBaseline:10}),"unknown"]);
// Customer delivery route: synthetic gates only.
// Permits: [] means checked and none needed. A request is not a permit.
const permitsOk=x=>x.accessConfirmed===true&&Number.isFinite(x.visit)&&Array.isArray(x.permits)&&x.permits.every(p=>p.status==="granted"&&Number.isFinite(p.from)&&Number.isFinite(p.to)&&p.from<=x.visit&&p.to>=x.visit);
const start=x=>permitsOk(x)&&["suitable","customerReady","acceptanceAgreed","peopleReady","contactsTested","payClausesConfirmed"].every(k=>x[k]===true)&&(x.overseas===false||(x.overseas===true&&x.functionCheckPlanned===true&&x.engineeringCover===true));
const s0={suitable:true,visit:5,accessConfirmed:true,permits:[{status:"granted",from:1,to:9}],customerReady:true,acceptanceAgreed:true,peopleReady:true,contactsTested:true,payClausesConfirmed:true,overseas:false};
const VIEW={customer:["own_milestones","own_actions","open_decisions","accepted_evidence"],partner:["own_packages","site_facts","safety"]};
const share=v=>v.tested===true&&v.relationshipOwner===true&&!!VIEW[v.viewer]&&v.fields.every(f=>VIEW[v.viewer].includes(f));
const pm=(...p)=>start({...s0,permits:p}),granted={status:"granted",from:1,to:9};
cases.push(["CD7 pending permit with an expiry date blocks travel",pm({...granted,status:"requested"})||pm(granted,{...granted,status:"pending"}),false],["CD8 permit must cover the visit date",pm({...granted,to:4})||pm({...granted,from:6})||pm({status:"granted"}),false],["CD9 access must be confirmed for the visit",start({...s0,accessConfirmed:"requested"}),false],["CD11 permit needs both dates recorded",[null,"",undefined,false,"1","Unknown",NaN].some(v=>pm({...granted,from:v})||pm({...granted,to:v}))||[null,"",false,"9","Unknown"].some(v=>pm({...granted,to:v}))||pm({status:"granted",from:1,to:Infinity}),false],["CD10 granted permit, or none needed, may start",pm(granted)&&pm(),true]);
cases.push(["CD1 all start gates met",start(s0),true],["CD2 customer not ready blocks travel",start({...s0,customerReady:false}),false],["CD3 any unknown gate blocks, overseas needs function check and cover",Object.keys(s0).some(k=>start({...s0,[k]:undefined}))||start({...s0,overseas:true})||!start({...s0,overseas:true,functionCheckPlanned:true,engineeringCover:true}),false],
["CD4 tested view shared",share({viewer:"customer",tested:true,relationshipOwner:true,fields:["own_milestones"]}),true],["CD5 view with any field not on the viewer's list refused",["margin","contract_value","own_milestones","new_field"].some(f=>share({viewer:"partner",tested:true,relationshipOwner:true,fields:["site_facts",f]})),false],["CD6 untested view refused",share({viewer:"customer",relationshipOwner:true,fields:["own_milestones"]}),false]);
for(const [id,a,e] of cases)if(a!==e)throw Error(id+": "+a+" expected "+e);return cases.length;}
if(typeof module!=="undefined"&&require.main===module)console.log(run()+" synthetic POLICY_MODEL cases passed");
