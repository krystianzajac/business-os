#!/usr/bin/env python3
"""Decision table of a workflow: check it, show it to people, and test a case against it.

Python 3.9 standard library only. Reads the files it is given, writes nothing, contacts nothing.
The file only proposes. It grants nothing, and no field of it can raise a level.

  check FILE [--previous OLDER] [--people FILE]   refuse what breaks the rules (exit 1), or print "ok"; with --previous also
                                  refuse a revision that raises a level or loosens what lowers one
  show FILE                       the table for people
  case FILE CASE                  what the table says about one case, compared with the case's own expect (exit 1 on a difference)
  cases FILE FOLDER               every case file of a folder
"""
from __future__ import annotations

import argparse
import datetime
import json
import re
import sys
from decimal import Decimal
from pathlib import Path

SCHEMA = "decision-table/0.1"
LEVELS = ("off", "prepare", "ask", "act_and_tell", "act")
OUTCOMES = {"act": "act", "act_and_tell": "act and tell", "ask": "ask", "recover_first": "recover first"}
OUT_MIN = {"recover_first": "prepare", "ask": "ask", "act_and_tell": "act_and_tell", "act": "act"}  # the lowest level at which an outcome can happen
OUT_RANK = {"recover_first": 0, "ask": 1, "act_and_tell": 2, "act": 3}
SITUATIONS = {"normal": "Evidence complete, consistent and fresh", "evidence_missing": "Evidence missing",
              "evidence_contradictory": "Evidence contradicts itself", "evidence_old": "Evidence old",
              "first_time_or_changed": "A new or changed party, or a first of its kind"}
RECOVER = ("evidence_missing", "evidence_contradictory", "evidence_old")
RELATIONS = ("preparer", "requester", "subject", "earlier_decider", "agent_side")
NOBODY_ACTS = ("harm", "money", "delay", "none")  # what happens if nobody acts; sorts the open questions, worst first
ABOUT = ("money", "access", "contract", "irreversible", "ordinary")  # set by whoever writes the table, never derived from a title
CLOCKS = ("working", "calendar")  # working: the business's own working hours, known to the system that counts; unknown there = calendar
DEPARTMENTS = ("coding", "customer-experience", "executive-management", "finance", "gtm", "it-cybersecurity", "legal-compliance", "operations", "people-culture",
               "project-management", "quality-management")
RECORD_KIND = re.compile(r"[a-z][a-z0-9-]{1,30}\.[a-z][a-z0-9-]{1,40}")
CURRENCY = re.compile(r"[A-Z]{3}")
LANG = re.compile(r"[a-z]{2}")
DEPUTY_MAY = ("decide", "investigate")
NO_ANSWER = ("stay_open", "deputy", "decline", "stop")
RISKS = ("INTERNAL_LOW", "ROUTINE_BOUNDED", "NEW_OR_CHANGED", "CONSEQUENTIAL")  # PROHIBITED is not decided by anybody
UNITS = ("count", "amount")
PERIODS = ("hour", "day", "week", "month")
CONDITIONS = {"source_unreadable": False, "limit_passed": False, "duplicate_effect": False, "serious_error_found": False,
              "access_withdrawn": False, "evidence_too_old": True, "errors_found_later": True, "missed_deadline": True,
              "no_sign_of_life": True}  # True: a number and a period are stated
NOT_KNOWN = ("lower", "keep_and_show")
WORK = ("finish", "hold", "hand_over")
CLASSES = ("public", "internal", "confidential", "restricted")
PLACES = ("own_machine", "region", "anywhere")
CEILING = {"public": "anywhere", "internal": "anywhere", "confidential": "region", "restricted": "region"}
USES = ("main_model", "replacement_model", "outside_tool")
NAME = re.compile(r"[a-z][a-z0-9]*(-[a-z0-9]+)*")
WORKFLOW = re.compile(r"[a-z][a-z0-9-]{1,30}\.[a-z][a-z0-9-]{1,60}")
REGION = re.compile(r"[A-Z]{2,3}")
DECIMAL = re.compile(r"(0|[1-9][0-9]{0,15})(\.[0-9]{1,12})?")
CODE_CHARS = re.compile(r"[{}\[\]<>=;$`|\\]")
LEVEL_WORDS = re.compile(r"(?i)\b(rais\w*|promot\w*|upgrad\w*|level[ _-]?up|escalat\w*)\b")
YES_WORDS = ("yes", "approve", "approved", "assume_yes", "act", "proceed", "continue", "allow", "grant", "accept")
FOREVER = 43200


def day_of(text):
    """A real calendar day in the one spelling YYYY-MM-DD, or None."""
    if not isinstance(text, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text):
        return None
    try:
        return datetime.date.fromisoformat(text)
    except ValueError:
        return None


