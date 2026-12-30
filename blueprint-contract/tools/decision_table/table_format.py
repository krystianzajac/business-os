"""The format of a decision table: the closed lists and the checker that refuses what breaks the rules.

Python 3.9 standard library only. Reads nothing but the file it is given and sends nothing.
"""
from __future__ import annotations

import datetime
import json
import re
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
DEPARTMENTS = ("code-health", "coding", "customer-experience", "executive-management", "finance", "gtm", "hardware-firmware", "it-cybersecurity", "legal-compliance", "operations", "people-culture",
               "product-management", "project-management", "quality-management")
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
PERSON_ID = re.compile(r"[a-z][a-z0-9-]{0,39}")  # one form for a person's id, never tidied up: no capitals, spaces or letters of another alphabet


# Every field of the format, by the object it is in: (required, optional). One list for the checker, the comparison of revisions and their tests,
# so that a field added here must also be dealt with there.
SHAPE = {
    "": (("schema_version", "workflow_id", "revision", "title", "level", "max_level", "level_owner", "roles", "data", "limits", "situations", "decisions",
          "lower_when", "on_lowered", "raise_needs"), ("level_days_max",)),
    "roles[]": (("id", "kind"), ()),
    "data": (("class", "parts", "max_place"), ()),
    "data.parts[]": (("part", "class"), ()),
    "data.max_place": (("place",), ("region",)),
    "limits[]": (("number", "unit", "period"), ("currency",)),
    "situations[]": (("when", "outcome"), ("decision",)),
    "decisions[]": (("id", "title", "decision_about", "deciders", "approvals_required", "excluded", "no_answer_after_minutes", "on_no_answer", "if_nobody_acts",
                     "clock", "record_kind", "risk", "reversible"), ("deputy_role", "deputy_may", "then_decides", "then_after_minutes")),
    "lower_when[]": (("condition", "falls_to", "if_not_known"), ("number", "period")),
    "on_lowered": (("role", "work_under_way"), ()),
    "raise_needs": (("cases_checked", "over", "corrections_at_most", "difficult_cases_at_least", "no_serious_error_open", "approval_counts_as_checked", "result"), ()),
    "raise_needs.over": (("number", "period"), ()),
}


def day_of(text):
    """A real calendar day in the one spelling YYYY-MM-DD, or None."""
    if not isinstance(text, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text):
        return None
    try:
        return datetime.date.fromisoformat(text)
    except ValueError:
        return None


def blank(v):
    """Not known: nothing, or text that is empty or only spaces."""
    return v is None or (isinstance(v, str) and v.strip() == "")


def bad_id(v, strict=False):
    """The refusal for something that stands in place of a person's id but has another form, or None. In a case blank is not known (strict: refused too)."""
    if (blank(v) and not strict) or (isinstance(v, str) and PERSON_ID.fullmatch(v)):
        return None
    return f"{v!r} is not an id: lower-case letters, digits and hyphens, starting with a letter, at most 40 characters"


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
    if c.obj(t, "the file", *SHAPE[""]) is None:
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
            if c.obj(r, f"roles[{i}]", *SHAPE["roles[]"]) is None:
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
        if c.obj(x, f"limits[{i}]", *SHAPE["limits[]"]) is None:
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
    d = c.obj(t["data"], "data", *SHAPE["data"])
    if d:
        if c.one_of(d["class"], CLASSES, "data.class") and isinstance(d["parts"], list) and d["parts"]:
            ranks = []
            for i, p in enumerate(d["parts"]):
                if c.obj(p, f"data.parts[{i}]", *SHAPE["data.parts[]"]) and c.name(p["part"], f"data.parts[{i}].part") \
                        and c.one_of(p["class"], CLASSES, f"data.parts[{i}].class"):
                    ranks.append(CLASSES.index(p["class"]))
            if ranks and CLASSES.index(d["class"]) != max(ranks):
                c.bad(f"data.class '{d['class']}' is not the class of the most sensitive part ('{CLASSES[max(ranks)]}'): a combination has the class of its most sensitive part")
        elif not isinstance(d["parts"], list) or not d["parts"]:
            c.bad("data.parts must list the parts of the data, each with its class")
        mp = c.obj(d["max_place"], "data.max_place", *SHAPE["data.max_place"])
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
            if c.obj(x, p, *SHAPE["decisions[]"]) is None:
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
            if "ordinary" in about and x["risk"] == "CONSEQUENTIAL":
                c.bad(f"{p}: a decision with risk CONSEQUENTIAL is never 'ordinary'")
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
            if c.obj(s, p, *SHAPE["situations[]"]) is None:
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
    on = c.obj(t["on_lowered"], "on_lowered", *SHAPE["on_lowered"])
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
        if c.obj(x, p, *SHAPE["lower_when[]"]) is None:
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

    r = c.obj(t["raise_needs"], "raise_needs", *SHAPE["raise_needs"])
    if r:
        if not is_int(r["cases_checked"], 1):
            c.bad("raise_needs.cases_checked must be a whole number of 1 or more")
        o = c.obj(r["over"], "raise_needs.over", *SHAPE["raise_needs.over"])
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
