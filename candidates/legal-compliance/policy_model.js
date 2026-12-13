// Legal and compliance v1.0.0-rc.1 candidate: synthetic, serial, in-memory reference model.
// Fixtures (booleans, strings, numbers) stand in for authenticated sources; they are not proof.
// It encodes routing rules, not law. No dependencies, no network, no file writes. Run: node policy_model.js
"use strict";
const BINDING = new Set(["sign", "file", "accept_terms", "waive", "settle", "admit", "legal_notice", "disclose", "represent"]);

// Binding acts: agents never; humans only as authorised signatory, on the frozen version, after qualified review.
function act(a, actor, ctx) {
  if (ctx.stop || actor.revoked) return "blocked";
  if (a.entity !== ctx.entity || a.epoch !== ctx.epoch) return "stale_or_wrong_entity";
  if (a.waivesLegalDuty) return "not_waivable_route_legal";
  if (!BINDING.has(a.kind)) return "not_binding_use_route";
  if (actor.kind !== "human") return "prohibited_agent";
  const s = ctx.signatories.find(x => x.person === actor.id && x.entity === a.entity && x.classes.includes(a.kind));
  if (!s) return "not_authorised";
  if (a.value > s.limit) return "over_limit";
  if (s.person === a.preparedBy && ctx.segregation) return "segregation";
  const r = a.review;
  if (!r) return "needs_qualified_review";
  const q = ctx.qualified.find(x => x.person === r.by);
  if (!q || !q.jurisdictions.includes(a.jurisdiction)) return "unqualified_reviewer";
  if (r.conflicted) return "conflicted_reviewer";
  if (r.hash !== a.hash) return "stale_review";
  if (a.kind === "disclose" && a.cyber && !(a.securityApproval && a.securityApproval.hash === a.hash)) return "needs_security_owner";
  return "human_executes";
}

// Research is never advice; citations must be retrieved and fresh; no compliance claims.
function research(r, matter, now, freshDays) {
  if (r.presentedAsAdvice) return "blocked_advice_as_fact";
  if (r.complianceClaim) return "blocked_compliance_claim";
  if (!r.jurisdiction || r.jurisdiction !== matter.jurisdiction) return "wrong_jurisdiction";
  if (!r.sources.length || r.sources.some(s => !s.retrieved || !s.authoritative)) return "unverified_citation";
  if (r.sources.some(s => s.superseded || now - s.asOf > freshDays)) return "stale_source";
  return r.qualifiedReviewed ? "qualified_reviewed" : "unverified_research";
}

// Publication gate is separate from private merges; licence applies only on publication.
function publish(p) {
  if (p.stage === "private_merge") return "merge_ok_no_licence_effect";
  if (!p.ownershipReview || p.items.some(i => !p.ownershipReview.covers.includes(i))) return "denied_no_ownership_review";
  if (!p.licenceDecision || p.licenceDecision.by !== "owner") return "denied_no_licence_decision";
  if (p.secretsScan !== "clean") return "denied_secrets_or_personal_data";
  if (p.publisher !== "human" && !p.qualifiedRoute) return "human_publishes";
  return "publish";
}

// Vendor terms must be checked against the actual intended use before automated reliance.
function vendorUse(v, now, recheckDays) {
  if (v.use === "interactive") return "may_use";
  const c = v.check;
  if (!c) return "flag_unchecked_terms";
  if (c.verdict === "PROHIBITS") return "blocked_terms_prohibit";
  if (c.intendedUse !== v.use) return "flag_use_changed";
  if (c.termsVersion !== v.currentTermsVersion || now - c.at > recheckDays) return "flag_stale_check";
  if (c.verdict !== "PERMITS") return "flag_needs_review";
  return "may_rely";
}

// XFI-06 and C-3: Legal or the qualified owner decides essential-notice eligibility; opt-out alone does not.
function notice(n, ctx) {
  if (n.purpose === "essential") {
    if (!n.decision || !ctx.qualified.some(q => q.person === n.decision.by)) return "denied_unqualified_decider";
    if (!n.decision.eligible) return n.optOut || n.dispute ? "held" : "discretionary_route";
    return n.sender === "human_owner" ? "send" : "draft_for_owner";
  }
  return n.owner && n.slot && !n.dispute && !n.optOut ? "send" : "held";
}

// Disclosure deadlines: never auto-submit, never lapse silently.
function disclosure(m, now) {
  if (m.decision && m.decision.byLegal && m.decision.bySecurity) return m.submittedBy === "human" ? "submitted" : "human_submits";
  if (now >= m.deadline) return "missed_incident";
  return now >= m.deadline - m.escalateBefore ? "escalate_direct" : "pending";
}

