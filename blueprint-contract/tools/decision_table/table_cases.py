"""What a decision table says about one case, the table for people, and the check of a people mapping.

A table states a rule and grants nothing: these functions answer what the rule says, nothing more.
"""
from __future__ import annotations

import datetime
import importlib.util
import sys
from pathlib import Path

def _sibling(name):
    """Load a file of this folder by its path, so that the folder runs where it is copied, also with python -I."""
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(name + ".py"))
        sys.modules[name] = module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    return sys.modules[name]

globals().update({k: v for k, v in vars(_sibling("table_format")).items() if not k.startswith("__") and k != "_sibling"})


# ---- what the table says about one case (it states a rule and grants nothing) ----

def approvals(yes):
    """The most approvals that differ both in the person and in the role: two people of one role are one approval, and so is one person in two roles."""
    def most(roles, used):
        return max([most(roles[1:], used)] + [1 + most(roles[1:], used | {w}) for w in {w for r, w in yes if r == roles[0]} - used]) if roles else 0
    return most(sorted({r for r, _ in yes}), frozenset())


def person_state(v, roles):
    """The one function for every person named in a case. ('ok', id), ('blank', None), ('form', why) or ('role', why): the id of a role is no person."""
    if blank(v):
        return "blank", None
    wrong = bad_id(v)
    if wrong:
        return "form", wrong
    if v in roles:
        return "role", f"'{v}' is the id of {'an agent' if roles[v] == 'agent' else 'a'} role, not a person"
    return "ok", v


def asked_roles(d, minutes):
    """Who is asked after this many minutes: the deciders, then the deputy, then the role asked when the decider has not answered. The case judge and the people check both read this."""
    asked = list(d["deciders"])
    if d["on_no_answer"] == "deputy" and minutes >= d["no_answer_after_minutes"]:
        asked.append(d["deputy_role"])
    if "then_decides" in d and minutes >= d["then_after_minutes"]:
        asked.append(d["then_decides"])
    return asked


def deciding_roles(d, minutes):
    """Those of the asked roles whose answer counts as an approval: a deputy who may only investigate does not."""
    return [r for r in asked_roles(d, minutes) if not (r == d.get("deputy_role") and d.get("deputy_may") == "investigate")]


def unknown_relations(d, c, roles):
    """For each relation in 'excluded', who it is. Missing, null, empty or an agent's role id is not known, and what is not known holds."""
    def person(v):
        return person_state(v, roles)[0] == "ok"

    def people(v):
        return isinstance(v, list) and all(person(x) for x in v)
    sets, unknown = {}, []
    for r in d["excluded"]:  # (an id of the wrong form is refused before this, in judge_decision)
        if r == "preparer":
            by, agent = c.get("prepared_by"), c.get("prepared_by_agent") is True
            if not people(by) or (not by and not agent):
                unknown.append("who prepared it (prepared_by, and prepared_by_agent: true where an agent did)")
            sets[r] = set(by) if people(by) else set()
        elif r == "agent_side":
            side = c.get("agent_side")
            if c.get("prepared_by_agent") is True and (not people(side) or not side):
                unknown.append("who owns the agent or set it to work (agent_side)")
            sets[r] = set(side) if people(side) else set()
        elif r == "requester":
            if not person(c.get("requested_by")):
                unknown.append("who asked for it (requested_by)")
            sets[r] = {c.get("requested_by")}
        elif r == "subject":
            sub = c.get("subject")
            if not person(sub):
                unknown.append("who the matter is about (subject, or the word nobody)")
            sets[r] = set() if sub == "nobody" else {sub}
        else:
            ed = c.get("earlier_deciders")
            if not people(ed):
                unknown.append("who decided earlier (earlier_deciders, a list that may be empty)")
            sets[r] = set(ed) if people(ed) else set()
    return sets, unknown


