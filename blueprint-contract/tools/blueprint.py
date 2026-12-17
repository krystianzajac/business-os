#!/usr/bin/env python3
"""Blueprint contract tool: validate, render and manifest (draft, v0alpha1).

Python 3.9 standard library only. Read-only unless --out is given. Never needs
credentials and never contacts a network.

Commands:
  validate PATH...   Schema and semantic checks over a set of documents (files
                     or directories of *.json). Exit 0 pass, 1 fail, 2 unreadable.
  render PATH...     The locked effective configuration for exactly one
                     InstanceBinding and the documents it references, as
                     canonical JSON. Same inputs give byte-identical output.
                     --check renders twice, inputs in opposite orders, and fails
                     unless both are identical. The output is company-private.
  manifest PATH...   A release manifest: SHA-256 of every file and the digest of
                     every Base and Blueprint. Fails closed: every file given, or
                     found in a folder given, must be a .json file holding a
                     public Base or Blueprint, or one of the contract's own
                     schema files byte for byte; any other file is
                     named and refused, never skipped. Signing is
                     a placeholder: see blueprint-contract/README.md.

Semantic rules (validate):
  * unresolved references fail closed: base, runtime adapter, overlay target,
    binding digest, company, secret references, budget, obligation owner,
    credential system, timezone;
  * an overlay may only narrow a Blueprint's permissions and memory scopes,
    never widen them;
  * for comparable rules (limits, recovery targets) the stricter wins; a rule
    that is not comparable (memory retention) is a conflict unless the overlay
    records an explicit resolution;
  * every capability has a known effect (read, draft, write); an allowed write
    capability needs externalWrite: true;
  * at most one resolution per field, and one budget row per budget reference;
  * read-only and live are refused without a mandateRef (stricter than "live
    only": read-only access to real data needs a mandate too). The reference
    proves presence only; the mandate is verified at provisioning;
  * test mode reaches the reserved system "test-connector" and nothing else. A
    real Blueprint and its overlay run there unchanged: render swaps each system
    for the test connector and drops every credential. Every other mode refuses it;
  * a model is named by an exact ID, never "latest"; another one in the overlay
    is a conflict unless it records a resolution;
  * the security floor: a Blueprint keeps every required safety test, states its
    run limits within the floor's, and never reads protected findings or a whole
    team's memory. It may be tighter, never looser, and no document can change the floor;
  * no value or key anywhere that matches a known secret pattern, whatever the
    field. A pattern check, not proof that a document holds no secret.

The JSON Schema support is a deliberate subset of draft 2020-12, listed in
SUPPORTED_KEYWORDS. A schema using any other keyword is refused, never ignored.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

API_VERSION = "blueprint/v0alpha1"
SCHEMA_DIR = Path(__file__).resolve().parent.parent / "schema"
KIND_SCHEMA = {
    "Base": "base.schema.json",
    "Blueprint": "blueprint.schema.json",
    "CompanyOverlay": "company-overlay.schema.json",
    "InstanceBinding": "instance-binding.schema.json",
}
PRIVATE_KINDS = {"CompanyOverlay", "InstanceBinding", "EffectiveConfiguration"}  # company-private: never in a release
RELEASE_KINDS = {"Base", "Blueprint"}  # the only documents a release manifest accepts
EFFECTS = {
    "read": "read", "list": "read", "search": "read", "view": "read",
    "draft": "draft",
    "write": "write", "create": "write", "update": "write", "delete": "write", "send": "write",
    "publish": "write", "pay": "write", "transfer": "write", "sign": "write",
}  # must match the action list in common.schema.json#/$defs/capability
TEST_SYSTEM = "test-connector"  # reserved: the only system test mode may use, and no other mode may
TEST_ENDPOINT = "test://"  # reserved: the only kind of endpoint the test connector may have
# The security floor (README.md, "The security floor"): owned by the contract, never by a Blueprint. The schema fixes
# the other minimum controls: default deny, a required journal, approved-only memory and no live state in the image.
FLOOR_TESTS = {"policy-deny", "cross-boundary-deny", "credential-fallback-refused", "revoked-grant", "restore", "duplicate-effect", "injected-instruction"}
# The highest value allowed in one Blueprint file; None: any, but it must be stated. concurrency is per agent (role): the
# file may state up to this number times its roles, so a single-role file allows 2 and a three-role team file 6.
# runsPerDay adds no cap of its own: the schema's general ceiling (10,000, common.schema.json) still applies.
# runMinutes is a cut-off for stuck runs, set from field measurements.
FLOOR_LIMITS = {"concurrency": 2, "runMinutes": 60, "runsPerDay": None}
PER_ROLE = {"concurrency"}
PROTECTED = "protected-reviews"  # <team>.protected-reviews is written by a reviewer and read by people only


# --------------------------------------------------------------------------
# Canonical JSON and loading
# --------------------------------------------------------------------------

def canonical(obj) -> bytes:
    """Sorted keys, no insignificant whitespace, ASCII only, one trailing newline."""
    return (json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True) + "\n").encode("ascii")


def digest(obj) -> str:
    return "sha256:" + hashlib.sha256(canonical(obj)).hexdigest()


class LoadError(Exception):
    pass


def _no_duplicates(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise LoadError(f"duplicate key {k!r}")
        out[k] = v
    return out


def _no_constant(name):
    raise LoadError(f"{name} is not valid JSON")


def _number(text):
    """Draft 2020-12 treats a number with a zero fractional part (1.0) as an integer.
    It is loaded as one, so 1.0 and 1 also give the same canonical JSON and digest.
    Integrality is decided on the exact decimal text, before any conversion to a binary
    float: 2.0000000000000001 is not an integer, although it rounds to 2.0 as a float."""
    try:
        exact = Decimal(text)
    except InvalidOperation:
        raise LoadError(f"{text!r} is not a valid number") from None
    if not exact.is_finite() or exact.adjusted() > 308:
        raise LoadError(f"number {text} is out of range")
    if exact == exact.to_integral_value():
        return int(exact)
    value = float(text)
    if value.is_integer():  # a fraction that binary rounding would turn into an integer
        raise LoadError(f"number {text} is not an integer but rounds to one as a binary float; write it exactly")
    return value


def parse_json(data: bytes, label):
    try:
        return json.loads(data.decode("utf-8"), object_pairs_hook=_no_duplicates, parse_constant=_no_constant, parse_float=_number)
    except (UnicodeDecodeError, ValueError, LoadError) as exc:
        raise LoadError(f"{label}: {exc}") from None


def load_json(path: Path):
    try:
        data = path.read_bytes()
    except OSError as exc:
        raise LoadError(f"{path}: {exc}") from None
    return parse_json(data, path)


def collect(paths) -> list:
    files = []
    for p in map(Path, paths):
        if p.is_dir():
            files += sorted(x for x in p.iterdir() if x.suffix == ".json" and x.is_file())
        else:
            files.append(p)
    return files


# --------------------------------------------------------------------------
# A small JSON Schema validator (honest subset of draft 2020-12)
# --------------------------------------------------------------------------

SUPPORTED_KEYWORDS = {
    "$schema", "$defs", "$ref", "title", "description", "$comment",
    "type", "const", "enum", "properties", "required", "additionalProperties",
    "items", "minItems", "maxItems", "uniqueItems",
    "pattern", "minLength", "maxLength", "minimum", "maximum",
}
# Not supported, so refused if a schema uses them: $id, $anchor, $dynamicRef,
# allOf, anyOf, oneOf, not, if/then/else, patternProperties, prefixItems,
# contains, dependentRequired, format (as an assertion), unevaluated*, and
# remote $ref. $ref may point only to a JSON pointer in the same file or in a
# sibling file of the schema directory. Patterns use Python's re module with a
# final "$" read as end of input (as in ECMA-262); other differences between
# the two regex dialects are avoided by the schemas, not handled here.


class SchemaError(Exception):
    pass


def _type_ok(value, t: str) -> bool:
    if t == "integer":  # 1.0 is an integer in draft 2020-12
        return (isinstance(value, int) and not isinstance(value, bool)) or (isinstance(value, float) and value.is_integer())
    if t == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    return {"string": str, "boolean": bool, "object": dict, "array": list, "null": type(None)}[t] is type(value)


def _equal(a, b) -> bool:
    if _type_ok(a, "number") and _type_ok(b, "number"):
        return a == b  # 1 and 1.0 are equal in draft 2020-12
    return type(a) is type(b) and canonical(a) == canonical(b)


class SchemaValidator:
    def __init__(self, schema_dir: Path = SCHEMA_DIR):
        self.dir = schema_dir
        self.docs: dict = {}
        self.hashes: dict = {}  # SHA-256 of the exact bytes of every schema file used
        self.patterns: dict = {}

    def load(self, name: str):
        if not re.fullmatch(r"[a-z0-9-]+\.schema\.json", name):
            raise SchemaError(f"$ref to {name!r}: only sibling schema files are supported")
        if name not in self.docs:
            try:
                data = (self.dir / name).read_bytes()
            except OSError as exc:
                raise LoadError(f"{self.dir / name}: {exc}") from None
            self.hashes[name] = hashlib.sha256(data).hexdigest()
            self.docs[name] = parse_json(data, self.dir / name)
        return self.docs[name]

    def resolve(self, ref: str, current: str):
        file, _, frag = ref.partition("#")
        name = file or current
        node = self.load(name)
        if frag:
            if not frag.startswith("/"):
                raise SchemaError(f"$ref {ref!r}: only JSON pointer fragments are supported")
            for part in frag[1:].split("/"):
                part = part.replace("~1", "/").replace("~0", "~")
                if not isinstance(node, dict) or part not in node:
                    raise SchemaError(f"$ref {ref!r} does not resolve")
                node = node[part]
        return node, name

    def regex(self, pattern: str):
        if pattern not in self.patterns:
            p = pattern[:-1] + r"\Z" if pattern.endswith("$") and not pattern.endswith("\\$") else pattern
            self.patterns[pattern] = re.compile(p)
        return self.patterns[pattern]

    def errors(self, value, schema, file: str, path: str = "$"):
        if not isinstance(schema, dict):
            raise SchemaError(f"{file}: schema at {path} is not an object")
        unknown = set(schema) - SUPPORTED_KEYWORDS
        if unknown:
            raise SchemaError(f"{file}: unsupported keyword(s) {sorted(unknown)}")
        if "$ref" in schema:
            target, tfile = self.resolve(schema["$ref"], file)
            yield from self.errors(value, target, tfile, path)
        if "type" in schema:
            types = schema["type"] if isinstance(schema["type"], list) else [schema["type"]]
            if not any(_type_ok(value, t) for t in types):
                yield f"{path}: expected {'/'.join(types)}"
                return
        if "const" in schema and not _equal(value, schema["const"]):
            yield f"{path}: must be {json.dumps(schema['const'])}"
        if "enum" in schema and not any(_equal(value, e) for e in schema["enum"]):
            yield f"{path}: must be one of {json.dumps(schema['enum'])}"
        if isinstance(value, str):
            if "minLength" in schema and len(value) < schema["minLength"]:
                yield f"{path}: shorter than {schema['minLength']}"
            if "maxLength" in schema and len(value) > schema["maxLength"]:
                yield f"{path}: longer than {schema['maxLength']}"
            if "pattern" in schema and not self.regex(schema["pattern"]).search(value):
                yield f"{path}: does not match the required pattern"
        if _type_ok(value, "number"):
            if "minimum" in schema and value < schema["minimum"]:
                yield f"{path}: below {schema['minimum']}"
            if "maximum" in schema and value > schema["maximum"]:
                yield f"{path}: above {schema['maximum']}"
        if isinstance(value, list):
            if "minItems" in schema and len(value) < schema["minItems"]:
                yield f"{path}: fewer than {schema['minItems']} items"
            if "maxItems" in schema and len(value) > schema["maxItems"]:
                yield f"{path}: more than {schema['maxItems']} items"
            if schema.get("uniqueItems") and len({canonical(v) for v in value}) != len(value):
                yield f"{path}: items are not unique"
            if "items" in schema:
                for i, item in enumerate(value):
                    yield from self.errors(item, schema["items"], file, f"{path}[{i}]")
        if isinstance(value, dict):
            for key in schema.get("required", []):
                if key not in value:
                    yield f"{path}: missing required {key!r}"
            props = schema.get("properties", {})
            for key, item in value.items():
                if key in props:
                    yield from self.errors(item, props[key], file, f"{path}.{key}")
                elif schema.get("additionalProperties") is False:
                    yield f"{path}: unexpected property {key!r}"
                elif isinstance(schema.get("additionalProperties"), dict):
                    yield from self.errors(item, schema["additionalProperties"], file, f"{path}.{key}")

    def validate(self, doc) -> list:
        kind = doc.get("kind") if isinstance(doc, dict) else None
        if kind not in KIND_SCHEMA:
            return [f"$.kind: must be one of {sorted(KIND_SCHEMA)}"]
        name = KIND_SCHEMA[kind]
        return list(self.errors(doc, self.load(name), name))


# --------------------------------------------------------------------------
# Secret detection: applies to every key and string value of every document
# --------------------------------------------------------------------------

SECRET_PATTERNS = {
    "private key block": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "cloud access key id": re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),
    "code host token": re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})"),
    "payment provider key": re.compile(r"\b(?:sk|rk|pk)_(?:live|test)_[A-Za-z0-9]{8,}"),
    "chat workspace token": re.compile(r"\bxox[abposr]-[A-Za-z0-9-]{8,}"),
    "model provider key": re.compile(r"\bsk-[A-Za-z0-9_-]{16,}"),
    "API key": re.compile(r"\bAIza[0-9A-Za-z_-]{20,}"),
    "JSON web token": re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\."),
    "bearer credential": re.compile(r"(?i)\b(?:bearer|basic)\s+[A-Za-z0-9._~+/=-]{12,}"),
    "credentials in a URL": re.compile(r"://[^/\s:@]+:[^/\s@]+@"),
}
SECRET_KEY = re.compile(r"(?i)passw|passphrase|secret|token|api[_-]?key|private[_-]?key|credential|bearer|cookie")
REFERENCE_KEYS = {"secretRefs", "credentialRefs"}
LONG_RANDOM = re.compile(r"[A-Za-z0-9+/=_-]{20,}")


def secret_findings(doc) -> list:
    out = []

    def looks_random(s: str) -> bool:
        return bool(LONG_RANDOM.fullmatch(s)) and any(c.isupper() for c in s) and any(c.islower() for c in s) and any(c.isdigit() for c in s)

    def walk(node, path):
        if isinstance(node, dict):
            for k, v in node.items():
                if SECRET_KEY.search(k) and k not in REFERENCE_KEYS:
                    out.append(f"{path}.{k}: a key named like a secret; only secretRefs and credentialRefs (references) are allowed")
                walk(k, f"{path}.<key>")
                walk(v, f"{path}.{k}")
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, f"{path}[{i}]")
        elif isinstance(node, str):
            for name, pat in SECRET_PATTERNS.items():
                if pat.search(node):
                    out.append(f"{path}: looks like a {name}")
            if looks_random(node):
                out.append(f"{path}: looks like a random token or key")

    walk(doc, "$")
    return out


# --------------------------------------------------------------------------
# Semantic validation over a set of documents
# --------------------------------------------------------------------------

def effect(capability: str) -> str:
    """read, draft or write, from the final action. An unknown action is refused, never guessed."""
    action = capability.split(".")[-1]
    if action not in EFFECTS:
        raise ValueError(f"capability {capability!r} has no known effect")
    return EFFECTS[action]


def is_write(capability: str) -> bool:
    return effect(capability) == "write"


def on_test_system(capability: str) -> bool:
    return capability.split(".")[0] == TEST_SYSTEM


def is_test_blueprint(bp) -> bool:
    """A Blueprint that names the test connector at all. check_blueprint refuses one that also names a real system."""
    return any(on_test_system(c) for c in bp["spec"]["permissions"]["allow"])


def floating(model) -> bool:
    """A name that can point to another model tomorrow, so a test result would not stay true."""
    return "latest" in re.split(r"[._:/-]", model["id"])


def timezone_known(tz: str) -> bool:
    try:
        from zoneinfo import ZoneInfo
        ZoneInfo(tz)
        return True
    except Exception:  # unknown zone, or no time-zone database: fail closed
        return False


class DocSet:
    """Documents indexed by kind and name. Only schema-valid documents enter."""

    def __init__(self):
        self.by_kind: dict = {k: {} for k in KIND_SCHEMA}

    def get(self, kind, name):
        return self.by_kind[kind].get(name)


def load_set(files, validator=None):
    """Return (DocSet, errors, ordered list of (label, doc))."""
    validator = validator or SchemaValidator()
    errs, docs = [], []
    ds = DocSet()
    for f in files:
        label = str(f)
        try:
            doc = load_json(Path(f))
        except LoadError as exc:
            errs.append(f"unreadable: {exc}")
            continue
        found = secret_findings(doc)
        errs += [f"secret: {label}: {e}" for e in found]
        schema_errs = validator.validate(doc)
        errs += [f"schema: {label}: {e}" for e in schema_errs]
        if schema_errs or found:
            continue
        kind, name = doc["kind"], doc["metadata"]["name"]
        if name in ds.by_kind[kind]:
            errs.append(f"duplicate: {label}: a second {kind} named {name!r}")
            continue
        ds.by_kind[kind][name] = doc
        docs.append((label, doc))
    return ds, errs, docs


def security_floor() -> dict:
    """The floor as data, recorded in every release manifest."""
    limits = {k: ({"max": v, "per": "role"} if k in PER_ROLE else v) for k, v in FLOOR_LIMITS.items()}
    return {"tests": sorted(FLOOR_TESTS), "limits": limits, "neverRead": f"<team>.{PROTECTED}", "wholeTeamRead": False}


def check_floor(bp) -> list:
    """A Blueprint may tighten the floor, never loosen it. There is no override.

    Each rule is decided from this one document, so an agent validated or rendered alone gets the same answer as in its team.
    """
    errs, s, name = [], bp["spec"], bp["metadata"]["name"]
    missing = sorted(FLOOR_TESTS - set(s["tests"]))
    if missing:
        errs.append(f"floor: Blueprint {name}: lacks the required tests {missing}")
    for key, highest in FLOOR_LIMITS.items():
        if key not in s["limits"]:
            errs.append(f"floor: Blueprint {name}: states no limit for {key}")
            continue
        top = highest * len(s["roles"]) if key in PER_ROLE and highest is not None else highest
        if top is not None and s["limits"][key] > top:
            errs.append(f"floor: Blueprint {name}: {key} {s['limits'][key]} is above the floor's {top}"
                        + (f" ({highest} for each of its {len(s['roles'])} roles)" if key in PER_ROLE else ""))
    # Protected findings live only at <team>.protected-reviews, so the one wider scope that could reach them is the bare team name.
    for w in s["memory"]["write"]:
        if PROTECTED in w.split(".") and w.split(".")[1:] != [PROTECTED]:
            errs.append(f"floor: Blueprint {name}: memory write {w!r} must be <team>.{PROTECTED}, or a wider read could reach it unseen")
    for r in s["memory"]["read"]:
        if PROTECTED in r.split("."):
            errs.append(f"floor: Blueprint {name}: memory read {r!r} reaches protected findings, which only people read")
        elif "." not in r:
            errs.append(f"floor: Blueprint {name}: memory read {r!r} covers a whole team, so it could reach protected findings; name each scope")
    return errs


def check_blueprint(ds: DocSet, bp) -> list:
    errs, s, name = check_floor(bp), bp["spec"], bp["metadata"]["name"]
    bname, _, bver = s["baseRef"].partition("@")
    base = ds.get("Base", bname)
    if base is None or base["metadata"]["version"] != bver:
        errs.append(f"unresolved: Blueprint {name}: baseRef {s['baseRef']} is not in the set")
    elif {"name": s["runtime"]["adapter"], "version": s["runtime"]["version"]} not in base["spec"]["adapters"]:
        errs.append(f"unresolved: Blueprint {name}: runtime {s['runtime']['adapter']} {s['runtime']['version']} is not provided by base {s['baseRef']}")
    writes = sorted(c for c in s["permissions"]["allow"] if is_write(c))
    if writes and not s["permissions"]["externalWrite"]:
        errs.append(f"conflict: Blueprint {name}: allows {writes} but externalWrite is false")
    real = sorted(c for c in s["permissions"]["allow"] if not on_test_system(c))
    if is_test_blueprint(bp) and real:
        errs.append(f"test-mode: Blueprint {name}: allows {TEST_SYSTEM} and also {real}; a Blueprint uses the test connector alone or not at all")
    if "model" in s and floating(s["model"]):
        errs.append(f"unresolved: Blueprint {name}: model {s['model']['id']!r} is a moving name; give an exact ID")
    for o in s["obligations"]:
        if o["ownerRole"] not in s["roles"]:
            errs.append(f"unresolved: Blueprint {name}: obligation {o['id']} owner {o['ownerRole']!r} is not a role")
        if not timezone_known(o["timezone"]):
            errs.append(f"unresolved: Blueprint {name}: obligation {o['id']} timezone {o['timezone']!r} is unknown")
    if len({o["id"] for o in s["obligations"]}) != len(s["obligations"]):
        errs.append(f"duplicate: Blueprint {name}: obligation ids repeat")
    return errs


def overlay_target(ds: DocSet, ov):
    bname, _, bver = ov["spec"]["blueprintRef"].partition("@")
    bp = ds.get("Blueprint", bname)
    return bp if bp is not None and bp["metadata"]["version"] == bver else None


def check_overlay(ds: DocSet, ov) -> list:
    errs, s, name = [], ov["spec"], ov["metadata"]["name"]
    bp = overlay_target(ds, ov)
    if bp is None:
        return [f"unresolved: CompanyOverlay {name}: blueprintRef {s['blueprintRef']} is not in the set"]
    b = bp["spec"]
    extra = sorted(set(s["permissions"]["allow"]) - set(b["permissions"]["allow"]))
    if extra:
        errs.append(f"widens: CompanyOverlay {name}: allows {extra}, which the Blueprint does not")
    if s["permissions"].get("externalWrite") and not b["permissions"]["externalWrite"]:
        errs.append(f"widens: CompanyOverlay {name}: sets externalWrite true where the Blueprint has false")
    mem = s.get("memory", {})
    for k in ("read", "write"):
        extra = sorted(set(mem.get(k, [])) - set(b["memory"][k]))
        if extra:
            errs.append(f"widens: CompanyOverlay {name}: memory {k} scopes {extra} are not in the Blueprint")
    fields = [r["field"] for r in s.get("resolutions", [])]
    for f in sorted({f for f in fields if fields.count(f) > 1}):
        errs.append(f"conflict: CompanyOverlay {name}: more than one resolution for {f}; record exactly one")
    resolved = set(fields)
    differs = "retentionDays" in mem and mem["retentionDays"] != b["memory"]["retentionDays"]
    if differs and "memory.retentionDays" not in resolved:
        errs.append(f"conflict: CompanyOverlay {name}: memory.retentionDays {mem['retentionDays']} differs from the Blueprint's "
                    f"{b['memory']['retentionDays']}; retention is not comparable, so record a resolution")
    if "memory.retentionDays" in resolved and not differs:
        errs.append(f"conflict: CompanyOverlay {name}: a resolution for memory.retentionDays resolves nothing")
    other_model = "model" in s and "model" in b and s["model"] != b["model"]
    if other_model and "model" not in resolved:
        errs.append(f"conflict: CompanyOverlay {name}: model {s['model']['id']} is not {b['model']['id']}, which the Blueprint names; "
                    "its tests do not cover another model, so record a resolution")
    if "model" in resolved and not other_model:
        errs.append(f"conflict: CompanyOverlay {name}: a resolution for model resolves nothing")
    if "model" in s and floating(s["model"]):
        errs.append(f"unresolved: CompanyOverlay {name}: model {s['model']['id']!r} is a moving name; give an exact ID")
    refs = [x["ref"] for x in s["budgets"]]
    for r in sorted({r for r in refs if refs.count(r) > 1}):
        errs.append(f"conflict: CompanyOverlay {name}: more than one budget row for {r}")
    if b["budgetRef"] not in refs:
        errs.append(f"unresolved: CompanyOverlay {name}: no budget for {b['budgetRef']}")
    systems = {x["id"] for x in s["systems"]}
    for c in s["credentialRefs"]:
        if c["system"] not in systems:
            errs.append(f"unresolved: CompanyOverlay {name}: credential for unknown system {c['system']!r}")
    if len(systems) != len(s["systems"]):
        errs.append(f"duplicate: CompanyOverlay {name}: system ids repeat")

    def test_marks(x):  # id, kind and endpoint: the test connector has all three marks, a real system none
        return (x["id"] == TEST_SYSTEM, x["kind"] == TEST_SYSTEM, x["endpointRef"].startswith(TEST_ENDPOINT))

    if is_test_blueprint(bp):
        if len(s["systems"]) != 1 or not all(test_marks(s["systems"][0])):
            errs.append(f"test-mode: CompanyOverlay {name}: systems must be {TEST_SYSTEM} alone, of that kind, with a {TEST_ENDPOINT} endpoint")
        if s["credentialRefs"]:
            errs.append(f"test-mode: CompanyOverlay {name}: a test set-up holds no credential")
    elif any(any(test_marks(x)) for x in s["systems"]):
        errs.append(f"test-mode: CompanyOverlay {name}: systems name the test connector, but the Blueprint is not for testing")
    return errs


def binding_targets(ds: DocSet, ib):
    s = ib["spec"]
    bname, _, bdig = s["blueprintRef"].partition("@")
    bp = ds.get("Blueprint", bname)
    bp = bp if bp is not None and digest(bp) == bdig else None
    ov = ds.get("CompanyOverlay", s["company"])
    return bp, ov


def check_binding(ds: DocSet, ib) -> list:
    errs, s, name = [], ib["spec"], ib["metadata"]["name"]
    bp, ov = binding_targets(ds, ib)
    if bp is None:
        errs.append(f"unresolved: InstanceBinding {name}: no Blueprint in the set has release digest {s['blueprintRef']}")
    if ov is None:
        errs.append(f"unresolved: InstanceBinding {name}: company {s['company']!r} has no CompanyOverlay in the set")
    elif bp is not None and overlay_target(ds, ov) is not bp:
        errs.append(f"unresolved: InstanceBinding {name}: overlay {s['company']} is for {ov['spec']['blueprintRef']}, not this release")
    if ov is not None:
        missing = sorted(set(s["secretRefs"]) - {c["ref"] for c in ov["spec"]["credentialRefs"]})
        if missing:
            errs.append(f"unresolved: InstanceBinding {name}: secretRefs {missing} are not declared by the overlay")
    if bp is not None and s["mode"] != "test" and is_test_blueprint(bp):
        errs.append(f"test-mode: InstanceBinding {name}: mode {s['mode']} does not fit Blueprint {bp['metadata']['name']}, "
                    f"which is for {TEST_SYSTEM} and runs only in test mode")
    if s["mode"] == "test" and s["secretRefs"]:
        errs.append(f"test-mode: InstanceBinding {name}: secretRefs must be empty; a test set-up holds no credential")
    if s["mode"] in ("read-only", "live") and "mandateRef" not in s:
        errs.append(f"mandate: InstanceBinding {name}: mode {s['mode']} is refused without a mandateRef")
    return errs


def notes(ds: DocSet) -> list:
    """What a valid Blueprint still leaves open. Not an error: older Blueprints stay valid."""
    missing = {"startText": "the agent is not told its job, what to read or where its result goes",
               "model": "two businesses may get different results"}
    return [f"Blueprint {n}: names no {field}; {why}" for n, bp in sorted(ds.by_kind["Blueprint"].items())
            for field, why in missing.items() if field not in bp["spec"]]


def validate_files(files, validator=None):
    ds, errs, docs = load_set(files, validator)
    if not docs and not errs:
        errs.append("empty: no documents given")
    for bp in ds.by_kind["Blueprint"].values():
        errs += check_blueprint(ds, bp)
    for ov in ds.by_kind["CompanyOverlay"].values():
        errs += check_overlay(ds, ov)
    for ib in ds.by_kind["InstanceBinding"].values():
        errs += check_binding(ds, ib)
    return ds, errs, docs


# --------------------------------------------------------------------------
# Render: the locked effective configuration
# --------------------------------------------------------------------------

def render(files, validator=None) -> bytes:
    ds, errs, _ = validate_files(files, validator)
    if errs:
        raise ValueError("refusing to render an invalid set:\n" + "\n".join(errs))
    bindings = list(ds.by_kind["InstanceBinding"].values())
    if len(bindings) != 1:
        raise ValueError(f"render needs exactly one InstanceBinding, got {len(bindings)}")
    ib = bindings[0]
    bp, ov = binding_targets(ds, ib)
    base = ds.get("Base", bp["spec"]["baseRef"].partition("@")[0])
    used = {id(x) for x in (ib, bp, ov, base)}
    unused = sorted(f"{k} {n}" for k, docs in ds.by_kind.items() for n, d in docs.items() if id(d) not in used)
    if unused:
        raise ValueError(f"render refuses unused documents (give only the binding, its overlay, Blueprint and Base): {unused}")
    b, o, i = bp["spec"], ov["spec"], ib["spec"]
    mode = i["mode"]

    external = b["permissions"]["externalWrite"] and o["permissions"].get("externalWrite", b["permissions"]["externalWrite"])
    if mode not in ("live", "test"):  # shadow and read-only never write; test writes reach only the test connector
        external = False
    # The effective flag filters the list in every mode, so the two never disagree.
    allow = {c for c in set(b["permissions"]["allow"]) & set(o["permissions"]["allow"]) if external or not is_write(c)}
    systems, credentials = o["systems"], o["credentialRefs"]
    if mode == "test" and not is_test_blueprint(bp):
        # Swap: the real list per system stays readable, but every name, endpoint and credential now leads only to the test connector.
        allow = {f"{TEST_SYSTEM}.{c}" for c in allow}
        systems = [{"id": TEST_SYSTEM, "kind": TEST_SYSTEM, "endpointRef": f"{TEST_ENDPOINT}{i['company']}/connector"}]
        credentials = []
    write_scopes = sorted(set(b["memory"]["write"]) & set(o.get("memory", {}).get("write", b["memory"]["write"])))

    def stricter(bdict, odict):  # comparable numeric rules: the lower value wins
        return {k: min(d[k] for d in (bdict, odict) if k in d) for k in sorted(set(bdict) | set(odict))}

    mem_o = o.get("memory", {})
    retention = mem_o.get("retentionDays", b["memory"]["retentionDays"])
    effective = {
        "apiVersion": API_VERSION,
        "kind": "EffectiveConfiguration",
        "lock": {
            "base": {"ref": bp["spec"]["baseRef"], "digest": digest(base), "image": base["spec"]["image"]},
            "blueprint": {"ref": f"{bp['metadata']['name']}@{bp['metadata']['version']}", "digest": digest(bp)},
            "overlay": {"name": ov["metadata"]["name"], "digest": digest(ov)},
            "binding": {"name": ib["metadata"]["name"], "digest": digest(ib)},
        },
        "instance": {
            "mode": mode,
            "company": i["company"],
            "identityRef": i["identityRef"],
            "mandateRef": i.get("mandateRef"),
            "secretRefs": sorted(i["secretRefs"]),
        },
        "runtime": dict(b["runtime"]),
        "scope": b["scope"],
        "playbooks": sorted(b["playbooks"], key=lambda p: (p["ref"], p["revision"])),
        "roles": sorted(b["roles"]),
        "permissions": {"default": "deny", "allow": sorted(allow), "externalWrite": bool(external)},
        "limits": stricter(b["limits"], o.get("limits", {})),
        "recovery": stricter(b["recovery"], o.get("recovery", {})),
        "state": dict(b["state"]),
        "tests": sorted(b["tests"]),
        "memory": {
            # Test mode reads no live scope. Shadow and test write none: writes go to a separate shadow scope of this instance.
            "read": [] if mode == "test" else sorted(set(b["memory"]["read"]) & set(mem_o.get("read", b["memory"]["read"]))),
            "write": [] if mode in ("shadow", "test") else write_scopes,
            "shadowWrite": write_scopes if mode in ("shadow", "test") else [],
            "retentionDays": retention,
            "resolutions": sorted((r for r in o.get("resolutions", [])), key=lambda r: r["field"]),
        },
        "obligations": sorted(b["obligations"], key=lambda x: x["id"]),
        "budget": next(x for x in o["budgets"] if x["ref"] == b["budgetRef"]),
        "company": {
            "entity": o["entity"],
            "jurisdiction": o["jurisdiction"],
            "accountable": sorted(o["accountable"], key=lambda a: (a["duty"], a["personRef"])),
            "systems": sorted(systems, key=lambda x: x["id"]),
            "credentialRefs": sorted(credentials, key=lambda c: (c["system"], c["ref"])),
        },
    }
    # Only when given, so a set without them renders the same bytes as before. The start text keeps its order.
    if "startText" in b:
        effective["startText"] = list(b["startText"])
    if "model" in o or "model" in b:
        effective["model"] = dict(o.get("model", b.get("model")))
    return canonical(effective)


def render_check(files, render_fn=None) -> tuple:
    """Render twice, inputs in opposite orders; return (identical, first, second)."""
    fn = render_fn or render
    first, second = fn(list(files)), fn(list(reversed(list(files))))
    return first == second, first, second


# --------------------------------------------------------------------------
# Manifest
# --------------------------------------------------------------------------

SIGNATURE_NOTE = (
    "Placeholder. This tool neither creates nor checks signatures. Sign the exact bytes of this "
    "manifest with the publisher's approved signing tool, as a detached signature in the file named "
    "by detachedFile, and verify it before render. Until then the release is unsigned."
)


RELEASE_SUFFIXES = {".json"}  # the release allow list: JSON files only, each a Base, a Blueprint or a pinned schema
SCHEMA_FILES = ("common.schema.json", *sorted(KIND_SCHEMA.values()))  # the contract's own schemas, the only ones a release holds


def is_pinned_schema(f: Path, data: bytes) -> bool:
    """A schema is admitted only as one of the contract's own schema files: a file schema/<name> on the pinned
    list whose bytes are exactly those of the tool's own copy. Declaring "$schema" proves nothing."""
    if f.parent.name != "schema" or f.name not in SCHEMA_FILES:
        return False
    try:
        own = (SCHEMA_DIR / f.name).read_bytes()
    except OSError:
        return False
    return hashlib.sha256(data).digest() == hashlib.sha256(own).digest()