def rank(level):
    return LEVELS.index(level)


def _pairs(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise ValueError(f"the key '{k}' is given twice")
        out[k] = v
    return out


def load(path):
    try:
        data = Path(path).read_bytes().decode("utf-8")
        return json.loads(data, object_pairs_hook=_pairs, parse_constant=lambda c: (_ for _ in ()).throw(ValueError(c)))
    except (OSError, UnicodeError, ValueError) as e:
        raise SystemExit(f"{path}: cannot read as JSON: {e}")


def is_int(v, lo=0, hi=10**9):
    return isinstance(v, int) and not isinstance(v, bool) and lo <= v <= hi


class Check:
    def __init__(self):
        self.problems = []

    def bad(self, msg):
        self.problems.append(msg)

    def obj(self, v, path, required, optional=()):
        if not isinstance(v, dict):
            self.bad(f"{path} must be an object")
            return None
        for k in v:
            if k not in required and k not in optional:
                self.bad(f"unknown field '{k}' in {path}: unknown fields are refused")
        for k in required:
            if k not in v:
                self.bad(f"{path} is missing '{k}'")
        return v if all(k in v for k in required) else None

    def one_of(self, v, allowed, path):
        if v not in allowed:
            if isinstance(v, str) and v.lower() in YES_WORDS and path.endswith("on_no_answer"):
                self.bad(f"{path} '{v}' is refused: no answer never counts as yes. Use one of {', '.join(allowed)}")
            else:
                self.bad(f"{path} '{v}' is not one of: {', '.join(allowed)}")
            return False
        return True

    def titles(self, v, path):
        """A title in each language: 'en' is required, other two-letter codes are optional, each in plain words."""
        if not isinstance(v, dict) or "en" not in v:
            self.bad(f"{path} must be an object of titles by language, with 'en'")
            return
        for k, x in v.items():
            if not LANG.fullmatch(k):
                self.bad(f"unknown field '{k}' in {path}: a language is a two-letter code, unknown fields are refused")
            else:
                self.title(x, f"{path}.{k}")

    def title(self, v, path):
        if not isinstance(v, str) or not 1 <= len(v) <= 80:
            self.bad(f"{path} must be text of 1 to 80 characters")
        elif CODE_CHARS.search(v):
            self.bad(f"{path} holds code or condition characters: a title is plain words only")
        elif LEVEL_WORDS.search(v):
            self.bad(f"{path} holds a word that raises a level: no text of this file can raise a level")

    def name(self, v, path):
        if not isinstance(v, str) or not NAME.fullmatch(v) or len(v) > 40:
            self.bad(f"{path} '{v}' is not a role name: lowercase words joined by hyphens, never a person's name or a reference")
            return False
        return True


def problems_of(t):
    c = Check()
    top = ("schema_version", "workflow_id", "revision", "title", "level", "max_level", "level_owner", "roles", "data", "limits",
           "situations", "decisions", "lower_when", "on_lowered", "raise_needs")
    if c.obj(t, "the file", top, ("level_days_max",)) is None:
        return c.problems
    if t["schema_version"] != SCHEMA:
        c.bad(f"schema_version must be '{SCHEMA}'")
    if not isinstance(t["workflow_id"], str) or not WORKFLOW.fullmatch(t["workflow_id"]):
        c.bad("workflow_id must be a permanent id such as 'department.workflow-name' (lowercase words and hyphens)")
    elif t["workflow_id"].split(".")[0] not in DEPARTMENTS:
        c.bad(f"workflow_id starts with '{t['workflow_id'].split('.')[0]}', which is not a department: one of {', '.join(DEPARTMENTS)}")
    if not is_int(t["revision"], 1):
        c.bad("revision must be a whole number of 1 or more")
    c.titles(t["title"], "title")
    if t["level"] != "off":
        c.bad(f"level is '{t['level']}': every workflow starts at off, and no file can start it higher")
    if not c.one_of(t["max_level"], LEVELS, "max_level"):
        return c.problems
    top_rank = rank(t["max_level"])
    if top_rank > rank("prepare") and "level_days_max" not in t:
        c.bad(f"level_days_max is missing: a level above 'prepare' ('{t['max_level']}') has a longest time, in days")
    if "level_days_max" in t and not is_int(t["level_days_max"], 1, 366):
        c.bad("level_days_max must be a whole number of days from 1 to 366")

    roles = {}
    if not isinstance(t["roles"], list) or not t["roles"]:
        c.bad("roles must be a list with at least one role")
    else:
        for i, r in enumerate(t["roles"]):
            if c.obj(r, f"roles[{i}]", ("id", "kind")) is None:
                continue
            if c.name(r["id"], f"roles[{i}].id"):
                if r["id"] in roles:
                    c.bad(f"role '{r['id']}' is declared twice")
                roles[r["id"]] = r["kind"]
            c.one_of(r["kind"], ("person", "agent"), f"roles[{i}].kind")

    def person(role, path):
        if role not in roles:
            c.bad(f"{path} '{role}' is not a declared role")
        elif roles[role] != "person":
            c.bad(f"{path} '{role}' is an agent: only people decide, own a level or carry on by hand")

    person(t["level_owner"], "level_owner")
    lim = t["limits"]
    if not isinstance(lim, list):
        c.bad("limits must be a list")
        lim = []
    for i, x in enumerate(lim):
        if c.obj(x, f"limits[{i}]", ("number", "unit", "period"), ("currency",)) is None:
            continue
        if x["unit"] == "amount" and not (isinstance(x.get("currency"), str) and CURRENCY.fullmatch(x["currency"])):
            c.bad(f"limits[{i}]: an amount needs a currency of three capital letters")
        elif x["unit"] == "count" and "currency" in x:
            c.bad(f"limits[{i}]: a count has no currency")
        if c.one_of(x["unit"], UNITS, f"limits[{i}].unit"):
            ok = is_int(x["number"]) if x["unit"] == "count" else isinstance(x["number"], str) and DECIMAL.fullmatch(x["number"])
            if not ok:
                c.bad(f"limits[{i}].number must be a whole number for a count, and exact decimal text for an amount")
        c.one_of(x["period"], ("each",) + PERIODS[1:], f"limits[{i}].period")

    # data class: one shared definition (building-blocks/DATA_CLASSES.md)
    d = c.obj(t["data"], "data", ("class", "parts", "max_place"))
    if d:
        if c.one_of(d["class"], CLASSES, "data.class") and isinstance(d["parts"], list) and d["parts"]:
            ranks = []
            for i, p in enumerate(d["parts"]):
                if c.obj(p, f"data.parts[{i}]", ("part", "class")) and c.name(p["part"], f"data.parts[{i}].part") \
                        and c.one_of(p["class"], CLASSES, f"data.parts[{i}].class"):
                    ranks.append(CLASSES.index(p["class"]))
            if ranks and CLASSES.index(d["class"]) != max(ranks):
                c.bad(f"data.class '{d['class']}' is not the class of the most sensitive part ('{CLASSES[max(ranks)]}'): a combination has the class of its most sensitive part")
        elif not isinstance(d["parts"], list) or not d["parts"]:
            c.bad("data.parts must list the parts of the data, each with its class")
        mp = c.obj(d["max_place"], "data.max_place", ("place",), ("region",))
        if mp and c.one_of(mp["place"], PLACES, "data.max_place.place"):
            if (mp["place"] == "region") != ("region" in mp) or ("region" in mp and not (isinstance(mp["region"], str) and REGION.fullmatch(mp["region"]))):
                c.bad("data.max_place: 'region' needs a code such as EU or UK, and only 'region' has one")
            elif d["class"] in CLASSES and PLACES.index(mp["place"]) > PLACES.index(CEILING[d["class"]]):
                c.bad(f"data.max_place '{mp['place']}' is wider than the {d['class']} class allows ('{CEILING[d['class']]}' at most)")

    decisions = {}
    if not isinstance(t["decisions"], list):
        c.bad("decisions must be a list")
    else:
        for i, x in enumerate(t["decisions"]):
            p = f"decisions[{i}]"
            if c.obj(x, p, ("id", "title", "decision_about", "deciders", "approvals_required", "excluded", "no_answer_after_minutes", "on_no_answer",
                                    "if_nobody_acts", "clock", "record_kind", "risk", "reversible"), ("deputy_role", "deputy_may", "then_decides", "then_after_minutes")) is None:
                continue
            if c.name(x["id"], f"{p}.id"):
                if x["id"] in decisions:
                    c.bad(f"decision '{x['id']}' is given twice")
                decisions[x["id"]] = x
            c.titles(x["title"], f"{p}.title")
            if not isinstance(x["deciders"], list) or not x["deciders"] or len(set(map(str, x["deciders"]))) != len(x["deciders"]):
                c.bad(f"{p}.deciders must list at least one role, each once")
            else:
                for r in x["deciders"]:
                    person(r, f"{p}.deciders")
            if not is_int(x["approvals_required"], 1, 5):
                c.bad(f"{p}.approvals_required must be a whole number from 1 to 5")
            elif isinstance(x["deciders"], list) and x["approvals_required"] > 1 and x["approvals_required"] != len(x["deciders"]):
                c.bad(f"{p}.approvals_required of 2 or more needs exactly as many deciders as approvals, one approval from each role")
            ex = x["excluded"]
            if not isinstance(ex, list) or len(set(map(str, ex))) != len(ex):
                c.bad(f"{p}.excluded must be a list of relations, each once")
                ex = []
            for r in ex:
                c.one_of(r, RELATIONS, f"{p}.excluded")
            if not is_int(x["no_answer_after_minutes"], 1, FOREVER):
                c.bad(f"{p}.no_answer_after_minutes must be a whole number of minutes from 1 to {FOREVER}")
            if c.one_of(x["on_no_answer"], NO_ANSWER, f"{p}.on_no_answer"):
                if (x["on_no_answer"] == "deputy") != ("deputy_role" in x):
                    c.bad(f"{p}: a deputy_role is given exactly when on_no_answer is 'deputy'")
            if ("deputy_may" in x) != ("deputy_role" in x):
                c.bad(f"{p}: deputy_may is given exactly when a deputy_role is given")
            elif "deputy_may" in x:
                c.one_of(x["deputy_may"], DEPUTY_MAY, f"{p}.deputy_may")
            if x.get("deputy_may") == "decide" and is_int(x["approvals_required"]) and x["approvals_required"] >= 2:
                c.bad(f"{p}: a deputy who may decide is refused where 2 or more approvals are needed: it is unclear whose place they take")
            if x.get("deputy_may") == "investigate":
                if "then_decides" not in x or "then_after_minutes" not in x:
                    c.bad(f"{p}: a deputy who may only investigate needs then_decides and then_after_minutes: who is asked when the decider still has not answered")
                else:
                    person(x["then_decides"], f"{p}.then_decides")
                    if x["then_decides"] == x.get("deputy_role"):
                        c.bad(f"{p}.then_decides '{x['then_decides']}' is the deputy, who may only investigate")
                    elif isinstance(x["deciders"], list) and x["then_decides"] in x["deciders"]:
                        c.bad(f"{p}.then_decides '{x['then_decides']}' is already a decider")
                    if not is_int(x["then_after_minutes"], 1, FOREVER) or (is_int(x["no_answer_after_minutes"]) and x["then_after_minutes"] <= x["no_answer_after_minutes"]):
                        c.bad(f"{p}.then_after_minutes must be a whole number of minutes, later than no_answer_after_minutes")
            elif "then_decides" in x or "then_after_minutes" in x:
                c.bad(f"{p}: then_decides and then_after_minutes are given only when the deputy may only investigate")
            c.one_of(x["if_nobody_acts"], NOBODY_ACTS, f"{p}.if_nobody_acts")
            about = x["decision_about"]
            if not isinstance(about, list) or not about or len(set(map(str, about))) != len(about):
                c.bad(f"{p}.decision_about must be a list of what the decision is about, each once")
                about = []
            for w in about:
                c.one_of(w, ABOUT, f"{p}.decision_about")
            if "ordinary" in about and len(about) > 1:
                c.bad(f"{p}.decision_about: 'ordinary' stands alone, never with another")
            if isinstance(x["reversible"], bool) and about and x["reversible"] == ("irreversible" in about):
                c.bad(f"{p}: reversible is {str(x['reversible']).lower()}, so 'irreversible' must {'not ' if x['reversible'] else ''}be in decision_about")
            c.one_of(x["clock"], CLOCKS, f"{p}.clock")
            if not isinstance(x["record_kind"], str) or not RECORD_KIND.fullmatch(x["record_kind"]):
                c.bad(f"{p}.record_kind must be two plain parts 'area.thing', such as finance.payment-run")
            if "deputy_role" in x:
                person(x["deputy_role"], f"{p}.deputy_role")
                if x["deputy_role"] in x["deciders"] if isinstance(x["deciders"], list) else False:
                    c.bad(f"{p}.deputy_role '{x['deputy_role']}' is already a decider")
            if x["risk"] == "PROHIBITED":
                c.bad(f"{p}.risk PROHIBITED: nobody decides what is prohibited")
            else:
                c.one_of(x["risk"], RISKS, f"{p}.risk")
            if not isinstance(x["reversible"], bool):
                c.bad(f"{p}.reversible must be true or false")
            if (any(w in ("money", "access") for w in about) or (is_int(x["approvals_required"]) and x["approvals_required"] >= 2)) and "preparer" not in ex:
                c.bad(f"{p}: the preparer must be excluded where the decision is about money or access, or needs 2 or more approvals")
            if is_int(x["approvals_required"]) and x["approvals_required"] >= 2 and "agent_side" not in ex:
                c.bad(f"{p}: agent_side must be excluded where 2 or more approvals are needed: whoever owns the agent or set it to work is one side")
            if x["reversible"] is False and top_rank > rank("ask"):
                c.bad(f"{p} cannot be undone, so max_level may not be above 'ask'")

    seen = {}
    if not isinstance(t["situations"], list):
        c.bad("situations must be a list")
    else:
        for i, s in enumerate(t["situations"]):
            p = f"situations[{i}]"
            if c.obj(s, p, ("when", "outcome"), ("decision",)) is None:
                continue
            if not c.one_of(s["when"], tuple(SITUATIONS), f"{p}.when"):
                continue
            if s["when"] in seen:
                c.bad(f"situation '{s['when']}' is given twice")
            seen[s["when"]] = s
            if not c.one_of(s["outcome"], tuple(OUTCOMES), f"{p}.outcome"):
                continue
            if s["when"] in RECOVER and s["outcome"] != "recover_first":
                c.bad(f"{p}: when evidence is missing, contradictory or old the outcome is 'recover_first', not '{s['outcome']}'")
            if s["when"] == "first_time_or_changed" and OUT_RANK[s["outcome"]] > 1:
                c.bad(f"{p}: a new or changed party, or a first of its kind, is asked about, never acted on alone")
            if rank(OUT_MIN[s["outcome"]]) > top_rank:
                c.bad(f"{p}: outcome '{s['outcome']}' needs level '{OUT_MIN[s['outcome']]}', above max_level '{t['max_level']}'")
            if (s["outcome"] == "ask") != ("decision" in s):
                c.bad(f"{p}: a decision is named exactly when the outcome is 'ask'")
            elif "decision" in s and s["decision"] not in decisions:
                c.bad(f"{p}: the decision '{s['decision']}' is not in decisions")
        for need in ("normal",) + RECOVER:
            if need not in seen:
                c.bad(f"situations has no '{need}'")

    lw = t["lower_when"]
    on = c.obj(t["on_lowered"], "on_lowered", ("role", "work_under_way"))
    if on:
        person(on["role"], "on_lowered.role")
        c.one_of(on["work_under_way"], WORK, "on_lowered.work_under_way")
    if not isinstance(lw, list):
        c.bad("lower_when must be a list")
        lw = []
    if top_rank > 0 and not lw:
        c.bad("lower_when is empty: a workflow that can work needs conditions that lower it by themselves")
    names = set()
    for i, x in enumerate(lw):
        p = f"lower_when[{i}]"
        if c.obj(x, p, ("condition", "falls_to", "if_not_known"), ("number", "period")) is None:
            continue
        if c.one_of(x["condition"], tuple(CONDITIONS), f"{p}.condition"):
            if x["condition"] in names:
                c.bad(f"{p}: condition '{x['condition']}' is given twice")
            names.add(x["condition"])
            counted = CONDITIONS[x["condition"]]
            if counted != ("number" in x and "period" in x) or (not counted and ("number" in x or "period" in x)):
                c.bad(f"{p}: '{x['condition']}' " + ("needs a number and a period" if counted else "takes no number or period"))
            elif counted and not (is_int(x["number"], 1) and x["period"] in PERIODS):
                c.bad(f"{p}: number must be a whole number of 1 or more and period one of {', '.join(PERIODS)}")
            if x["condition"] == "limit_passed" and not lim:
                c.bad(f"{p}: 'limit_passed' needs at least one limit in limits")
        if c.one_of(x["falls_to"], LEVELS, f"{p}.falls_to") and rank(x["falls_to"]) >= top_rank:
            c.bad(f"{p}: falls_to '{x['falls_to']}' is not below max_level '{t['max_level']}': lowering never leads up")
        if x["if_not_known"] not in NOT_KNOWN:
            c.bad(f"{p}: it is not said what happens when the source gives no answer: if_not_known must be one of {', '.join(NOT_KNOWN)}; not known is never fine")

    r = c.obj(t["raise_needs"], "raise_needs", ("cases_checked", "over", "corrections_at_most", "difficult_cases_at_least", "no_serious_error_open",
                                  "approval_counts_as_checked", "result"))
    if r:
        if not is_int(r["cases_checked"], 1):
            c.bad("raise_needs.cases_checked must be a whole number of 1 or more")
        o = c.obj(r["over"], "raise_needs.over", ("number", "period"))
        if o and not (is_int(o["number"], 1) and o["period"] in PERIODS[1:]):
            c.bad("raise_needs.over needs a whole number of 1 or more and a period of day, week or month")
        if not is_int(r["corrections_at_most"]):
            c.bad("raise_needs.corrections_at_most must be a whole number of 0 or more")
        if not is_int(r["difficult_cases_at_least"], 1):
            c.bad("raise_needs.difficult_cases_at_least must be 1 or more: difficult cases are included")
        if r["no_serious_error_open"] is not True:
            c.bad("raise_needs.no_serious_error_open must be true")
        if r["approval_counts_as_checked"] is not False:
            c.bad("raise_needs.approval_counts_as_checked must be false: a person's approval of a case is not a case checked afterwards")
        if r["result"] != "recommendation_to_owner":
            c.bad("raise_needs.result must be 'recommendation_to_owner': the result is only ever a recommendation")
    return c.problems


def revision_problems(old, new):
    out = []
    if new.get("workflow_id") != old.get("workflow_id"):
        out.append("the workflow_id changed: it is permanent")
    if not (is_int(new.get("revision")) and is_int(old.get("revision")) and new["revision"] > old["revision"]):
        out.append("revision must be higher than the previous revision")
    if rank(new["max_level"]) > rank(old["max_level"]):
        out.append(f"max_level rises from '{old['max_level']}' to '{new['max_level']}': a new revision never raises a level")
    olds = {s["when"]: s for s in old["situations"]}
    for s in new["situations"]:
        if s["when"] in olds and OUT_RANK[s["outcome"]] > OUT_RANK[olds[s["when"]]["outcome"]]:
            out.append(f"situation '{s['when']}' goes from '{olds[s['when']]['outcome']}' to '{s['outcome']}': a new revision never raises a level")
    news = {x["condition"]: x for x in new["lower_when"]}
    for x in old["lower_when"]:
        n = news.get(x["condition"])
        if n is None:
            out.append(f"the condition '{x['condition']}' that lowers a level is gone: a new revision never raises a level")
    return out


def reviews_needed(old, new):
    """What a new revision makes looser, or changes so that it cannot be ordered: one line per field, for the level owner. A stricter or equal value is not listed."""
    out = []

    def note(path, o, n):
        out.append(f"needs a review by the level owner: {path}: {o} -> {n}")

    def looser(path, o, n, higher_is_stricter):
        if o != n and (n < o if higher_is_stricter else n > o):
            note(path, o, n)

    def changed(path, o, n):
        if o != n:
            note(path, o, n)
    changed("level_owner", old["level_owner"], new["level_owner"])
    if "level_days_max" in old and "level_days_max" in new:
        looser("level_days_max", old["level_days_max"], new["level_days_max"], False)
    news = {x["when"]: x for x in new["situations"]}
    for x in old["situations"]:
        if x["when"] in news:
            changed(f"situations[{x['when']}].decision", x.get("decision"), news[x["when"]].get("decision"))
    lw = {x["condition"]: x for x in new["lower_when"]}
    for x in old["lower_when"]:
        n, p = lw.get(x["condition"]), f"lower_when[{x['condition']}]"
        if n is None:
            continue
        if rank(n["falls_to"]) > rank(x["falls_to"]):
            note(f"{p}.falls_to", x["falls_to"], n["falls_to"])
        if x["if_not_known"] == "lower" and n["if_not_known"] != "lower":
            note(f"{p}.if_not_known", x["if_not_known"], n["if_not_known"])
        if "number" in x and "number" in n:
            if x["period"] != n["period"]:
                note(f"{p}.period", x["period"], n["period"])
            else:
                looser(f"{p}.number", x["number"], n["number"], False)
    for x in old["limits"]:
        same = [y for y in new["limits"] if (y["unit"], y.get("currency"), y["period"]) == (x["unit"], x.get("currency"), x["period"])]
        p = f"limits[{x['unit']} {x.get('currency', '')} per {x['period']}]".replace("  ", " ")
        if not same:
            note(p, x["number"], "no limit of the same unit, currency and period")
        else:
            num = (lambda v: Decimal(v)) if x["unit"] == "amount" else (lambda v: v)
            looser(f"{p}.number", num(x["number"]), num(same[0]["number"]), False)
    nd = {x["id"]: x for x in new["decisions"]}
    for x in old["decisions"]:
        n, p = nd.get(x["id"]), f"decisions[{x['id']}]"
        if n is None:
            note(p, "present", "gone")
            continue
        looser(f"{p}.approvals_required", x["approvals_required"], n["approvals_required"], True)
        for field, label in (("excluded", "excluded"), ("decision_about", "decision_about")):
            gone = [w for w in x[field] if w not in n[field]]
            if gone:
                note(f"{p}.{label}", ", ".join(x[field]), ", ".join(n[field]))
        more = [r for r in n["deciders"] if r not in x["deciders"]]
        if more:
            note(f"{p}.deciders", ", ".join(x["deciders"]), ", ".join(n["deciders"]))
        if x.get("deputy_role") != n.get("deputy_role") and "deputy_role" in x:
            note(f"{p}.deputy_role", x.get("deputy_role"), n.get("deputy_role"))
        if (x.get("deputy_may") == "investigate" and n.get("deputy_may") == "decide") or ("deputy_may" not in x and n.get("deputy_may") == "decide"):
            note(f"{p}.deputy_may", x.get("deputy_may"), n.get("deputy_may"))
        for field in ("no_answer_after_minutes", "then_after_minutes", "then_decides", "clock", "on_no_answer", "record_kind"):
            changed(f"{p}.{field}", x.get(field), n.get(field))
        if x["reversible"] is False and n["reversible"] is True:
            note(f"{p}.reversible", False, True)
        if RISKS.index(n["risk"]) < RISKS.index(x["risk"]):
            note(f"{p}.risk", x["risk"], n["risk"])
    a, b = old["raise_needs"], new["raise_needs"]
    looser("raise_needs.cases_checked", a["cases_checked"], b["cases_checked"], True)
    looser("raise_needs.difficult_cases_at_least", a["difficult_cases_at_least"], b["difficult_cases_at_least"], True)
    looser("raise_needs.corrections_at_most", a["corrections_at_most"], b["corrections_at_most"], False)
    if a["over"]["period"] != b["over"]["period"]:
        note("raise_needs.over.period", a["over"]["period"], b["over"]["period"])
    else:
        looser("raise_needs.over.number", a["over"]["number"], b["over"]["number"], True)
    if CLASSES.index(new["data"]["class"]) < CLASSES.index(old["data"]["class"]):
        note("data.class", old["data"]["class"], new["data"]["class"])
    op, np = old["data"]["max_place"], new["data"]["max_place"]
    if PLACES.index(np["place"]) > PLACES.index(op["place"]):
        note("data.max_place.place", op["place"], np["place"])
    elif op["place"] == np["place"]:
        changed("data.max_place.region", op.get("region"), np.get("region"))
    for field in ("role", "work_under_way"):
        changed(f"on_lowered.{field}", old["on_lowered"][field], new["on_lowered"][field])
    return out


def check_file(path, previous=None):
    """The refusals, and the changes that need a review by the level owner (the second list is empty when nothing is looser)."""
    t = load(path)
    out, reviews = problems_of(t), []
    if previous and not out:
        o = load(previous)
        out = [f"previous file: {p}" for p in problems_of(o)] or revision_problems(o, t)
        if not out:
            reviews = reviews_needed(o, t)
    return out, reviews


# ---- what the table says about one case (it states a rule and grants nothing) ----

def approvals(yes):
    """The most approvals that differ both in the person and in the role: two people of one role are one approval, and so is one person in two roles."""
    def most(roles, used):
        return max([most(roles[1:], used)] + [1 + most(roles[1:], used | {w}) for w in {w for r, w in yes if r == roles[0]} - used]) if roles else 0
    return most(sorted({r for r, _ in yes}), frozenset())


def unknown_relations(d, c, agents):
    """For each relation in 'excluded', who it is. Missing, null, empty or an agent's role id is not known, and what is not known holds."""
    def person(v):
        return isinstance(v, str) and v != "" and v not in agents

    def people(v):
        return isinstance(v, list) and all(person(x) for x in v)
    sets, unknown = {}, []
    for r in d["excluded"]:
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
    rel, unknown = unknown_relations(d, c, {k for k, v in kinds.items() if v == "agent"})
    waited = c.get("working_minutes_waited") if d["clock"] == "working" and c.get("working_minutes_waited") is not None else c.get("minutes_waited", 0)
    asked = list(d["deciders"]) + ([d["deputy_role"]] if d["on_no_answer"] == "deputy" and waited >= d["no_answer_after_minutes"] else [])
    then_asked = "then_decides" in d and waited >= d["then_after_minutes"]
    asked += [d["then_decides"]] if then_asked else []
    reasons, yes, no = [], set(), set()
    for a in c.get("answers", []):
        who, role = a.get("person"), a.get("role")
        why = [f"'{who}' is excluded as the {r}" for r in d["excluded"] if who in rel[r] and who is not None]
        if role not in asked or kinds.get(role) != "person":
            why.append(f"the role '{role}' may not decide this")
        if a.get("table_revision") is None or a.get("content") is None:
            why.append("an answer names the table revision and the content it was given for")
        elif a["table_revision"] != t["revision"]:
            why.append(f"it was given for revision {a['table_revision']} of the table, which is now revision {t['revision']}")
        elif a["content"] != c.get("content"):
            why.append("it was given for other content than the one in front of it now")
        if a.get("given_at") != "record_owner":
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


def judge_level(t, c):
    """A level above prepare lasts at most level_days_max days from the day it was set, and never past its end date: anything else falls to prepare.
    Dates are days in the business's own time zone, and the end day itself still counts."""
    cur = c.get("level")
    start, end, today = day_of(c.get("level_set_on")), day_of(c.get("level_until")), day_of(c.get("today"))
    if cur not in LEVELS:
        return {"verdict": "refused", "reasons": ["unknown level"]}
    if rank(cur) <= rank("prepare"):
        return {"verdict": "keeps", "level": cur, "reasons": ["no end date is needed at this level"]}
    most = t.get("level_days_max")
    if start is None or end is None or today is None:
        why = "level_set_on, level_until or today cannot be read"
    elif end < start:
        why = f"the end date {end} is before the day it was set, {start}"
    else:
        last = min(end, start + datetime.timedelta(days=most)) if most is not None else end
        if today > last:
            why = f"the level ended on {last}" + (f" (the earlier of {end} and {most} days after {start})" if last != end else "")
        else:
            return {"verdict": "keeps", "level": cur, "reasons": [f"valid until {last}"]}
    return {"verdict": "lowered", "level": "prepare", "carries_on": t["on_lowered"]["role"], "work_under_way": t["on_lowered"]["work_under_way"],
            "reasons": [f"{why}: the level falls to 'prepare' and is never continued silently; only {t['level_owner']} sets it again"]}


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
        L(f"    {' or '.join(d['deciders'])}; {d['approvals_required']} approval(s), each from another person in another role; not: {', '.join(d['excluded']) or 'nobody excluded'}")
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


JUDGES = {"decision": judge_decision, "lowering": judge_lowering, "use": judge_use, "level": judge_level}
EXPECT_KEYS = ("verdict", "then", "level", "carries_on")


def run_case(t, c):
    """The table's answer to one case, compared with what the case expects. Returns (answer, differences)."""
    if not isinstance(c, dict) or c.get("kind") not in JUDGES:
        return None, ["kind must be decision, lowering, use or level"]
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

    def can(d, out):
        """Whether the decision can get its approvals from different people in different roles, with these people out."""
        pools = [[x for x in roles.get(r, []) if x not in out] for r in d["deciders"]]

        def pick(i, used, need):
            if need == 0:
                return True
            if i == len(pools):
                return False
            return any(pick(i + 1, used | {x}, need - 1) for x in pools[i] if x not in used) or (len(pools) - i > need and pick(i + 1, used, need))
        return pick(0, frozenset(), d["approvals_required"])
    for d in t["decisions"]:
        certain = set(side) if "agent_side" in d["excluded"] else set()
        if not can(d, certain):
            bad.append(f"{d['id']} needs {d['approvals_required']} approval(s) from different people in different roles, and the mapping" + (" (with the agent side out)" if certain else "") + " cannot give them")
            continue
        for x in sorted({x for r in d["deciders"] for x in roles.get(r, [])} - certain):
            if not can(d, certain | {x}):
                warn.append(f"with person {x} excluded, {d['id']} can't be decided")
    return bad, warn


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("check"); a.add_argument("file"); a.add_argument("--previous"); a.add_argument("--people")
    sh = sub.add_parser("show"); sh.add_argument("file"); sh.add_argument("--lang", default="en")
    b = sub.add_parser("case"); b.add_argument("file"); b.add_argument("case")
    f = sub.add_parser("cases"); f.add_argument("file"); f.add_argument("folder")
    args = ap.parse_args(argv)
    out, reviews = check_file(args.file, getattr(args, "previous", None))
    if out:
        print("\n".join(f"REFUSED: {p}" for p in out))
        return 1
    t = load(args.file)
    if args.cmd == "check":
        if args.people:
            bad, warn = people_problems(t, load(args.people))
            for w in warn:
                print(f"WARNING: {w}")
            if bad:
                print("\n".join(f"REFUSED: {p}" for p in bad))
                return 1
        if reviews:
            print("\n".join(reviews))
            print("These changes are listed for the level owner; this tool does not record that a review took place.")
            return 3
        print("ok")
    elif args.cmd == "show":
        if args.lang != "en" and not all(args.lang in x for x in [t["title"]] + [d["title"] for d in t["decisions"]]):
            print(f"REFUSED: not every title has '{args.lang}'")
            return 1
        show(t, args.lang)
    else:
        files = [Path(args.case)] if args.cmd == "case" else sorted(Path(args.folder).glob("*.json"))
        if not files:
            print("REFUSED: no case files in the folder")
            return 1
        worst = 0
        for f in files:
            r, diff = run_case(t, load(f))
            if r is None:
                print(f"REFUSED: {f.name}: {diff[0]}")
                worst = 1
                continue
            if args.cmd == "case":
                print(json.dumps(r, indent=2))
            print(f"{f.name}: " + ("as expected" if not diff else "DIFFERS: " + "; ".join(diff)))
            worst = worst or int(bool(diff))
        return worst
    return 0


if __name__ == "__main__":
    sys.exit(main())
