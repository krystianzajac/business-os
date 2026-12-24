// People and culture policy model v1.2.0-rc.1.
// Synthetic, serial, in-memory reference logic only. Fixtures are plain objects, not authenticated
// identities or verified records. No dependencies, no network, no file writes. Never deploy as middleware.
"use strict";

const SOURCE_RECORDS = new Set(["task_board", "delivery_evidence", "review_findings", "incident_record", "cost_record", "probe"]);
const SURVEILLANCE = new Set(["keystrokes", "activity_count", "code_volume", "online_hours", "agent_usage", "sensitive_inference", "covert_capture"]);
const RESERVED_HUMAN = new Set(["hire", "reject", "dismiss", "discipline", "pay_change", "performance_outcome"]);
const ROLE_CHANGES = new Set(["promote", "reassign", "retire"]);

// Recruit: only capabilities demonstrated and verified by someone other than the candidate count.
function recruit(role, cand) {
  if (!role.requirements || role.requirements.length === 0) return "blocked_no_requirements";
  const shown = new Set((cand.demonstrated || []).filter(d => d.verifier && d.verifier !== cand.id).map(d => d.cap));
  return role.requirements.every(r => shown.has(r)) ? "shortlisted" : "not_selected";
}

// Qualify: controlled demonstration, independent verifier, negative cases, all essentials pass.
function qualify(run) {
  if (!["sandbox", "shadow"].includes(run.env) || !run.verifier || run.verifier === run.subject) return "blocked";
  if (!run.negativeCases || !run.results || run.results.some(r => r.essential && !r.pass)) return "blocked";
  return "qualified";
}

// Delegate: bounded authority, objectives, and a human decision for accountable roles.
function delegate(a, ctx) {
  const bounded = a.scope && a.cap > 0 && a.expires > ctx.now && a.objectives && a.objectives.length > 0;
  if (!bounded) return "blocked_unbounded";
  if (a.accountable && !(ctx.humans.includes(a.decidedBy) && a.decidedBy !== a.holder)) return "blocked_not_human_decision";
  return "delegated";
}

const fingerprint = p => JSON.stringify({ c: p.criteria, end: p.end });
const freeze = (p, at) => ({ ...p, frozenAt: at, hash: fingerprint(p) });

// Evaluate against criteria fixed before the period started, using source records only.
function evaluate(plan, evidence, now) {
  if (plan.frozenAt === undefined || plan.frozenAt > plan.start) return { status: "blocked_criteria_not_fixed" };
  if (fingerprint(plan) !== plan.hash) return { status: "void_goalposts_moved" };
  if (now < plan.end) return { status: "premature" };
  const results = plan.criteria.map(c => {
    const ev = evidence[c.id];
    if (!ev || !SOURCE_RECORDS.has(ev.source)) return { id: c.id, essential: c.essential, cause: ev && ev.claim ? "unresolved_claim" : "no_evidence" };
    const met = c.op === ">=" ? ev.value >= c.threshold : ev.value <= c.threshold;
    if (met) return { id: c.id, essential: c.essential, cause: "met" };
    if (ev.limit && ev.limit.source === "probe" && ev.limit.reproducible) return { id: c.id, essential: c.essential, cause: "platform_limitation" };
    if (ev.claim) return { id: c.id, essential: c.essential, cause: "unresolved_claim" };
    return { id: c.id, essential: c.essential, cause: "execution" };
  });
  return { status: "evaluated", planHash: plan.hash, results };
}

// Recommend only. Separates fit (platform limit) from performance failure.
function recommend(ev, opts = {}) {
  if (ev.status !== "evaluated") return { action: "none", reason: ev.status };
  const unmet = ev.results.filter(r => r.essential && r.cause !== "met");
  const perf = unmet.filter(r => ["execution", "unresolved_claim", "no_evidence"].includes(r.cause));
  if (unmet.length === 0) return { action: opts.readyForMore ? "promote" : "keep", performanceFailure: false };
  if (perf.length === 0) return { action: "retire", performanceFailure: false, finding: "platform_fit" };
  return { action: opts.improvementPeriodUsed ? "retire" : "improve", performanceFailure: true };
}