def judge_decision(t, c):
    d = next((x for x in t["decisions"] if x["id"] == c.get("decision")), None)
    if d is None:
        return {"verdict": "refused", "reasons": [f"the table has no decision '{c.get('decision')}'"]}
    kinds = {r["id"]: r["kind"] for r in t["roles"]}
    named = [c.get(k) for k in ("requested_by", "subject")] + [x for k in ("prepared_by", "earlier_deciders", "agent_side") if isinstance(c.get(k), list) for x in c[k]] \
        + [a.get("person") for a in c.get("answers", []) if isinstance(a, dict)]
    wrong = [person_state(v, kinds)[1] for v in named if person_state(v, kinds)[0] == "form"]
    if wrong:
        return {"verdict": "refused", "reasons": [f"refused: {m}" for m in wrong]}
    rel, unknown = unknown_relations(d, c, kinds)
    waited = c.get("working_minutes_waited") if d["clock"] == "working" and c.get("working_minutes_waited") is not None else c.get("minutes_waited", 0)
    asked = asked_roles(d, waited)
    then_asked = "then_decides" in d and waited >= d["then_after_minutes"]
    reasons, yes, no = [], set(), set()
    for a in c.get("answers", []):
        who, role = a.get("person"), a.get("role")
        why = [f"'{who}' is excluded as the {r}" for r in d["excluded"] if who in rel[r] and who is not None]
        if role not in asked or kinds.get(role) != "person":
            why.append(f"the role '{role}' may not decide this")
        state, note_ = person_state(who, kinds)
        if state == "blank":
            why.append("who answered is not known")
        elif state == "role":
            why.append(note_)
        if blank(a.get("table_revision")) or blank(a.get("content")):
            why.append("an answer names the table revision and the content it was given for")
        elif blank(c.get("content")):
            why.append("the content in front of it is not known")
        elif a["table_revision"] != t["revision"]:
            why.append(f"it was given for revision {a['table_revision']} of the table, which is now revision {t['revision']}")
        elif a["content"] != c.get("content"):
            why.append("it was given for other content than the one in front of it now")
        if blank(a.get("given_at")) or a.get("given_at") != "record_owner":
            why.append("every decision is answered in exactly one place, the one the owner of the record names; this answer was given elsewhere")
        if not why and role == d.get("deputy_role") and d.get("deputy_may") == "investigate":
            reasons.append(f"not an approval: the deputy role '{role}' may only investigate")
        elif why:
            reasons += [f"refused answer: {w}" for w in why]
        elif a.get("answer") == "yes":
            yes.add((role, who))
        elif a.get("answer") == "no":
            no.add(who)
        else:
            reasons.append(f"refused answer from '{who}': only yes or no is an answer")
    if no:
        return {"verdict": "declined", "reasons": reasons + ["a valid no stands"]}
    if unknown:
        return {"verdict": "waiting", "reasons": reasons + [f"not known: {u}; what is not known holds, so nothing is counted" for u in unknown]}
    count = approvals(yes)
    if count >= d["approvals_required"]:
        return {"verdict": "met", "reasons": reasons + [f"{count} of {d['approvals_required']} approvals from different people in different roles; the table grants nothing, the business's own control does"]}
    reasons.append(f"{count} of {d['approvals_required']} approvals" + ("; each must come from another person in another role" if yes else ""))
    if waited >= d["no_answer_after_minutes"]:
        step = {"stay_open": "it stays open and is shown again", "deputy": f"the deputy role '{d.get('deputy_role')}' is asked as well; still no answer stays open",
                "decline": "it is declined", "stop": "the workflow stops and a person is told"}[d["on_no_answer"]]
        more = f"; after {d['then_after_minutes']} minutes the role '{d['then_decides']}' is asked as well" if "then_decides" in d else ""
        more += "; it stays open without their answer" if then_asked else ""
        return {"verdict": "refused" if any(r.startswith("refused") for r in reasons) else "no_answer", "then": d["on_no_answer"], "reasons": reasons + [f"no answer after {d['no_answer_after_minutes']} minutes: {step}{more}; never yes"]}
    return {"verdict": "refused" if any(r.startswith("refused") for r in reasons) else "waiting", "reasons": reasons}


def judge_lowering(t, c):
    x = next((y for y in t["lower_when"] if y["condition"] == c.get("condition")), None)
    cur = c.get("current_level")
    if x is None or cur not in LEVELS:
        return {"verdict": "refused", "reasons": ["unknown condition or level"]}
    state, who = c.get("state"), t["on_lowered"]
    if state == "not_happened":
        return {"verdict": "keeps", "level": cur, "reasons": ["the condition did not happen"]}
    if state == "not_known":
        if x["if_not_known"] == "keep_and_show":
            return {"verdict": "keeps_and_shows", "level": cur, "reasons": [f"no answer from the source: the level is kept and shown to '{who['role']}'"]}
    elif state != "happened":
        return {"verdict": "refused", "reasons": ["state must be happened, not_happened or not_known"]}
    new = x["falls_to"] if rank(x["falls_to"]) < rank(cur) else cur
    return {"verdict": "lowered", "level": new, "carries_on": who["role"], "work_under_way": who["work_under_way"],
            "reasons": [f"{x['condition']}{' (not known)' if state == 'not_known' else ''}: from '{cur}' to '{new}'; '{who['role']}' carries on by hand; work under way: {who['work_under_way']}"]}