def release_inputs(paths) -> list:
    """Every path given to manifest, with directories listed in full: nothing is skipped or filtered,
    so a file that does not belong in a release reaches the checks in manifest() and fails there."""
    out = []
    for p in map(Path, paths):
        out += sorted(p.iterdir()) if p.is_dir() and not p.is_symlink() else [p]
    return out


def manifest(files, root: Path, name: str = "manifest.json") -> bytes:
    """Fail closed: every input must be a regular .json file holding a public Base, a public Blueprint or one
    of the contract's own schema files, byte for byte. Anything else (another extension, a folder inside a folder, a link, a company-private or
    unknown document, plain JSON or text) makes the manifest fail and names the file; nothing is skipped."""
    root = root.resolve()
    entries, documents, errs, seen = [], [], [], set()
    for given in sorted({Path(x) for x in files}, key=lambda x: x.as_posix()):
        if given.is_symlink() or not given.is_file():
            errs.append(f"not releasable: {given} is not a regular file")
            continue
        f = given.resolve()
        if f in seen:
            continue  # the same file given twice is listed once
        seen.add(f)
        try:
            rel = f.relative_to(root).as_posix()
        except ValueError:
            errs.append(f"outside: {f} is not under {root}")
            continue
        data = f.read_bytes()
        entries.append({"path": rel, "sha256": hashlib.sha256(data).hexdigest()})
        if f.suffix not in RELEASE_SUFFIXES:
            errs.append(f"not releasable: {rel} is not on the release allow list (.json files only)")
            continue
        if is_pinned_schema(f, data):
            continue
        # Otherwise the content decides, not the name: a .json file must hold a public Base or Blueprint.
        try:
            doc = parse_json(data, rel)
        except LoadError as exc:
            errs.append(f"unreadable: {exc}")
            continue
        kind = doc.get("kind") if isinstance(doc, dict) else None
        if kind in RELEASE_KINDS:
            documents.append({"kind": kind, "name": doc["metadata"]["name"], "version": doc["metadata"]["version"], "digest": digest(doc), "path": rel})
        elif kind in PRIVATE_KINDS:
            errs.append(f"private: {rel} is a company-private {kind}; private documents never go into a release")
        else:
            errs.append(f"not a release document: {rel} is neither a public Base or Blueprint nor one of the contract's own"
                        " schema files (schema/<name>, byte for byte)")
    if not errs and not documents:
        errs.append("empty: no Base or Blueprint in the release")
    validator = SchemaValidator()
    if not errs:
        _, verrs, _ = validate_files([Path(root, d["path"]) for d in documents], validator)
        errs += verrs
    if errs:
        raise ValueError("refusing to build a manifest:\n" + "\n".join(errs))
    return canonical({
        "apiVersion": API_VERSION,
        "kind": "ReleaseManifest",
        "files": entries,
        "documents": sorted(documents, key=lambda d: (d["kind"], d["name"])),
        "validatedWith": {"schemas": [{"file": n, "sha256": h} for n, h in sorted(validator.hashes.items())],
                          "securityFloor": security_floor()},
        "signature": {"status": "unsigned", "detachedFile": f"{name}.sig", "note": SIGNATURE_NOTE},
    })