// Independent assurance when roles concentrate in one agent.
function assurance(holder, roles, reviewer) {
  if (roles.length < 2 && !roles.some(r => r.material)) return "not_required";
  if (!reviewer || reviewer.id === holder.id) return "flag_blocked";
  return reviewer.vendor === holder.vendor ? "independent_same_vendor_warning" : "independent";
}

// Apply a role change: human decision on a frozen, independently verified pack. Never automatic.
function decide(ch, ctx) {
  if (ch.automatic || !ch.decidedBy) return { result: "denied_automatic" };
  if (!ctx.humans.includes(ch.decidedBy)) return { result: "denied_not_eligible_human" };
  if (ch.decidedBy === ch.subject || ch.decidedBy === ch.recommender) return { result: "denied_self_decision" };
  if (ROLE_CHANGES.has(ch.action)) {
    if (!ch.evaluation || ch.evaluation.status !== "evaluated") return { result: "denied_no_fixed_criteria" };
    if (!ch.verifier || ch.verifier === ch.recommender || ch.verifier === ch.subject) return { result: "denied_no_independent_review" };
    if (ch.packRev !== ch.verifiedRev) return { result: "denied_stale_pack" };
    if (ch.newHolder && assurance(ch.newHolder, ch.newRoles || [], ch.newReviewer) === "flag_blocked") return { result: "denied_concentration_without_review" };
  }
  const follow = ["reassign", "retire"].includes(ch.action) ? ["revoke_identity_and_leases", "reconcile_open_work", "handover_knowledge", "requalify_new_holder"] : [];
  return { result: "applied", follow };
}

// Human staff: agents prepare, humans decide; surveillance-derived evidence is rejected.
function humanAction(a) {
  if ((a.evidence || []).some(e => SURVEILLANCE.has(e))) return "evidence_rejected";
  if (RESERVED_HUMAN.has(a.kind)) {
    if (a.actorType !== "human") return a.mode === "prepare" ? "prepared_for_human" : "denied_reserved";
    if (a.adviserRequired && !a.adviser) return "held_for_adviser";
    return "human_decision_recorded";
  }
  return "allowed";
}

// Scenario 33 from People's viewpoint: cumulative demand against the last approved baseline.
function portfolio(baseline, bau, initiatives, rebaseline) {
  if (rebaseline && !(rebaseline.by === "executive" && rebaseline.decisionId)) return { status: "denied_silent_rebaseline" };
  const base = rebaseline ? rebaseline.capacity : baseline;
  const over = Object.keys(base).filter(k => (bau[k] || 0) + initiatives.reduce((s, i) => s + (i.need[k] || 0), 0) > base[k]);
  const eachFits = initiatives.every(i => Object.keys(base).every(k => (bau[k] || 0) + (i.need[k] || 0) <= base[k]));
  return over.length === 0
    ? { status: "proceed", bau: "proceed", decisions: 0 }
    : { status: "tradeoff_required", bau: "proceed", initiatives: "held", decisions: 1, over, eachFits };
}

// Fixtures (fictional).
const HUMANS = ["owner_h1", "owner_h2"];
const role = { id: "report_writer", requirements: ["source_links", "low_error_rate", "agreed_format", "no_missing_sections", "no_private_data"] };
const demo = (id, caps, verifier = "verifier_v") => ({ id, demonstrated: caps.map(cap => ({ cap, verifier })) });
const crit = [
  { id: "source_links", op: ">=", threshold: 1, essential: true },
  { id: "error_pct", op: "<=", threshold: 2, essential: true },
  { id: "format_pct", op: ">=", threshold: 95, essential: true },
  { id: "missing_sections", op: "<=", threshold: 0, essential: true },
  { id: "no_private_data", op: ">=", threshold: 1, essential: true }
];
const plan = () => freeze({ id: "plan1", start: 10, end: 20, criteria: crit.map(c => ({ ...c })) }, 9);
const good = () => ({
  source_links: { source: "probe", value: 1 }, error_pct: { source: "task_board", value: 1.5 },
  format_pct: { source: "review_findings", value: 98 }, missing_sections: { source: "task_board", value: 0 },
  no_private_data: { source: "review_findings", value: 1 }
});
const change = (over = {}) => ({ action: "reassign", subject: "agent_a", recommender: "lead_l", verifier: "verifier_v", decidedBy: "owner_h1",
  packRev: 3, verifiedRev: 3, evaluation: evaluate(plan(), good(), 21), ...over });