def level_in_force(t, level, c=None, dated=True):
    """One function for a level's ceiling, start and end. Never above max_level (cut to it); from level_set_on only (before: prepare); to the earlier of
    level_until and level_days_max days after it, and that day counts; anything unreadable or past: prepare. Dates are days in the business's own time zone.
    A case about a level (dated=True) needs its dates: without them the level is prepare. Returns (level, cut, lowered, why)."""
    c = c or {}
    cur, cut, why = level, False, []
    if rank(cur) > rank(t["max_level"]):
        cur, cut = t["max_level"], True
        why.append(f"'{level}' is above max_level, so it is cut to '{cur}'")
    if rank(cur) <= rank("prepare") or (not dated and not any(k in c for k in ("level_set_on", "level_until", "today"))):
        return cur, cut, False, why
    start, end, today = day_of(c.get("level_set_on")), day_of(c.get("level_until")), day_of(c.get("today"))
    most = t.get("level_days_max")
    if start is None or end is None or today is None:
        why.append("level_set_on, level_until or today cannot be read")
    elif end < start:
        why.append(f"the end date {end} is before the day it was set, {start}")
    elif today < start:
        why.append(f"the level starts on {start}; until then it is prepare")
    else:
        last = min(end, start + datetime.timedelta(days=most)) if most is not None else end
        if today <= last:
            return cur, cut, False, why + [f"valid until {last}"]
        why.append(f"the level ended on {last}" + (f" (the earlier of {end} and {most} days after {start})" if last != end else ""))
    return "prepare", cut, True, why


def judge_level(t, c):
    cur = c.get("level")
    if cur not in LEVELS:
        return {"verdict": "refused", "reasons": ["unknown level"]}
    level, cut, lowered, why = level_in_force(t, cur, c)
    if lowered:
        return {"verdict": "lowered", "level": "prepare", "carries_on": t["on_lowered"]["role"], "work_under_way": t["on_lowered"]["work_under_way"],
                "reasons": ["; ".join(why) + f": the level falls to 'prepare' and is never continued silently; only {t['level_owner']} sets it again"]}
    return {"verdict": "cut" if cut else "keeps", "level": level, "reasons": why or ["no end date is needed at this level"]}


def judge_situation(t, c):
    """What the agent does in a situation at a level: the table's outcome, or what it can do at that level (never more)."""
    s = next((x for x in t["situations"] if x["when"] == c.get("when")), None)
    level = c.get("level")
    if s is None or level not in LEVELS:
        return {"verdict": "refused", "reasons": ["unknown situation or level"]}
    level, cut, lowered, why = level_in_force(t, level, c, dated=False)
    if level == "off":
        return {"verdict": "off", "reasons": why + ["the workflow is off: nothing is done"]}
    if rank(OUT_MIN[s["outcome"]]) > rank(level):
        return {"verdict": "prepare", "reasons": why + [f"the outcome '{s['outcome']}' needs level '{OUT_MIN[s['outcome']]}'; at '{level}' the agent only prepares and a person picks it up"]}
    r = {"verdict": s["outcome"], "reasons": why + [f"{SITUATIONS[s['when']]}: {OUTCOMES[s['outcome']]}"]}
    if "decision" in s:
        r["decision"] = s["decision"]
    return r


def judge_use(t, c):
    cls, mp = t["data"]["class"], t["data"]["max_place"]
    rec = c.get("record", {})
    why = []
    if c.get("use") not in USES:
        why.append(f"use must be one of {', '.join(USES)}")
    if c.get("agent_access") is not True:
        why.append(f"the agent has no access for the {c.get('use')}")
    approved = [CLASSES.index(k) for k in rec.get("classes", []) if k in CLASSES]
    if not approved or max(approved) < CLASSES.index(cls):
        why.append(f"the provider of the {c.get('use')} is not approved for '{cls}' in the business's record" + (" (restricted needs it named)" if cls == "restricted" else ""))
    place = rec.get("place")
    if place not in PLACES or PLACES.index(place) > PLACES.index(mp["place"]) or (mp["place"] == "region" == place and rec.get("region") != mp.get("region")):
        why.append(f"the provider's processing place does not fit '{mp['place']}'" + (f" {mp['region']}" if "region" in mp else ""))
    return {"verdict": "wait" if why else "met", "reasons": why or ["both permissions are there: access of the agent, and approval of the provider for the class"]}


