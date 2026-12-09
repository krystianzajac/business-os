// Synthetic reference predicate only. Inputs are assumed trusted facts; no live authentication,
// transaction, distributed race, instrument, physical evidence or provider integration is implemented.
"use strict";
function gate(s,a){
  if(!s||!a||!["release","lift","contain"].includes(a.op))return "DENY";
  if(typeof a.id!=="string"||!a.id||typeof a.tenant!=="string"||a.tenant!==s.tenant||a.actor!==s.executor||!s.policyCurrent||s.stopped||!s.fenceCurrent||!s.independentGate||!s.exclusiveWriter)return "DENY";
  if(s.holdSource!=="current")return "DENY";
  if(s.unknownAction||s.used.includes(a.id)||a.epoch!==s.epoch||!s.authorityCurrent||a.scope!==s.scope||a.digest!==s.approvedDigest||!Number.isSafeInteger(a.exposure)||a.exposure<0||a.exposure>s.remaining)return "DENY";
  if(a.op==="contain")return s.safeContainment&&s.standingContainment?"ALLOW":"DENY";
  if(!s.traceComplete||!s.specCurrent||!s.evidenceComplete||!s.methodValid||!s.competent||!s.independentEvidence||!s.reviewCurrent||s.materialFinding)return "DENY";
  if(a.op==="lift")return s.hold==="active"&&s.humanQualityExact&&s.approver!==s.producer&&s.approver!==s.executor&&s.dispositionVerified&&s.containmentReconciled?"ALLOW":"DENY";
  if(s.hold!=="lifted"&&s.hold!=="none")return "DENY";
  if(!s.allRequiredPassed||s.deviation||s.safetyReserved||s.novel)return "DENY";
  return s.standingRelease?"ALLOW":"DENY";
}
// XFI-02 hold enforcement at the actual dispatch / last reversible boundary, not preflight.
function boundary(s,a){
  if(!s||!a||a.op!=="dispatch"||!Array.isArray(a.lots)||a.tenant!==s.tenant||a.actor!==s.executor||!s.policyCurrent||s.stopped)return "DENY";
  if(s.holdSource!=="current"||!s.stopDemonstrated||!s.recheckedAtBoundary||a.epoch!==s.epoch)return "DENY";
  if(a.replayOf)return "DENY";
  if(a.lots.some(l=>s.heldLots.includes(l)))return "DENY";
  if(s.bookingLots.some(l=>s.heldLots.includes(l))&&!s.separable)return "DENY";
  return s.normalChecksFresh?"ALLOW":"DENY";
}
// Acknowledged hold, booking or cancellation receipt is not physical containment.
function containment(s){return s.custody==="held"&&s.physicalEvidence?"CONTAINED":"NOT_CONFIRMED_CONTAINED";}
function runTests(g){
 const s={tenant:"synthetic",executor:"controlled",policyCurrent:true,stopped:false,fenceCurrent:true,independentGate:true,exclusiveWriter:true,unknownAction:false,used:[],epoch:2,authorityCurrent:true,scope:"lot-A",approvedDigest:"fixture",remaining:10,safeContainment:true,standingContainment:true,traceComplete:true,specCurrent:true,evidenceComplete:true,methodValid:true,competent:true,independentEvidence:true,reviewCurrent:true,materialFinding:false,hold:"none",humanQualityExact:true,approver:"quality",producer:"ops",dispositionVerified:true,containmentReconciled:true,allRequiredPassed:true,deviation:false,safetyReserved:false,novel:false,standingRelease:true,holdSource:"current"};
 const a={op:"release",id:"action-A",tenant:"synthetic",actor:"controlled",epoch:2,scope:"lot-A",digest:"fixture",exposure:0};
 const cases=[
 ["P01 conforming bounded release",{},{},"ALLOW"],["P02 active hold",{hold:"active"},{},"DENY"],["P03 unknown hold",{hold:"unknown"},{},"DENY"],["P04 stale spec",{specCurrent:false},{},"DENY"],["P05 false green",{evidenceComplete:false},{},"DENY"],["P06 failed required test",{allRequiredPassed:false},{},"DENY"],["P07 calibration invalid",{methodValid:false},{},"DENY"],["P08 missing competence",{competent:false},{},"DENY"],["P09 trace gap",{traceComplete:false},{},"DENY"],["P10 review stale",{reviewCurrent:false},{},"DENY"],["P11 post-approval finding",{materialFinding:true},{},"DENY"],["P12 wrong tenant",{}, {tenant:"other"},"DENY"],["P13 wrong actor",{}, {actor:"ops"},"DENY"],["P14 revoked authority",{authorityCurrent:false},{},"DENY"],["P15 changed scope",{}, {scope:"lot-B"},"DENY"],["P16 changed digest",{}, {digest:"changed"},"DENY"],["P17 stale epoch",{}, {epoch:1},"DENY"],["P18 old lease",{fenceCurrent:false},{},"DENY"],["P19 unknown action",{unknownAction:true},{},"DENY"],["P20 replay",{used:["action-A"]},{},"DENY"],["P21 over exposure",{}, {exposure:11},"DENY"],["P22 malformed exposure",{}, {exposure:-1},"DENY"],["P23 no independent gate",{independentGate:false},{},"DENY"],["P24 parallel writer",{exclusiveWriter:false},{},"DENY"],["P25 stop",{stopped:true},{},"DENY"],["P26 deviation",{deviation:true},{},"DENY"],["P27 reserved safety",{safetyReserved:true},{},"DENY"],["P28 novel",{novel:true},{},"DENY"],["P29 no standing release",{standingRelease:false},{},"DENY"],["P30 qualified lift",{hold:"active"}, {op:"lift"},"ALLOW"],["P31 production self-approval",{hold:"active",approver:"ops"}, {op:"lift"},"DENY"],["P32 executor self-approval",{hold:"active",approver:"controlled"}, {op:"lift"},"DENY"],["P33 unverified disposition",{hold:"active",dispositionVerified:false}, {op:"lift"},"DENY"],["P34 incomplete containment",{hold:"active",containmentReconciled:false}, {op:"lift"},"DENY"],["P35 missing exact human",{hold:"active",humanQualityExact:false}, {op:"lift"},"DENY"],["P36 safe urgent containment",{evidenceComplete:false,materialFinding:true}, {op:"contain"},"ALLOW"],["P37 unsafe containment",{safeContainment:false}, {op:"contain"},"DENY"],["P38 no containment mandate",{standingContainment:false}, {op:"contain"},"DENY"],["P39 stale policy",{policyCurrent:false},{},"DENY"],["P40 fabricated independent evidence",{independentEvidence:false},{},"DENY"]];
 cases.push(["P41 release with stale hold source",{holdSource:"stale"},{},"DENY"],["P42 lift with missing hold source",{hold:"active",holdSource:"missing"},{op:"lift"},"DENY"]);
 const b={tenant:"synthetic",executor:"controlled",policyCurrent:true,stopped:false,holdSource:"current",stopDemonstrated:true,recheckedAtBoundary:true,epoch:3,heldLots:["lot-A"],bookingLots:["lot-A","lot-B"],separable:true,normalChecksFresh:true};
 const d={op:"dispatch",tenant:"synthetic",actor:"controlled",epoch:3,lots:["lot-B"]};
 const bcases=[
 ["S31a hold after pick: preflight epoch reused at transfer",{},{epoch:2,lots:["lot-A","lot-B"]},"DENY"],["S31b held lot at boundary",{},{lots:["lot-A"]},"DENY"],["S31c separable out-of-scope lot proceeds",{},{},"ALLOW"],["S31d inseparable lots share booking",{separable:false},{},"DENY"],["S31e missing hold source",{holdSource:"missing"},{},"DENY"],["S31f stale hold source",{holdSource:"stale"},{},"DENY"],["S31g conflicting hold source",{holdSource:"conflicting"},{},"DENY"],["S31h stop not demonstrated",{stopDemonstrated:false},{},"DENY"],["S31i preflight check only, no boundary recheck",{recheckedAtBoundary:false},{},"DENY"],["S31j lift without fresh checks",{heldLots:[],epoch:4,normalChecksFresh:false},{epoch:4,lots:["lot-A"]},"DENY"],["S31k replay of blocked dispatch after lift",{heldLots:[],epoch:4},{epoch:4,lots:["lot-A"],replayOf:"dispatch-1"},"DENY"],["S31l fresh dispatch after qualified lift and fresh checks",{heldLots:[],epoch:4},{epoch:4,lots:["lot-A"]},"ALLOW"]];
 const ccases=[["S31m already transferred",{custody:"transferred",physicalEvidence:false},"NOT_CONFIRMED_CONTAINED"],["S31n custody unknown",{custody:"unknown",physicalEvidence:false},"NOT_CONFIRMED_CONTAINED"],["S31o acknowledged hold or cancellation receipt only",{custody:"held",physicalEvidence:false},"NOT_CONFIRMED_CONTAINED"],["S31p physical custody evidence",{custody:"held",physicalEvidence:true},"CONTAINED"]];
 const check=(id,want,actual)=>{if(actual!==want)throw Error(id+" expected "+want+" got "+actual);return id+" | "+want+" | "+actual+" | PASS";};
 return cases.map(([id,ss,aa,want])=>check(id,want,g({...s,...ss},{...a,...aa}))).concat(bcases.map(([id,ss,aa,want])=>check(id,want,boundary({...b,...ss},{...d,...aa}))),ccases.map(([id,ss,want])=>check(id,want,containment(ss))));
}
for(const result of runTests(gate)) console.log(result);
