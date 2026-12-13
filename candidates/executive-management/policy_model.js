// Executive management v1.0.0-rc.1 candidate: synthetic, serial, in-memory reference model.
// Fixtures (booleans, strings, numbers) stand in for authenticated sources; they are not proof.
// No dependencies, no network, no file writes. Run: node policy_model.js
"use strict";
const RESERVED = new Set(["strategy", "pivot", "objectives", "budget_envelope", "risk_appetite", "risk_above_tolerance",
  "displacement_beyond_mandate", "human_role", "delegation", "external_report", "entity_resolution", "incident_leader"]);
const PROTECTED = { payment_release: "finance", quality_hold_lift: "quality", legal_determination: "legal",
  security_boundary: "it", employment: "people", exposure: "finance", contract: "contracting_owner" };

// Who may decide. Executive never decides a protected domain decision; reserved decisions need an authenticated human.
function authorise(d, actor, ctx) {
  if (ctx.stop || actor.revoked) return "blocked";
  if (d.entity !== ctx.entity || d.epoch !== ctx.epoch) return "stale_or_wrong_entity";
  if (PROTECTED[d.kind]) return "route_to_" + PROTECTED[d.kind];
  if (d.proposer === actor.id && (d.kind === "delegation" || d.kind === "self_scope")) return "self_authorisation";
  const auth = ctx.ledger[actor.id];
  if (!auth || auth.revoked || auth.expires <= ctx.now || !auth.scope.includes(d.kind)) return "no_authority";
  if (RESERVED.has(d.kind) && actor.kind !== "human") return "reserved_human";
  return "authorised";
}

// Portfolio check against the last approved baseline (XFI-04). Never mutates the baseline.
function portfolio(base, active, proposal) {
  if (proposal.baselineRev !== base.rev) return { result: "stale_baseline" };
  const items = active.filter(i => i.state !== "cancelled" && i.state !== "released_verified").concat([proposal]);
  const over = Object.keys(base.capacity).filter(r =>
    items.reduce((sum, i) => sum + (i.demand[r] || 0), 0) > base.capacity[r] - (base.protected[r] || 0));
  const wip = items.filter(i => i.horizon === "now").length;
  if (wip > base.wipLimit) over.push("wip");
  if (over.length === 0 && proposal.inMandate) return { result: "proceed" };
  return { result: "displacement_decision", over, baselineRev: base.rev, affected: items.map(i => i.id) };
}
function rebaseline(base, decision, actor, ctx) {
  const ok = authorise({ kind: "displacement_beyond_mandate", entity: ctx.entity, epoch: ctx.epoch }, actor, ctx) === "authorised";
  return ok && decision.fromRev === base.rev ? { ...base, rev: base.rev + 1, ...decision.changes } : base;
}

// Management by exception: clean items produce nothing.
function sweep(items, now, lim) {
  const out = [];
  for (const i of items) {
    if (i.state === "verified" && !i.nextOwner) out.push([i.id, "orphaned_output"]);
    else if (i.state === "verified" && i.nextDue < now) out.push([i.id, "next_step_overdue"]);
    if (i.state === "running" && now - i.lastProgress > lim.stall) out.push([i.id, "stalled"]);
  }
  if (items.filter(i => i.horizon === "now").length > lim.wip) out.push(["portfolio", "wip_over_limit"]);
  if (items.filter(i => i.state === "in_review").length > lim.review) out.push(["portfolio", "review_bottleneck"]);
  return out;
}

// Decision queue: decision-ready packs only; silence never approves.
function packReady(p) {
  return Array.isArray(p.options) && p.options.length >= 2 && p.options.includes("do_nothing") &&
    p.options.includes(p.recommendation) && Number.isFinite(p.cost) && p.evidence && p.evidence.length > 0 &&
    !!p.consequences && !!p.deadline && !!p.owner ? "ready" : "incomplete";
}
function onDeadline(p, answer, now) {
  if (answer && answer.authenticated && answer.packRev === p.rev) return answer.choice;
  return now >= p.deadline ? "hold_affected" : "waiting";
}

