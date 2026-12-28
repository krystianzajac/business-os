"""Comparing two revisions of a decision table: what is never allowed, and what is listed for the level owner."""
from __future__ import annotations

import importlib.util
import sys
from decimal import Decimal
from pathlib import Path

def _sibling(name):
    """Load a file of this folder by its path, so that the folder runs where it is copied, also with python -I."""
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(name + ".py"))
        sys.modules[name] = module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    return sys.modules[name]

globals().update({k: v for k, v in vars(_sibling("table_format")).items() if not k.startswith("__") and k != "_sibling"})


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