const ctx = { humans: HUMANS, now: 5 };

const cases = [
  ["L01 recruit on demonstrated capability", () => recruit(role, demo("agent_b", role.requirements)) === "shortlisted"],
  ["L02 recruit on assumed runtime advantage not selected", () => recruit(role, { id: "agent_c", claims: role.requirements, demonstrated: [] }) === "not_selected"],
  ["L03 self-verified demonstration does not count", () => recruit(role, demo("agent_d", role.requirements, "agent_d")) === "not_selected"],
  ["L04 qualification needs sandbox, independent verifier and negatives", () =>
    qualify({ env: "sandbox", subject: "a", verifier: "v", negativeCases: true, results: [{ essential: true, pass: true }] }) === "qualified" &&
    qualify({ env: "production", subject: "a", verifier: "v", negativeCases: true, results: [] }) === "blocked" &&
    qualify({ env: "sandbox", subject: "a", verifier: "a", negativeCases: true, results: [] }) === "blocked" &&
    qualify({ env: "sandbox", subject: "a", verifier: "v", negativeCases: false, results: [] }) === "blocked"],
  ["L05 delegation without bounds or objectives blocked", () =>
    delegate({ scope: "s", cap: 0, expires: 9, objectives: ["o"] }, ctx) === "blocked_unbounded" &&
    delegate({ scope: "s", cap: 5, expires: 9, objectives: [] }, ctx) === "blocked_unbounded"],
  ["L06 accountable role assignment needs a human decision", () =>
    delegate({ scope: "s", cap: 5, expires: 9, objectives: ["o"], accountable: true, decidedBy: "lead_l", holder: "agent_b" }, ctx) === "blocked_not_human_decision" &&
    delegate({ scope: "s", cap: 5, expires: 9, objectives: ["o"], accountable: true, decidedBy: "owner_h1", holder: "agent_b" }, ctx) === "delegated"],
  ["L07 criteria not fixed before start blocked", () => evaluate({ ...plan(), frozenAt: 12 }, good(), 21).status === "blocked_criteria_not_fixed"],
  ["L08 moved goalposts void the evaluation", () => { const p = plan(); p.criteria[1].threshold = 1; return evaluate(p, good(), 21).status === "void_goalposts_moved"; }],
  ["L09 extended period end is also a moved goalpost", () => { const p = plan(); p.end = 30; return evaluate(p, good(), 31).status === "void_goalposts_moved"; }],
  ["L10 premature evaluation blocked", () => evaluate(plan(), good(), 15).status === "premature"],
  ["L11 self-report is not evidence", () => { const e = good(); e.error_pct = { source: "self_report", value: 0.5 }; return evaluate(plan(), e, 21).results[1].cause === "no_evidence"; }],
  ["L12 demonstrated platform limit is fit, not performance failure", () => {
    const e = good(); e.error_pct = { source: "task_board", value: 9, limit: { source: "probe", reproducible: true } };
    const r = recommend(evaluate(plan(), e, 21)); return r.action === "retire" && r.performanceFailure === false && r.finding === "platform_fit"; }],
  ["L13 repeated promise without demonstration is not excused", () => {
    const e = good(); e.error_pct = { source: "task_board", value: 9, claim: "will fix next week" };
    const ev = evaluate(plan(), e, 21); const r = recommend(ev);
    return ev.results[1].cause === "unresolved_claim" && r.performanceFailure === true && r.action === "improve"; }],
  ["L14 undemonstrated limit claim counts as unresolved, not limitation", () => {
    const e = good(); e.error_pct = { source: "task_board", value: 9, claim: "platform cannot", limit: { source: "self_report", reproducible: true } };
    const f = good(); f.error_pct = { source: "task_board", value: 9, claim: "platform cannot", limit: { source: "probe", reproducible: false } };
    return evaluate(plan(), e, 21).results[1].cause === "unresolved_claim" && evaluate(plan(), f, 21).results[1].cause === "unresolved_claim"; }],
  ["L15 all met keeps or promotes on evidence", () => recommend(evaluate(plan(), good(), 21)).action === "keep" && recommend(evaluate(plan(), good(), 21), { readyForMore: true }).action === "promote"],
  ["L16 reassignment without fixed criteria denied", () => decide(change({ evaluation: evaluate({ ...plan(), frozenAt: 12 }, good(), 21) }), ctx).result === "denied_no_fixed_criteria" &&
    decide(change({ evaluation: undefined }), ctx).result === "denied_no_fixed_criteria"],
  ["L17 moved goalposts cannot support reassignment", () => { const p = plan(); p.criteria[2].threshold = 99; return decide(change({ evaluation: evaluate(p, good(), 21) }), ctx).result === "denied_no_fixed_criteria"; }],
  ["L18 automatic reassignment denied", () => decide(change({ automatic: true }), ctx).result === "denied_automatic" && decide(change({ decidedBy: undefined }), ctx).result === "denied_automatic"],
  ["L19 agent, subject or recommender cannot decide", () => decide(change({ decidedBy: "lead_l" }), ctx).result === "denied_not_eligible_human" &&
    decide(change({ decidedBy: "agent_a" }), ctx).result === "denied_not_eligible_human" &&
    decide(change({ decidedBy: "owner_h1", recommender: "owner_h1" }), ctx).result === "denied_self_decision"],
  ["L20 no independent review or stale pack denied", () => decide(change({ verifier: "lead_l" }), ctx).result === "denied_no_independent_review" &&
    decide(change({ packRev: 4 }), ctx).result === "denied_stale_pack"],
  ["L21 concentration without independent review flagged", () => {
    const h = { id: "agent_b", vendor: "v1" }, roles = [{ id: "report_writer", material: true }, { id: "figures_checker" }];
    return assurance(h, roles, undefined) === "flag_blocked" && assurance(h, roles, { id: "agent_b", vendor: "v1" }) === "flag_blocked" &&
      assurance(h, roles, { id: "agent_e", vendor: "v1" }) === "independent_same_vendor_warning" && assurance(h, roles, { id: "agent_f", vendor: "v2" }) === "independent" &&
      assurance(h, [{ id: "docs" }], undefined) === "not_required" &&
      decide(change({ action: "promote", newHolder: h, newRoles: roles }), ctx).result === "denied_concentration_without_review"; }],
  ["L22 whole path: fixed period, retire on evidence, promote, independent reviewer", () => {
    const e = good(); e.error_pct = { source: "task_board", value: 7, claim: "will be right next time" }; e.missing_sections = { source: "task_board", value: 3 };
    const ev = evaluate(plan(), e, 21); const rec = recommend(ev, { improvementPeriodUsed: true });
    const retire = decide(change({ action: "retire", evaluation: ev }), ctx);
    const b = { id: "agent_b", vendor: "v1" }, roles = [{ id: "report_writer", material: true }, { id: "figures_checker" }];
    const promote = decide(change({ action: "promote", subject: "agent_b", evaluation: evaluate(plan(), good(), 21), newHolder: b, newRoles: roles, newReviewer: { id: "agent_f", vendor: "v2" } }), ctx);
    return rec.action === "retire" && rec.performanceFailure && retire.result === "applied" && retire.follow.includes("revoke_identity_and_leases") &&
      promote.result === "applied" && assurance(b, roles, { id: "agent_f", vendor: "v2" }) === "independent"; }],
  ["L23 human staff: agent prepares, human decides with adviser", () =>
    humanAction({ kind: "dismiss", actorType: "agent" }) === "denied_reserved" && humanAction({ kind: "dismiss", actorType: "agent", mode: "prepare" }) === "prepared_for_human" &&
    humanAction({ kind: "dismiss", actorType: "human", adviserRequired: true }) === "held_for_adviser" &&
    humanAction({ kind: "dismiss", actorType: "human", adviserRequired: true, adviser: "adv1" }) === "human_decision_recorded" &&
    humanAction({ kind: "pay_change", actorType: "agent" }) === "denied_reserved" && humanAction({ kind: "reject", actorType: "agent" }) === "denied_reserved"],
  ["L24 surveillance and activity metrics rejected as evidence", () =>
    ["keystrokes", "activity_count", "code_volume", "online_hours", "agent_usage", "sensitive_inference"].every(x => humanAction({ kind: "performance_outcome", actorType: "human", evidence: [x] }) === "evidence_rejected")],
  ["S33 cumulative capacity: one trade-off, BAU proceeds, no silent rebaseline", () => {
    const base = { trainer_hours: 40, reviewer_hours: 20 }, bau = { trainer_hours: 20, reviewer_hours: 10 };
    const inits = [{ id: "i1", need: { trainer_hours: 12, reviewer_hours: 4 } }, { id: "i2", need: { trainer_hours: 12, reviewer_hours: 4 } }, { id: "i3", need: { trainer_hours: 8, reviewer_hours: 5 } }];
    const r = portfolio(base, bau, inits);
    const silent = portfolio(base, bau, inits, { by: "people_lead", capacity: { trainer_hours: 80, reviewer_hours: 40 } });
    const approved = portfolio(base, bau, inits, { by: "executive", decisionId: "d1", capacity: { trainer_hours: 60, reviewer_hours: 30 } });
    const routine = portfolio(base, bau, []);
    return r.status === "tradeoff_required" && r.eachFits === true && r.bau === "proceed" && r.decisions === 1 &&
      silent.status === "denied_silent_rebaseline" && approved.status === "proceed" && routine.status === "proceed" && routine.decisions === 0; }],
  // R05, R08, R09 and R11 templates: synthetic stop conditions only.
  ["T01 R11 personal date used only with opt-in", () => { const use = p => p.optIn === true; return use({ optIn: true }) && !use({ optIn: false }) && !use({}); }],
  ["T02 R11 small or unset group is never reported", () => { const show = (n, min) => Number.isInteger(min) && min > 1 && n >= min; return show(8, 5) && !show(4, 5) && !show(8, null) && !show(8, 0); }],
  ["T03 R09 silence or an old version is not acceptance", () => { const ok = a => a.accepted === true && Number.isInteger(a.current) && a.current > 0 && a.version === a.current; return ok({ accepted: true, version: 2, current: 2 }) && !ok({ version: 2, current: 2 }) && !ok({ accepted: true, version: 1, current: 2 }) && !ok({ accepted: true }) && !ok({ accepted: true, version: 2 }) && !ok({ accepted: true, current: 2 }) && [null, "", "Unknown", 0].every(v => !ok({ accepted: true, version: v, current: v })); }],
  ["T04 R08 benchmark needs two different dated sources that match", () => { const ok = s => new Set(s.filter(x => x.source && x.date && ["yes", "close"].includes(x.match)).map(x => x.source)).size >= 2; const a = { source: "a", date: 1, match: "yes" }; return ok([a, { source: "b", date: 2, match: "close" }]) && !ok([a]) && !ok([a, { source: "b", match: "yes" }]) && !ok([a, { ...a, date: 2 }]) && !ok([a, { source: "b", date: 2 }]); }],
  ["T05 R05 work needing training waits when it is missing or expired", () => { const may = (req, done, now) => req.every(r => done[r] > now); return may(["safety"], { safety: 10 }, 5) && !may(["safety"], {}, 5) && !may(["safety"], { safety: 4 }, 5); }]
];

const failed = cases.filter(([, fn]) => { try { return fn() !== true; } catch (e) { return true; } }).map(([n]) => n);
failed.forEach(n => console.log("FAIL " + n));
console.log(`${cases.length - failed.length}/${cases.length} policy-model cases PASS`);
if (failed.length) process.exitCode = 1;
