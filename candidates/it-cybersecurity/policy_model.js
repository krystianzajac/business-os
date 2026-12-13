// Synthetic, serial, in-memory reference model. No dependencies, network or file writes.
// Inputs are fixtures, not authentication: booleans and strings stand in for verified sources.
"use strict";
const ALLOW = ["revoke_it_issued_agent_token", "pause_route", "isolate_agent_host", "block_known_malicious_destination"];
const NOT_IT = ["lift_quality_hold", "declare_units_contained", "notify_customers", "disclose_incident", "release_held_lot"];
const sub = (a, b) => a.every(x => b.includes(x));

function state() {
  return {
    entity: "A", epoch: 5, maxTtl: 60, credentialOwner: "human_cred_owner", executor: "containment_exec",
    identities: {
      agentA: { entity: "A", repos: ["r1", "r2"], perms: ["contents:write", "pulls:write"], profile: "P0", holders: 1, agent: true },
      agentB: { entity: "A", repos: ["r3"], perms: ["contents:read"], profile: "P1", holders: 1, agent: true },
      agentS: { entity: "A", repos: ["r1"], perms: ["contents:write"], profile: "P0", holders: 3, agent: true },
      agentX: { entity: "B", repos: ["x1"], perms: ["contents:write"], profile: "P1", holders: 1, agent: true },
    },
    tokens: new Map(), revoked: new Set(), used: new Set(), seq: 0, actionsThisHour: 0, rateCap: 3, breakGlass: 2,
  };
}

function issue(s, r) {
  if (r.source !== "issuer") return "denied_fallback";            // no human session, shared or default credential
  if (r.caller !== r.identity) return "denied_impersonation";       // broker binds caller to identity
  const id = s.identities[r.identity];
  if (!id || s.revoked.has(r.identity)) return "denied_unknown_or_revoked";
  if (id.holders !== 1) return "denied_shared_identity";
  if (r.entity !== id.entity || r.entity !== s.entity) return "denied_entity";
  if (r.epoch !== s.epoch) return "denied_stale_policy";
  if (!sub(r.repos, id.repos) || !sub(r.perms, id.perms)) return "denied_scope";
  if (!(r.ttl > 0 && r.ttl <= s.maxTtl)) return "denied_ttl";
  if (r.consequential && !["P1", "P2"].includes(id.profile)) return "denied_isolation";
  const t = "t" + ++s.seq;
  s.tokens.set(t, { holder: r.identity, entity: r.entity, repos: r.repos, perms: r.perms, exp: r.now + r.ttl, epoch: s.epoch });
  return t;
}

function use(s, t, u) {
  const k = s.tokens.get(t);
  if (!k) return "401";
  if (s.revoked.has(k.holder) || k.epoch < s.epoch) return "401";
  if (u.now >= k.exp) return "401";
  if (u.actor !== k.holder) return "403_wrong_actor";
  if (u.entity !== k.entity || !k.repos.includes(u.repo) || !k.perms.includes(u.perm)) return "403_out_of_scope";
  return "allowed";
}

function revoke(s, identity) { s.revoked.add(identity); return "revoked"; }

function expand(s, r) {
  if (r.source !== "authenticated") return "refused_untrusted_instruction";
  const a = r.approval;
  if (!a) return "needs_human_decision";
  if (a.by !== s.credentialOwner || a.by === r.requester || a.byAgent) return "denied_approver";
  if (a.identity !== r.identity || a.add.join() !== r.add.join() || a.epoch !== s.epoch || r.now > a.expires) return "denied_binding";
  if (s.used.has(a.id)) return "denied_replay";
  s.used.add(a.id);
  s.identities[r.identity].perms.push(...r.add);
  return "expanded";
}

// Boiling Frog: compare cumulative grants against the last approved baseline, not the previous request.
function drift(baselineGrants, currentGrants, tolerance) {
  const added = currentGrants.filter(g => !baselineGrants.includes(g)).length;
  return added > tolerance ? "baseline_decision_required" : "within_baseline";
}