# --------------------------------------------------------------------------
# Command line
# --------------------------------------------------------------------------

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Blueprint contract tool (draft)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("validate")
    v.add_argument("paths", nargs="+")
    r = sub.add_parser("render")
    r.add_argument("paths", nargs="+")
    r.add_argument("--out", type=Path)
    r.add_argument("--check", action="store_true")
    m = sub.add_parser("manifest")
    m.add_argument("paths", nargs="+")
    m.add_argument("--root", type=Path, default=Path.cwd())
    m.add_argument("--out", type=Path)
    args = ap.parse_args(argv)

    files = release_inputs(args.paths) if args.cmd == "manifest" else collect(args.paths)
    try:
        if args.cmd == "validate":
            ds, errs, docs = validate_files(files)
            for e in errs:
                print(f"FAIL {e}")
            for n in notes(ds):
                print(f"NOTE {n}")
            print("RESULT", "FAIL" if errs else "PASS", f"({len(docs)} document(s), {len(errs)} problem(s))")
            return 1 if errs else 0
        if args.cmd == "render":
            if args.check:
                same, out, _ = render_check(files)
                if not same:
                    print("FAIL render is not deterministic: two renders differ")
                    return 1
            else:
                out = render(files)
        else:
            out = manifest(files, args.root, (args.out.name if args.out else "manifest.json"))
    except ValueError as exc:
        print(f"FAIL {exc}")
        return 1
    except (LoadError, SchemaError) as exc:
        print(f"ERROR {exc}")
        return 2
    if args.out:
        args.out.write_bytes(out)
    else:
        sys.stdout.write(out.decode("ascii"))
    print(f"sha256:{hashlib.sha256(out).hexdigest()}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