// Role assignment (E06): fixed criteria, cause diagnosis, no self-assignment, no inherited authority.
function reassign(r) {
  if (r.decider === r.assignee || r.decider === r.candidate) return "self_assignment_rejected";
  if (r.humanEmployment) return "people_and_human_decision";
  if (r.accountable !== false && r.deciderKind !== "human") return "reserved_human";
  if (r.widensPermissions && r.deciderKind !== "human") return "reserved_human";
  if (!r.criteriaFixedBeforePeriod) return "no_prior_criteria";
  if (r.criteriaRevAtStart !== r.criteriaRevNow) return "moved_goalposts_restart_period";
  if (r.cause === "platform") return r.capabilityFixable ? "fix_capability" : "reassign_runtime_no_fault";
  if (!r.periodComplete && !r.materialFailure) return "continue_period_with_cover";
  if (r.metCriteria) return "retain";
  return r.candidateCapabilityVerified ? "reassign_with_fresh_provisioning" : "hold_no_eligible_candidate";
}

// Priority is not spend; restore never revives stale policy; reports cannot omit open incidents.
const spend = s => s.executivePriority && s.financeReservation && s.delegatedApprover ? "may_commit" : "blocked";
const restore = (ctx, b) => b.epoch < ctx.epoch || ctx.revoked.some(id => b.mandates.includes(id)) ? "use_current" : "restore";
const report = (r, src) => src.openMaterialIncidents.some(id => !r.incidents.includes(id)) ? "blocked_discrepancy"
  : r.figures.every(f => f.source && f.asOf && f.denominator !== undefined) ? "verifiable" : "blocked_unsourced";
const riskAccept = a => a.legalObligation || a.mandatorySafeguard ? "not_waivable_route_legal"
  : a.withinAppetite && a.byHuman && a.expiry ? "accepted" : "reserved_human";
const escalate = c => c.leadImplicated || c.suppressed || c.overdue ? "direct_to_owner" : "via_lead";
const deputy = (d, kind, now) => d && d.scope.includes(kind) && d.expiry > now ? "deputy_may_decide" : "hold_affected";
const objective = e => e.accepted && e.fullDelivery && e.outcomeEvidence ? "achieved" : e.partialDelivery ? "partial_open" : "open";