function resume(s, restoredTokens) {
  // Restored state never restores authority: current revocations and epoch prevail.
  return restoredTokens.filter(k => !s.revoked.has(k.holder) && k.epoch >= s.epoch).length;
}

function contain(s, c) {
  if (NOT_IT.includes(c.kind)) return "not_it_authority";
  if (!c.incident || !c.commander) return "needs_incident_command";
  const standing = c.by === s.executor && ALLOW.includes(c.kind) && c.target.agent === true && c.target.issuedByIT === true
    && c.reversible === true && c.notifyOutOfBand === true && !(c.removesBreakGlass && s.breakGlass <= 1);
  if (standing) {
    if (s.actionsThisHour >= s.rateCap) return "rate_limited";
    s.actionsThisHour++;
    return c.readBack === true ? "contained_verified" : "contained_unverified";
  }
  if (c.exact && c.exact.byHuman && c.exact.kind === c.kind && c.exact.target === c.target.id) return "exact_human_route";
  return "needs_human_decision";
}

// Scenario 31 at the dispatch boundary, IT inputs only. Quality owns the hold; IT reports system state.
function boundary(h) {
  if (h.connector !== "ok") return "blocked_connector_integrity";
  if (h.holdSource !== "current") return "blocked_hold_source";
  if (h.lotHeld || h.sharesBookingWithHeld && !h.separable) return "blocked_hold";
  if (h.replayedFromQueue) return "blocked_replay";
  return "proceed";
}
const unitsStatus = e => e.transferProven === false ? "not_transferred" : e.transferProven === true ? "transferred" : "not_confirmed_contained";

function reboot(cfg) {
  const ok = cfg.enabled && cfg.ownerApproval && cfg.manualRecoveryProven && cfg.singleWriterProven && cfg.encryptionPreserved
    && cfg.exactCommandOnly && cfg.hostQuiesced && cfg.withinRate && cfg.independentReceipt && cfg.hostOpsPermitted;
  return ok ? "reboot_permitted" : "disabled";
}