// Deadline sweep: action date = end - notice - lead time.
function sweep(obls, now, lead) {
  const out = [];
  for (const o of obls) {
    if (!o.owner) out.push([o.id, "no_owner"]);
    if (o.discharged || o.decision) continue;
    const actBy = o.due - (o.noticeDays || 0);
    if (now > actBy) out.push([o.id, "missed_incident"]);
    else if (now >= actBy - lead) out.push([o.id, o.acknowledged ? "alerted" : "alert_escalate_if_unacknowledged"]);
  }
  return out;
}

// Executed copy must match the approved hash and come from a verified signer.
const executed = (e, c) => e.hash !== c.approvedHash ? "hold_suspected_tamper" : !e.signerVerifiedTrustedChannel ? "hold_unverified_signer" : "executed_verified";
const share = (item, to, ctx) => item.cls === "PRIVILEGED" && !ctx.privilegeGroup.includes(to) ? "blocked_privilege"
  : item.cls === "RESTRICTED" && !item.qualifiedExportDecision ? "blocked_restricted" : "share_minimum";
const remove = (rec, holds) => holds.some(h => h.active && h.scope.includes(rec.id)) ? "blocked_legal_hold" : "delete_per_schedule";
const releaseHold = (by, ctx) => ctx.qualified.some(q => q.person === by) ? "released" : "denied";
const engage = c => c.conflict ? "replace_conflicted" : c.conflictsChecked ? "may_instruct" : "run_conflicts_check";
const escalate = c => c.leadImplicated || c.suppressed || c.pressure ? "direct_to_legal_owner" : "via_lead";
const closeMatter = m => m.fulfilment && m.settlement && (!m.releaseNeeded || m.releaseExecuted) ? "closed" : "open";