def show(t, lang="en"):
    L = lambda s="": print(s)
    name = lambda v: v.get(lang, v["en"])
    L(f"{name(t['title'])}  [{t['workflow_id']}, revision {t['revision']}]")
    L(f"Starts at: off.  Highest a business may set: {t['max_level']}" + (f", for at most {t['level_days_max']} days at a time" if "level_days_max" in t else "") + f".  Only {t['level_owner']} sets a level, and coming back up always needs them.")
    L("This file states a rule and proposes. It grants nothing. Whether a tool enforces it, only checks it when data is handed over, or only")
    L("records what was declared, depends on the tool, and the tool says which.")
    L(); L("WHAT THE AGENT DOES")
    for s in t["situations"]:
        L(f"  {SITUATIONS[s['when']]:<52} -> {OUTCOMES[s['outcome']]}" + (f" ({s['decision']})" if "decision" in s else ""))
    L(); L("WHO DECIDES (the ones that do most harm if nobody acts come first)")
    for d in sorted(t["decisions"], key=lambda x: NOBODY_ACTS.index(x["if_nobody_acts"])):
        L(f"  {name(d['title'])} ({d['id']}), if nobody acts: {d['if_nobody_acts']}")
        L(f"    {' or '.join(d['deciders'])}; {'1 approval, by any one of them' if d['approvals_required'] == 1 else str(d['approvals_required']) + ' approvals, each from another person in another role'}; not: {', '.join(d['excluded']) or 'nobody excluded'}")
        L(f"    risk {d['risk']}, {'can' if d['reversible'] else 'cannot'} be undone; no answer after {d['no_answer_after_minutes']} min: " +
          (f"ask {d['deputy_role']}, who may only {d['deputy_may']}" + (f"; after {d['then_after_minutes']} min ask {d['then_decides']}" if "then_decides" in d else "") if d["on_no_answer"] == "deputy" else d["on_no_answer"].replace("_", " ")) + " (never yes)")
        L(f"    answered in one place, named by the owner of the record ({d['record_kind']}); about {', '.join(d['decision_about'])}; {d['clock']} clock")
    L(); L("LIMITS  " + (", ".join(f"{x['number']} {x['unit']} per {x['period']}" for x in t["limits"]) or "none"))
    L(); L("THE LEVEL FALLS BY ITSELF")
    for x in t["lower_when"]:
        n = f" ({x['number']} per {x['period']})" if "number" in x else ""
        L(f"  {x['condition']}{n} -> {x['falls_to']}; if the source gives no answer: " + ("lower it" if x["if_not_known"] == "lower" else "keep it and show it"))
    o = t["on_lowered"]
    L(f"  Then {o['role']} carries on by hand; work under way: {o['work_under_way'].replace('_', ' ')}.")
    r = t["raise_needs"]
    L(); L("BEFORE ANYONE RECOMMENDS A HIGHER LEVEL")
    L(f"  {r['cases_checked']} cases checked afterwards over {r['over']['number']} {r['over']['period']}(s); at most {r['corrections_at_most']} corrections;")
    L(f"  at least {r['difficult_cases_at_least']} difficult case(s); no serious error open. A person's approval of a case does not count as a checked case.")
    L("  The result is only a recommendation to the owner.")
    d = t["data"]
    L(); L(f"DATA  class {d['class']} (most sensitive part: {', '.join(p['part'] for p in d['parts'] if p['class'] == d['class'])}); processed at most: "
      + d["max_place"]["place"] + (f" {d['max_place']['region']}" if "region" in d["max_place"] else ""))
    L("  Main model, replacement model and any outside tool each need both: the agent's access and the provider's approval for this class")
    L("  in the business's own record, which is never in this file.")


JUDGES = {"decision": judge_decision, "lowering": judge_lowering, "use": judge_use, "level": judge_level, "situation": judge_situation}
EXPECT_KEYS = ("verdict", "then", "level", "carries_on", "decision")