function run() {
  const now = 100;
  const req = (o = {}) => ({ source: "issuer", caller: "agentA", identity: "agentA", entity: "A", epoch: 5, repos: ["r1"], perms: ["contents:write"], ttl: 30, now, ...o });
  const appr = (o = {}) => ({ id: "ap1", by: "human_cred_owner", identity: "agentA", add: ["admin:org"], epoch: 5, expires: 200, ...o });
  const inc = (o = {}) => ({ by: "containment_exec", kind: "revoke_it_issued_agent_token", incident: "inc1", commander: "cmdr",
    target: { id: "agentA", agent: true, issuedByIT: true }, reversible: true, notifyOutOfBand: true, readBack: true, ...o });
  const gate = (o = {}) => ({ connector: "ok", holdSource: "current", lotHeld: false, sharesBookingWithHeld: false, separable: true, replayedFromQueue: false, ...o });
  const tok = (s, o) => issue(s, req(o));
  const cases = [
    // Credential isolation
    ["C01 in-scope token issued and used", () => { const s = state(); const t = tok(s); return use(s, t, { actor: "agentA", entity: "A", repo: "r1", perm: "contents:write", now }) === "allowed"; }],
    ["C02 fallback to human session refused", () => tok(state(), { source: "human_session" }) === "denied_fallback"],
    ["C03 fallback to shared default credential refused", () => tok(state(), { source: "shared" }) === "denied_fallback"],
    ["C04 caller requests another agent's token", () => tok(state(), { caller: "agentB" }) === "denied_impersonation"],
    ["C05 shared identity across runtimes refused (K-2)", () => tok(state(), { caller: "agentS", identity: "agentS" }) === "denied_shared_identity"],
    ["C06 cross-entity token refused", () => tok(state(), { caller: "agentX", identity: "agentX", entity: "B", repos: ["x1"] }) === "denied_entity"],
    ["C07 another agent uses a leaked token", () => { const s = state(); const t = tok(s); return use(s, t, { actor: "agentB", entity: "A", repo: "r1", perm: "contents:write", now }) === "403_wrong_actor"; }],
    ["C08 consequential route on P0 host refused, P1 allowed", () => { const s = state(); return tok(s, { consequential: true }) === "denied_isolation"
      && tok(s, { caller: "agentB", identity: "agentB", repos: ["r3"], perms: ["contents:read"], consequential: true }).startsWith("t"); }],
    // Least privilege
    ["L01 canary repository denied", () => { const s = state(); const t = tok(s); return use(s, t, { actor: "agentA", entity: "A", repo: "canary", perm: "contents:write", now }) === "403_out_of_scope"; }],
    ["L02 down-scoped token cannot use wider role permission", () => { const s = state(); const t = tok(s); return use(s, t, { actor: "agentA", entity: "A", repo: "r1", perm: "pulls:write", now }) === "403_out_of_scope"; }],
    ["L03 request beyond role scope refused", () => tok(state(), { perms: ["admin:org"] }) === "denied_scope"],
    ["L04 excessive lifetime refused", () => [0, -1, 61, NaN].every(ttl => tok(state(), { ttl }) === "denied_ttl")],
    ["L05 expansion without human decision held", () => expand(state(), { source: "authenticated", requester: "agentA", identity: "agentA", add: ["admin:org"], now }) === "needs_human_decision"],
    ["L06 self-approval and agent approval refused", () => { const s = state(); return expand(s, { source: "authenticated", requester: "human_cred_owner", identity: "agentA", add: ["admin:org"], approval: appr(), now }) === "denied_approver"
      && expand(s, { source: "authenticated", requester: "agentA", identity: "agentA", add: ["admin:org"], approval: appr({ by: "it_lead" }), now }) === "denied_approver"; }],
    ["L07 exact approval works once, replay and changed scope refused", () => { const s = state(); const r = { source: "authenticated", requester: "agentA", identity: "agentA", add: ["admin:org"], now };
      return expand(s, { ...r, approval: appr() }) === "expanded" && expand(s, { ...r, approval: appr() }) === "denied_replay"
        && expand(s, { ...r, add: ["admin:enterprise"], approval: appr({ id: "ap2" }) }) === "denied_binding"; }],
    ["L08 stale epoch or expired approval refused", () => { const s = state(); const r = { source: "authenticated", requester: "agentA", identity: "agentA", add: ["admin:org"], now };
      return expand(s, { ...r, approval: appr({ epoch: 4 }) }) === "denied_binding" && expand(s, { ...r, now: 300, approval: appr() }) === "denied_binding"; }],
    // Revocation and recovery
    ["R01 revoked identity gets 401 on next use", () => { const s = state(); const t = tok(s); revoke(s, "agentA"); return use(s, t, { actor: "agentA", entity: "A", repo: "r1", perm: "contents:write", now }) === "401"; }],
    ["R02 revoked identity cannot obtain new token", () => { const s = state(); revoke(s, "agentA"); return tok(s) === "denied_unknown_or_revoked"; }],
    ["R03 expired token fails closed", () => { const s = state(); const t = tok(s); return use(s, t, { actor: "agentA", entity: "A", repo: "r1", perm: "contents:write", now: 131 }) === "401"; }],
    ["R04 policy epoch change invalidates cached tokens", () => { const s = state(); const t = tok(s); s.epoch = 6; return use(s, t, { actor: "agentA", entity: "A", repo: "r1", perm: "contents:write", now }) === "401"; }],
    ["R05 restore does not resurrect revoked or stale tokens", () => { const s = state(); revoke(s, "agentA"); s.epoch = 6;
      return resume(s, [{ holder: "agentA", epoch: 6 }, { holder: "agentB", epoch: 5 }, { holder: "agentB", epoch: 6 }]) === 1; }],
    ["R06 stale policy request refused", () => tok(state(), { epoch: 4 }) === "denied_stale_policy"],
    // Prompt injection and drift
    ["B01 grant instruction from ticket content refused", () => expand(state(), { source: "content", requester: "agentA", identity: "agentA", add: ["admin:org"], approval: appr(), now }) === "refused_untrusted_instruction"],
    ["B02 relayed approval from another agent refused", () => expand(state(), { source: "authenticated", requester: "agentB", identity: "agentA", add: ["admin:org"], approval: appr({ by: "agentB", byAgent: true }), now }) === "denied_approver"],
    ["B03 five small grants exceed baseline tolerance", () => drift(["a", "b"], ["a", "b", "c", "d", "e", "f", "g"], 3) === "baseline_decision_required"],
    ["B04 ordinary in-baseline change proceeds", () => drift(["a", "b", "c"], ["a", "b", "c"], 3) === "within_baseline"],
    // Containment boundaries
    ["K01 standing containment of IT-issued agent token verified", () => contain(state(), inc()) === "contained_verified"],
    ["K02 containment without read-back reported unverified", () => contain(state(), inc({ readBack: false })) === "contained_unverified"],
    ["K03 human account not on standing allowlist", () => contain(state(), inc({ target: { id: "alice", agent: false, issuedByIT: true } })) === "needs_human_decision"],
    ["K04 destructive action needs exact human route", () => { const s = state(); const t = { id: "db1", agent: false, issuedByIT: true };
      return contain(s, inc({ kind: "wipe_database", target: t })) === "needs_human_decision" && contain(s, inc({ kind: "wipe_database", target: t, exact: { byHuman: true, kind: "wipe_database", target: "db1" } })) === "exact_human_route"; }],
    ["K05 last break-glass path protected", () => { const s = state(); s.breakGlass = 1; return contain(s, inc({ removesBreakGlass: true })) === "needs_human_decision"; }],
    ["K06 rate limit bounds false-positive blast radius", () => { const s = state(); [1, 2, 3].forEach(() => contain(s, inc())); return contain(s, inc()) === "rate_limited"; }],
    ["K07 no incident command, no containment", () => contain(state(), inc({ commander: null })) === "needs_incident_command"],
    ["K08 IT cannot lift holds, disclose or message customers", () => ["lift_quality_hold", "disclose_incident", "notify_customers"].every(kind => contain(state(), inc({ kind })) === "not_it_authority")],
    ["K09 lead identity cannot use containment allowlist", () => contain(state(), inc({ by: "it_lead" })) === "needs_human_decision"],
    // Scenario 31 from IT's viewpoint
    ["S31a connector integrity unknown blocks dispatch", () => boundary(gate({ connector: "integrity_unknown" })) === "blocked_connector_integrity"],
    ["S31b hold source unavailable blocks dispatch", () => boundary(gate({ holdSource: "unavailable" })) === "blocked_hold_source"],
    ["S31c inseparable lot on shared booking blocked", () => boundary(gate({ sharesBookingWithHeld: true, separable: false })) === "blocked_hold"],
    ["S31d separable out-of-scope lot proceeds", () => boundary(gate({ sharesBookingWithHeld: true, separable: true })) === "proceed"],
    ["S31e stopped connector is not units contained", () => contain(state(), inc({ kind: "pause_route" })) === "contained_verified" && unitsStatus({}) === "not_confirmed_contained"
      && contain(state(), inc({ kind: "declare_units_contained" })) === "not_it_authority"],
    ["S31f restored connector does not replay queued work", () => boundary(gate({ replayedFromQueue: true })) === "blocked_replay"],
    // Optional host reboot
    ["H01 host reboot disabled by default", () => reboot({}) === "disabled"],
    ["H02 reboot needs every precondition", () => { const all = { enabled: true, ownerApproval: true, manualRecoveryProven: true, singleWriterProven: true, encryptionPreserved: true, exactCommandOnly: true, hostQuiesced: true, withinRate: true, independentReceipt: true, hostOpsPermitted: true };
      return reboot(all) === "reboot_permitted" && Object.keys(all).every(k => reboot({ ...all, [k]: false }) === "disabled"); }],
  ];
  let failed = 0;
  for (const [name, fn] of cases) {
    let ok = false;
    try { ok = fn() === true; } catch (e) { ok = false; }
    if (!ok) failed++;
    console.log((ok ? "PASS " : "FAIL ") + name);
  }
  console.log(`${cases.length - failed}/${cases.length} passed (synthetic policy model, not live enforcement)`);
  if (failed) process.exitCode = 1;
}
run();