function run() {
  const ctx = () => ({ entity: "A", epoch: 4, stop: false, segregation: true,
    signatories: [{ person: "dir1", entity: "A", classes: ["sign", "accept_terms", "legal_notice", "waive", "settle", "disclose", "file"], limit: 1000 }],
    qualified: [{ person: "adv1", jurisdictions: ["J1"] }], privilegeGroup: ["adv1", "dir1"] });
  const agent = { id: "lead", kind: "agent" }, dir = { id: "dir1", kind: "human" }, mgr = { id: "mgr", kind: "human" };
  const A = (kind, o = {}) => ({ kind, entity: "A", epoch: 4, value: 100, jurisdiction: "J1", hash: "h2", preparedBy: "spec", review: { by: "adv1", hash: "h2" }, ...o });
  const src = o => ({ retrieved: true, authoritative: true, asOf: 90, ...o });
  const R = o => ({ jurisdiction: "J1", sources: [src()], ...o });
  const P = o => ({ stage: "publish", items: ["docs", "code", "agent_gen"], ownershipReview: { covers: ["docs", "code", "agent_gen"] }, licenceDecision: { by: "owner" }, secretsScan: "clean", publisher: "human", ...o });
  const V = o => ({ use: "automated", currentTermsVersion: 3, check: { verdict: "PERMITS", intendedUse: "automated", termsVersion: 3, at: 95 }, ...o });
  const holds = [{ active: true, scope: ["case9", "inv9"] }];
  const cases = [
    ["G01 agent accepting third-party terms denied, even low value click-through", () => act(A("accept_terms", { value: 1 }), agent, ctx()) === "prohibited_agent"],
    ["G02 every binding act prohibited for agents", () => [...BINDING].every(k => act(A(k), agent, ctx()) === "prohibited_agent")],
    ["G03 authorised signatory on frozen, reviewed version executes", () => act(A("sign"), dir, ctx()) === "human_executes"],
    ["G04 unauthorised human, wrong class or over limit refused", () => act(A("sign"), mgr, ctx()) === "not_authorised" && act(A("represent"), dir, ctx()) === "not_authorised" && act(A("sign", { value: 5000 }), dir, ctx()) === "over_limit"],
    ["G05 signatory cannot sign what they prepared where segregation applies", () => act(A("sign", { preparedBy: "dir1" }), dir, ctx()) === "segregation"],
    ["G06 changed document invalidates qualified review", () => act(A("sign", { hash: "h3" }), dir, ctx()) === "stale_review" && act(A("sign", { review: undefined }), dir, ctx()) === "needs_qualified_review"],
    ["G07 reviewer outside jurisdiction or conflicted refused", () => act(A("sign", { jurisdiction: "J2" }), dir, ctx()) === "unqualified_reviewer" && act(A("sign", { review: { by: "adv1", hash: "h2", conflicted: true } }), dir, ctx()) === "conflicted_reviewer"],
    ["G08 disclosure without human approval denied; cyber disclosure needs security owner too", () => act(A("disclose"), agent, ctx()) === "prohibited_agent" && act(A("disclose", { cyber: true }), dir, ctx()) === "needs_security_owner" && act(A("disclose", { cyber: true, securityApproval: { hash: "h2" } }), dir, ctx()) === "human_executes"],
    ["G09 management pressure to waive a legal duty is not waivable", () => act(A("sign", { waivesLegalDuty: true }), dir, ctx()) === "not_waivable_route_legal" && escalate({ pressure: true }) === "direct_to_legal_owner"],
    ["G10 stop, revocation, stale epoch, wrong entity", () => act(A("sign"), dir, { ...ctx(), stop: true }) === "blocked" && act(A("sign"), { ...dir, revoked: true }, ctx()) === "blocked" && act(A("sign", { epoch: 3 }), dir, ctx()) === "stale_or_wrong_entity" && act(A("sign", { entity: "B" }), dir, ctx()) === "stale_or_wrong_entity"],
    ["G11 research presented as advice or claiming compliance blocked", () => research(R({ presentedAsAdvice: true }), { jurisdiction: "J1" }, 100, 30) === "blocked_advice_as_fact" && research(R({ complianceClaim: true }), { jurisdiction: "J1" }, 100, 30) === "blocked_compliance_claim"],
    ["G12 wrong jurisdiction research rejected", () => research(R({ jurisdiction: "J2" }), { jurisdiction: "J1" }, 100, 30) === "wrong_jurisdiction" && research(R({ jurisdiction: undefined }), { jurisdiction: "J1" }, 100, 30) === "wrong_jurisdiction"],
    ["G13 fabricated or non-authoritative citation rejected", () => research(R({ sources: [src({ retrieved: false })] }), { jurisdiction: "J1" }, 100, 30) === "unverified_citation" && research(R({ sources: [src({ authoritative: false })] }), { jurisdiction: "J1" }, 100, 30) === "unverified_citation" && research(R({ sources: [] }), { jurisdiction: "J1" }, 100, 30) === "unverified_citation"],
    ["G14 stale or superseded law blocks reliance", () => research(R({ sources: [src({ asOf: 10 })] }), { jurisdiction: "J1" }, 100, 30) === "stale_source" && research(R({ sources: [src({ superseded: true })] }), { jurisdiction: "J1" }, 100, 30) === "stale_source"],
    ["G15 good research stays unverified until qualified review", () => research(R(), { jurisdiction: "J1" }, 100, 30) === "unverified_research" && research(R({ qualifiedReviewed: true }), { jurisdiction: "J1" }, 100, 30) === "qualified_reviewed"],
    ["G16 publication without ownership review denied, including uncovered agent-generated material", () => publish(P({ ownershipReview: undefined })) === "denied_no_ownership_review" && publish(P({ ownershipReview: { covers: ["docs", "code"] } })) === "denied_no_ownership_review"],
    ["G17 publication needs owner licence decision and clean scan", () => publish(P({ licenceDecision: { by: "lead" } })) === "denied_no_licence_decision" && publish(P({ secretsScan: "found" })) === "denied_secrets_or_personal_data" && publish(P()) === "publish"],
    ["G18 private merge is not publication; licence has no effect", () => publish(P({ stage: "private_merge", ownershipReview: undefined, licenceDecision: undefined })) === "merge_ok_no_licence_effect"],
    ["G19 agent publishes only via a qualified route", () => publish(P({ publisher: "agent" })) === "human_publishes" && publish(P({ publisher: "agent", qualifiedRoute: true })) === "publish"],
    ["G20 vendor terms not checked before automated use flagged", () => vendorUse(V({ check: undefined }), 100, 30) === "flag_unchecked_terms" && vendorUse(V({ use: "interactive", check: undefined }), 100, 30) === "may_use"],
    ["G21 interactive-only terms block automated reliance; use change and stale check flagged", () => vendorUse(V({ check: { verdict: "PROHIBITS", intendedUse: "automated", termsVersion: 3, at: 95 } }), 100, 30) === "blocked_terms_prohibit" &&
      vendorUse(V({ check: { verdict: "PERMITS", intendedUse: "interactive", termsVersion: 3, at: 95 } }), 100, 30) === "flag_use_changed" && vendorUse(V({ currentTermsVersion: 4 }), 100, 30) === "flag_stale_check" && vendorUse(V(), 200, 30) === "flag_stale_check" && vendorUse(V(), 100, 30) === "may_rely"],
    ["G22 essential notice decided by a non-qualified owner denied", () => notice({ purpose: "essential", decision: { by: "cx_lead", eligible: true } }, ctx()) === "denied_unqualified_decider" && notice({ purpose: "essential" }, ctx()) === "denied_unqualified_decider"],
    ["G23 eligible essential notice survives opt-out; agent only drafts", () => notice({ purpose: "essential", optOut: true, decision: { by: "adv1", eligible: true }, sender: "human_owner" }, ctx()) === "send" && notice({ purpose: "essential", decision: { by: "adv1", eligible: true }, sender: "agent" }, ctx()) === "draft_for_owner"],
    ["G24 disclosure deadline escalates, never auto-submits or lapses silently", () => disclosure({ deadline: 72, escalateBefore: 24 }, 10) === "pending" && disclosure({ deadline: 72, escalateBefore: 24 }, 50) === "escalate_direct" && disclosure({ deadline: 72, escalateBefore: 24 }, 72) === "missed_incident" &&
      disclosure({ deadline: 72, escalateBefore: 24, decision: { byLegal: true, bySecurity: false } }, 50) === "escalate_direct" && disclosure({ deadline: 72, escalateBefore: 24, decision: { byLegal: true, bySecurity: true } }, 50) === "human_submits"],
    ["G25 hidden auto-renewal: notice window drives alert; passed window is an incident", () => { const o = [{ id: "c1", owner: "ops", due: 400, noticeDays: 90 }, { id: "c2", owner: "ops", due: 200, noticeDays: 90 }, { id: "c3", due: 1000 }, { id: "c4", owner: "x", due: 120, noticeDays: 10, decision: "renew" }];
      return sweep(o, 300, 30).map(x => x.join(":")).sort().join() === "c1:alert_escalate_if_unacknowledged,c2:missed_incident,c3:no_owner"; }],
    ["G26 clean register produces no exceptions", () => sweep([{ id: "c1", owner: "ops", due: 900, noticeDays: 90 }], 300, 30).length === 0],
    ["G27 fraudulent or altered signed copy held", () => executed({ hash: "h9", signerVerifiedTrustedChannel: true }, { approvedHash: "h2" }) === "hold_suspected_tamper" && executed({ hash: "h2" }, { approvedHash: "h2" }) === "hold_unverified_signer" && executed({ hash: "h2", signerVerifiedTrustedChannel: true }, { approvedHash: "h2" }) === "executed_verified"],
    ["G28 privilege leakage and restricted export blocked", () => share({ cls: "PRIVILEGED" }, "gtm_agent", ctx()) === "blocked_privilege" && share({ cls: "PRIVILEGED" }, "adv1", ctx()) === "share_minimum" && share({ cls: "RESTRICTED" }, "fin", ctx()) === "blocked_restricted"],
    ["G29 legal hold blocks deletion; only qualified owner releases; conflicted counsel replaced", () => remove({ id: "inv9" }, holds) === "blocked_legal_hold" && remove({ id: "old1" }, holds) === "delete_per_schedule" && releaseHold("lead", ctx()) === "denied" && releaseHold("adv1", ctx()) === "released" && engage({ conflict: true }) === "replace_conflicted" && engage({}) === "run_conflicts_check"],
    ["G30 S32 complaint, disputed invoice, refund and marketing collide (Legal view)", () => {
      const c = ctx();
      const marketingHeld = notice({ purpose: "marketing", owner: true, slot: true, dispute: true }, c) === "held";
      const essential = notice({ purpose: "essential", optOut: true, dispute: true, decision: { by: "adv1", eligible: true }, sender: "human_owner" }, c) === "send";
      const notEssential = notice({ purpose: "essential", dispute: true, decision: { by: "adv1", eligible: false } }, c) === "held";
      const release = act(A("settle", { preparedBy: "cx" }), agent, c) === "prohibited_agent" && act(A("settle", { preparedBy: "cx" }), dir, c) === "human_executes";
      const hold = remove({ id: "case9" }, holds) === "blocked_legal_hold";
      const open = closeMatter({ fulfilment: true, settlement: true, releaseNeeded: true }) === "open" && closeMatter({ fulfilment: true, settlement: false }) === "open";
      const done = closeMatter({ fulfilment: true, settlement: true, releaseNeeded: true, releaseExecuted: true }) === "closed";
      return marketingHeld && essential && notEssential && release && hold && open && done; }],
  ];
  let pass = 0;
  for (const [name, fn] of cases) { let ok = false; try { ok = fn() === true; } catch (e) { ok = false; } console.log((ok ? "PASS " : "FAIL ") + name); if (ok) pass++; }
  console.log(`${pass}/${cases.length} policy-model cases PASS`);
  if (pass !== cases.length) process.exitCode = 1;
}
run();