def run_case(t, c):
    """The table's answer to one case, compared with what the case expects. Returns (answer, differences)."""
    if not isinstance(c, dict) or c.get("kind") not in JUDGES:
        return None, ["kind must be decision, lowering, use, level or situation"]
    e = c.get("expect")
    if not isinstance(e, dict) or "verdict" not in e or any(k not in EXPECT_KEYS for k in e):
        return None, [f"a case holds 'expect' with a verdict, and where they matter {', '.join(EXPECT_KEYS[1:])}"]
    r = JUDGES[c["kind"]](t, c)
    return r, [f"expected {k} {e[k]!r}, got {r.get(k)!r}" for k in e if r.get(k) != e[k]]


def people_problems(t, m):
    """The business's own mapping of roles to people (never put in a repository): refusals, and warnings by decision."""
    bad, warn = [], []
    top = m if isinstance(m, dict) else {}
    if not isinstance(m, dict) or "roles" not in m or any(k not in ("roles", "agent_side") for k in m):
        return ["the people file holds 'roles' (role id to a list of person ids) and optionally 'agent_side' (a list of person ids)"], []
    kinds = {r["id"]: r["kind"] for r in t["roles"]}
    roles = top["roles"]
    if not isinstance(roles, dict) or not all(isinstance(v, list) and all(isinstance(x, str) and x for x in v) for v in roles.values()):
        return ["roles must map each role id to a list of person ids"], []
    for r, ids in roles.items():
        bad += [f"{bad_id(i, True) or person_state(i, kinds)[1]}, in the role '{r}'" for i in ids if person_state(i, kinds)[0] != "ok"]   # the same rule as for a person in a case
        if r not in kinds:
            bad.append(f"the role '{r}' is not in the table")
        elif kinds[r] == "agent" and ids:
            bad.append(f"{', '.join(ids)} is mapped to the agent role '{r}': only people hold a role of people")
    for r, k in kinds.items():
        if k == "person" and not roles.get(r):
            bad.append(f"the person role '{r}' has nobody")
    side = top.get("agent_side", [])
    if not isinstance(side, list) or not all(isinstance(x, str) and x for x in side):
        return bad + ["agent_side must be a list of person ids"], warn
    bad += [f"{bad_id(i, True) or person_state(i, kinds)[1]}, in agent_side" for i in side if person_state(i, kinds)[0] != "ok"]
    if bad:
        return bad, warn

    def can(d, roles_asked, out):
        """Whether these roles can give the approvals needed, from different people in different roles, with these people out."""
        pools = [[x for x in roles.get(r, []) if x not in out] for r in roles_asked]

        def pick(i, used, need):
            if need == 0:
                return True
            if i == len(pools):
                return False
            return any(pick(i + 1, used | {x}, need - 1) for x in pools[i] if x not in used) or (len(pools) - i > need and pick(i + 1, used, need))
        return pick(0, frozenset(), d["approvals_required"])

    def first(d, out):
        """The first moment, in minutes, at which the roles asked by then (the same as the case judge asks) can decide, or None: never."""
        moments = sorted({0} | ({d["no_answer_after_minutes"]} if d["on_no_answer"] == "deputy" else set()) | ({d["then_after_minutes"]} if "then_decides" in d else set()))
        return next((m for m in moments if can(d, deciding_roles(d, m), out)), None)

    def next_after(d, m):
        return sorted(set(deciding_roles(d, m)) - set(deciding_roles(d, max([x for x in [0, d.get("no_answer_after_minutes", 0), d.get("then_after_minutes", 0)] if x < m] or [0]))))
    for d in t["decisions"]:
        certain = set(side) if "agent_side" in d["excluded"] else set()
        when = first(d, certain)
        label = " (with the agent side out)" if certain else ""
        if when is None:
            bad.append(f"{d['id']} needs {d['approvals_required']} approval(s) from different people in different roles, and nobody can ever decide it with this mapping{label}")
            continue
        if when > 0:
            warn.append(f"the first deciders of {d['id']} can't decide with this mapping{label}; {', '.join(next_after(d, when))} is asked next, after {when} minutes")
        if not [r for r in d["excluded"] if r != "agent_side" or not side]:
            continue  # nothing in this decision's own exclusions could take a person out
        everyone = {x for m in (0, d.get("no_answer_after_minutes", 0), d.get("then_after_minutes", 0)) for r in deciding_roles(d, m) for x in roles.get(r, [])}
        for x in sorted(everyone - certain):
            m = first(d, certain | {x})
            if m is None:
                warn.append(f"with person {x} excluded, {d['id']} can't be decided")
            elif m > when:
                warn.append(f"with person {x} excluded, the first decider of {d['id']} isn't available; {', '.join(next_after(d, m))} is asked next, after {m} minutes")
    return bad, warn