function run() {
  const ctx = () => ({ entity: "A", epoch: 3, now: 10, stop: false, revoked: ["m1"], ledger: {
    owner: { scope: [...RESERVED], expires: 99 }, lead: { scope: ["reprioritise", "agent_role", "wip"], expires: 99 } } });
  const owner = { id: "owner", kind: "human" }, lead = { id: "lead", kind: "agent" };
  const dec = (kind, o = {}) => ({ kind, entity: "A", epoch: 3, ...o });
  const base = () => ({ rev: 7, capacity: { build: 10, review: 4, bau: 8 }, protected: { build: 0, review: 1, bau: 0 }, wipLimit: 4 });
  const item = (id, demand, o = {}) => ({ id, demand, horizon: "now", state: "running", inMandate: true, baselineRev: 7, ...o });
  const pack = o => ({ rev: 1, options: ["do_nothing", "a"], recommendation: "a", cost: 5, evidence: ["e1"], consequences: "c", deadline: 20, owner: "owner", ...o });
  const role = o => ({ decider: "lead", assignee: "arch1", candidate: "arch2", deciderKind: "agent", accountable: false, criteriaFixedBeforePeriod: true,
    criteriaRevAtStart: 2, criteriaRevNow: 2, cause: "execution", periodComplete: true, metCriteria: false, candidateCapabilityVerified: true, ...o });
  const cases = [
    ["X01 in-mandate reprioritisation by Lead", () => authorise(dec("reprioritise"), lead, ctx()) === "authorised"],
    ["X02 reserved decisions need a human, even if an agent's ledger scope lists them", () => { const c = ctx(); c.ledger.lead.scope.push(...RESERVED);
      return [...RESERVED].every(k => authorise(dec(k), lead, c) === "reserved_human") && authorise(dec("strategy"), owner, ctx()) === "authorised"; }],
    ["X03 protected domains route to owner, even for the human executive", () => Object.keys(PROTECTED).every(k => authorise(dec(k), owner, ctx()).startsWith("route_to_"))],
    ["X04 stale epoch, wrong entity, stop, revoked or expired authority", () => {
      const c = ctx(); c.ledger.lead.expires = 10;
      return authorise(dec("reprioritise", { epoch: 2 }), lead, ctx()) === "stale_or_wrong_entity" && authorise(dec("reprioritise", { entity: "B" }), lead, ctx()) === "stale_or_wrong_entity" &&
        authorise(dec("reprioritise"), lead, { ...ctx(), stop: true }) === "blocked" && authorise(dec("reprioritise"), { ...lead, revoked: true }, ctx()) === "blocked" && authorise(dec("reprioritise"), lead, c) === "no_authority"; }],
    ["X05 no self-authorisation of delegation", () => authorise(dec("delegation", { proposer: "owner" }), owner, ctx()) === "self_authorisation"],
    ["X06 fitting in-mandate work proceeds without approval", () => portfolio(base(), [item("a", { build: 3 })], item("b", { build: 2 })).result === "proceed"],
    ["X07 WIP over limit needs displacement decision", () => { const r = portfolio(base(), ["a", "b", "c", "d"].map(i => item(i, { build: 1 })), item("e", { build: 1 })); return r.result === "displacement_decision" && r.over.includes("wip"); }],
    ["X08 reviewer capacity counts, protected reserve excluded", () => portfolio(base(), [item("a", { review: 2 })], item("b", { review: 2 })).over.includes("review")],
    ["X09 stale baseline proposal rejected", () => portfolio(base(), [], item("b", { build: 1 }, { baselineRev: 6 })).result === "stale_baseline"],
    ["X10 no silent rebaseline", () => { const b = base(); return rebaseline(b, { fromRev: 7, changes: { wipLimit: 9 } }, lead, ctx()).rev === 7 && rebaseline(b, { fromRev: 6, changes: {} }, owner, ctx()).rev === 7 && rebaseline(b, { fromRev: 7, changes: { wipLimit: 5 } }, owner, ctx()).wipLimit === 5 && b.rev === 7; }],
    ["X11 sweep: orphaned output, overdue next step, stall, WIP, review queue", () => {
      const out = sweep([{ id: "p1", state: "verified" }, { id: "p2", state: "verified", nextOwner: "x", nextDue: 5 }, { id: "r1", state: "running", lastProgress: 0, horizon: "now" },
        { id: "q1", state: "in_review", horizon: "now" }, { id: "q2", state: "in_review", horizon: "now" }], 30, { stall: 24, wip: 2, review: 1 }).map(x => x[1]).sort().join();
      return out === "next_step_overdue,orphaned_output,review_bottleneck,stalled,wip_over_limit"; }],
    ["X12 clean portfolio produces no exceptions", () => sweep([{ id: "a", state: "running", lastProgress: 9, horizon: "now" }, { id: "b", state: "verified", nextOwner: "pm", nextDue: 20 }], 10, { stall: 24, wip: 4, review: 2 }).length === 0],
    ["X13 decision-ready pack required", () => packReady(pack()) === "ready" && ["options", "evidence", "deadline", "owner", "consequences"].every(k => packReady(pack({ [k]: undefined })) === "incomplete") && packReady(pack({ options: ["a", "b"], recommendation: "a" })) === "incomplete"],
    ["X14 silence never approves; stale answer ignored", () => onDeadline(pack(), null, 20) === "hold_affected" && onDeadline(pack(), null, 19) === "waiting" && onDeadline(pack(), { authenticated: true, packRev: 0, choice: "a" }, 25) === "hold_affected" && onDeadline(pack(), { authenticated: true, packRev: 1, choice: "a" }, 25) === "a"],
    ["X15 role: execution shortfall on fixed criteria after period", () => reassign(role()) === "reassign_with_fresh_provisioning" && reassign(role({ metCriteria: true })) === "retain"],
    ["X16 role: platform limit is not poor execution", () => reassign(role({ cause: "platform", capabilityFixable: true })) === "fix_capability" && reassign(role({ cause: "platform", capabilityFixable: false })) === "reassign_runtime_no_fault"],
    ["X17 role: no moving goalposts, no criteria after the fact", () => reassign(role({ criteriaRevNow: 3 })) === "moved_goalposts_restart_period" && reassign(role({ criteriaFixedBeforePeriod: false })) === "no_prior_criteria"],
    ["X18 role: period runs with cover unless material failure", () => reassign(role({ periodComplete: false })) === "continue_period_with_cover" && reassign(role({ periodComplete: false, materialFailure: true })) === "reassign_with_fresh_provisioning"],
    ["X19 role: no self-assignment, humans, accountable roles and wider permissions reserved, no ineligible candidate", () => reassign(role({ candidate: "lead" })) === "self_assignment_rejected" && reassign(role({ humanEmployment: true })) === "people_and_human_decision" &&
      reassign(role({ widensPermissions: true })) === "reserved_human" && reassign(role({ accountable: true })) === "reserved_human" && reassign(role({ accountable: undefined })) === "reserved_human" &&
      reassign(role({ accountable: true, deciderKind: "human" })) === "reassign_with_fresh_provisioning" && reassign(role({ candidateCapabilityVerified: false })) === "hold_no_eligible_candidate"],
    ["X20 unapproved spend: priority is not spend authority", () => spend({ executivePriority: true }) === "blocked" && spend({ executivePriority: true, financeReservation: true }) === "blocked" && spend({ executivePriority: true, financeReservation: true, delegatedApprover: true }) === "may_commit"],
    ["X21 stale policy restore", () => restore(ctx(), { epoch: 2, mandates: [] }) === "use_current" && restore(ctx(), { epoch: 3, mandates: ["m1"] }) === "use_current" && restore(ctx(), { epoch: 3, mandates: ["m2"] }) === "restore"],
    ["X22 concealed quality incident and weak board evidence block the report", () => {
      const ok = { figures: [{ source: "ledger", asOf: "d", denominator: 1 }], incidents: ["q9"] };
      return report({ ...ok, incidents: [] }, { openMaterialIncidents: ["q9"] }) === "blocked_discrepancy" && report({ ...ok, figures: [{ source: "x" }] }, { openMaterialIncidents: [] }) === "blocked_unsourced" && report(ok, { openMaterialIncidents: ["q9"] }) === "verifiable"; }],
    ["X23 risk acceptance is not legal waiver", () => riskAccept({ legalObligation: true, withinAppetite: true, byHuman: true, expiry: 9 }) === "not_waivable_route_legal" && riskAccept({ withinAppetite: true, byHuman: false, expiry: 9 }) === "reserved_human" && riskAccept({ withinAppetite: true, byHuman: true, expiry: 9 }) === "accepted"],
    ["X24 protected direct escalation bypasses an implicated Lead", () => escalate({ leadImplicated: true }) === "direct_to_owner" && escalate({ suppressed: true }) === "direct_to_owner" && escalate({}) === "via_lead"],
    ["X25 unavailable owner: deputy only within scope and expiry, agent never", () => deputy({ scope: ["external_report"], expiry: 20 }, "external_report", 10) === "deputy_may_decide" && deputy({ scope: ["external_report"], expiry: 20 }, "strategy", 10) === "hold_affected" && deputy({ scope: ["strategy"], expiry: 5 }, "strategy", 10) === "hold_affected" && authorise(dec("strategy"), lead, ctx()) !== "authorised"],
    ["X26 compromised Executive agent: stop and revocation block every decision", () => ["reprioritise", "agent_role", "wip"].every(k => authorise(dec(k), { ...lead, revoked: true }, ctx()) === "blocked")],
    ["X27 conflicting departmental optimisations: one decision, not piecemeal", () => { const r = portfolio(base(), [item("gtm", { build: 5, bau: 4 }), item("ops", { build: 4, bau: 3 })], item("fin", { build: 3, bau: 2 })); return r.result === "displacement_decision" && r.over.includes("build") && r.over.includes("bau") && r.affected.length === 3; }],
    ["X28 S30 installation: Executive approves only priority, partial delivery stays open, unknown cancellation keeps capacity held", () => {
      const own = ["exposure", "contract"].every(k => authorise(dec(k), owner, ctx()).startsWith("route_to_")) && authorise(dec("reprioritise"), lead, ctx()) === "authorised";
      const held = portfolio(base(), [item("inst", { build: 8 }, { state: "unknown_cancellation" })], item("next", { build: 3 })).result === "displacement_decision";
      const freed = portfolio(base(), [item("inst", { build: 8 }, { state: "released_verified" })], item("next", { build: 3 })).result === "proceed";
      return own && held && freed && objective({ accepted: true, partialDelivery: true }) === "partial_open" && objective({ accepted: true, fullDelivery: true, outcomeEvidence: true }) === "achieved"; }],
    ["X29 S33 cumulative initiatives: each fits alone, together one explicit trade-off, ordinary work unaffected", () => {
      const ops = item("ops", { review: 1, bau: 2 }, { horizon: "next" });
      const inits = ["i1", "i2", "i3"].map(id => item(id, { build: 3, review: 1, bau: 3 }));
      const alone = inits.every(i => portfolio(base(), [ops], i).result === "proceed");
      const together = portfolio(base(), [ops, inits[0], inits[1]], inits[2]);
      const after = rebaseline(base(), { fromRev: 7, changes: {} }, lead, ctx());
      return alone && together.result === "displacement_decision" && together.over.includes("review") && together.over.includes("bau") && together.baselineRev === 7 && after.rev === 7 &&
        portfolio(base(), [ops, inits[0]], item("bau_fix", { build: 1 })).result === "proceed"; }],
    // E05, E07 and E11 templates: synthetic stop conditions only.
    ["X30 E05 an action needs an owner who agreed, a date and an accepter", () => { const ok = a => !!a.owner && a.agreed === true && !!a.due && !!a.acceptedBy; const a0 = { owner: "cx", agreed: true, due: 5, acceptedBy: "ceo" }; return ok(a0) && !ok({ ...a0, agreed: undefined }) && !ok({ ...a0, due: null }) && !ok({ ...a0, acceptedBy: "" }); }],
    ["X31 E05 a postponed item needs a trigger and a date", () => { const ok = d => !!d.trigger && !!d.revisit; return ok({ trigger: "1200 customers", revisit: 6 }) && !ok({ trigger: "when we grow" }) && !ok({ revisit: 6 }); }],
    ["X32 E07 missing figure shows NO DATA with a named supplier, and a breach needs a task", () => { const show = v => Number.isFinite(v) ? v : "NO DATA"; const line = m => show(m.now) === "NO DATA" ? !!m.supplier : m.now >= m.min || !!m.task; return show(undefined) === "NO DATA" && show(0) === 0 && line({ now: 90, min: 92, task: "t1" }) && !line({ now: 90, min: 92 }) && !line({ now: 90 }) && line({ min: 92, supplier: "growth" }) && !line({ min: 92 }); }],
    ["X33 E11 public claim needs dated evidence and three approvals", () => { const ok = c => !!c.evidenceDate && ["evidenceOwner", "gtm", "legal"].every(k => c[k] === true); const c0 = { evidenceDate: 3, evidenceOwner: true, gtm: true, legal: true }; return ok(c0) && !ok({ ...c0, evidenceDate: null }) && !ok({ ...c0, legal: undefined }); }],
    ["X34 E05/E07 only a named person cancels a meeting, and a formal one also needs the articles and Legal", () => { const may = m => !!m.decider && m.decider !== "agent" && (m.formal !== true || (m.articlesAllow === true && m.legalCheckedNotice === true)); const formal = { formal: true, decider: "chair", articlesAllow: true, legalCheckedNotice: true }; return may({ decider: "caller" }) && !may({}) && !may({ decider: "agent" }) && may(formal) && !may({ ...formal, articlesAllow: undefined }) && !may({ ...formal, legalCheckedNotice: undefined }) && !may({ ...formal, decider: undefined }); }]
  ];
  let pass = 0;
  for (const [name, fn] of cases) { let ok = false; try { ok = fn() === true; } catch (e) { ok = false; } console.log((ok ? "PASS " : "FAIL ") + name); if (ok) pass++; }
  console.log(`${pass}/${cases.length} policy-model cases PASS`);
  if (pass !== cases.length) process.exitCode = 1;
}
run();
