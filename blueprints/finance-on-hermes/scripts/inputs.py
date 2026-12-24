#!/usr/bin/env python3
"""Read inputs.env as data, never as shell, and check every value before anything uses it.
usage: inputs.py check <file> [--live]     exit 0 if valid; --live also refuses the inert placeholders
       inputs.py get <file> <KEY>          print one checked value (empty if the mode does not use it)
       inputs.py hosts <file>              print the proxy allowlist for the mode, one host per line
       inputs.py render <file> <template> <role> <base> <keychain service> <bm-env file>
                                           print the role's config.yaml; values are passed as data
AUTH_MODE=subscription (the default and recommended mode): Hermes' openai-codex provider, signed in once with a
ChatGPT Business or Enterprise subscription; needs MODEL_ID only. AUTH_MODE=api_key (the fallback): an
OpenAI-compatible provider with a key in finance-agent's keychain; needs PROVIDER_HOST, BASE_URL, MODEL_ID, TRANSPORT.
Standard library only. Holds no secret: no key or token ever goes in inputs.env."""
import json, re, sys
from urllib.parse import urlsplit

KEYS = ("AUTH_MODE", "PROVIDER_HOST", "BASE_URL", "MODEL_ID", "TRANSPORT")
MODES = {"subscription": ("AUTH_MODE", "MODEL_ID"),
         "api_key": ("AUTH_MODE", "PROVIDER_HOST", "BASE_URL", "MODEL_ID", "TRANSPORT")}
# The openai-codex provider's hosts in Hermes v0.23.6 (a6d60ed), from its source:
#   hermes_cli/auth_constants.py:74  DEFAULT_CODEX_BASE_URL = "https://chatgpt.com/backend-api/codex"  (inference)
#   hermes_cli/auth_constants.py:91  CODEX_OAUTH_TOKEN_URL = "https://auth.openai.com/oauth/token"     (token, refresh)
#   hermes_cli/auth_codex.py:1290    issuer "https://auth.openai.com" for /api/accounts/deviceauth/usercode and /token
SUBSCRIPTION_HOSTS = ("auth.openai.com", "chatgpt.com")
HOST = re.compile(r"^(?=.{1,253}$)([A-Za-z0-9]([A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+[A-Za-z][A-Za-z0-9-]{1,62}$")
MODEL = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/@+-]{0,199}$")
PATH = re.compile(r"^(/[A-Za-z0-9._~-]+)*/?$")
TRANSPORTS = ("chat_completions", "anthropic_messages")
PLACEHOLDER = "TEST-ONLY-PLACEHOLDER"


def load(path):
    vals = {}
    with open(path) as f:
        for n, line in enumerate(f, 1):
            s = line.split("#", 1)[0].strip()
            if not s:
                continue
            k, eq, v = s.partition("=")
            k, v = k.strip(), v.strip()
            if not eq or k not in KEYS:
                sys.exit("line %d: expected one of %s=<value>" % (n, ", ".join(KEYS)))
            if k in vals:
                sys.exit("line %d: %s given twice" % (n, k))
            vals[k] = v
    mode = vals.get("AUTH_MODE")
    if mode not in MODES:
        sys.exit("AUTH_MODE must be subscription (recommended) or api_key")
    missing = [k for k in MODES[mode] if k not in vals]
    if missing:
        sys.exit("missing: %s" % ", ".join(missing))
    extra = [k for k in vals if k not in MODES[mode]]
    if extra:
        sys.exit("%s is not used with AUTH_MODE=%s: remove it" % (", ".join(extra), mode))
    return vals


def problems(v, live):
    p = []
    if not MODEL.match(v["MODEL_ID"]):
        p.append("MODEL_ID has characters outside A-Z a-z 0-9 . _ : / @ + -")
    if live and any(PLACEHOLDER.lower() in x.lower() for x in v.values()):
        p.append("inputs.env still holds placeholders")
    if v["AUTH_MODE"] == "subscription":
        return p
    host = v["PROVIDER_HOST"]
    if not HOST.match(host):
        p.append("PROVIDER_HOST is not a plain host name")
    if live and host != host.lower():
        p.append("PROVIDER_HOST must be lower case")
    u = urlsplit(v["BASE_URL"])
    if u.scheme != "https":
        p.append("BASE_URL must start with https://")
    if u.netloc.lower() not in (host.lower(), host.lower() + ":443"):
        p.append("BASE_URL must use exactly the host PROVIDER_HOST, port 443, no user or password")
    if u.query or u.fragment or not PATH.match(u.path) or any(x in (".", "..") for x in u.path.split("/")):
        p.append("BASE_URL path must be plain, with no query, fragment, . or ..")
    if v["TRANSPORT"] not in TRANSPORTS:
        p.append("TRANSPORT must be one of %s" % ", ".join(TRANSPORTS))
    return p


def q(x):
    """A YAML double-quoted scalar: JSON's string escaping is valid YAML, so a quote or backslash stays data."""
    return json.dumps(x)


ENVKEY = re.compile(r"^[A-Z_][A-Z0-9_]*$")
ARGS = {"check": 2, "get": 3, "hosts": 2, "render": 7}


def model_block(v, service):
    if v["AUTH_MODE"] == "subscription":   # Hermes' own provider: fixed base URL and transport, OAuth sign-in
        return ('model:\n  provider: openai-codex                   # ChatGPT subscription sign-in; no failover\n'
                '  default: %s' % q(v["MODEL_ID"]))
    return ('model:\n  provider: finance-provider               # the named entry below; no failover\n'
            '  default: %s\nproviders:\n  finance-provider:\n    base_url: %s\n    transport: %s\n'
            '    # The key stays in finance-agent\'s login keychain. Hermes runs this command and never stores the result.\n'
            '    key_cmd: "/usr/bin/security find-generic-password -s %s -a finance-agent -w"'
            % (q(v["MODEL_ID"]), q(v["BASE_URL"]), v["TRANSPORT"], service))


def main(a):
    if not a or a[0] not in ARGS or len(a) - (a[-1] == "--live") != ARGS[a[0]]:
        sys.exit(__doc__)
    try:
        v = load(a[1])
    except OSError as e:
        sys.exit("cannot read %s: %s" % (a[1], e.strerror))
    p = problems(v, "--live" in a)
    if p:
        sys.exit("inputs.env: " + "; ".join(p))
    if a[0] == "get":
        print(v.get(a[2], ""))
    elif a[0] == "hosts":
        print("\n".join(SUBSCRIPTION_HOSTS if v["AUTH_MODE"] == "subscription" else (v["PROVIDER_HOST"],)))
    elif a[0] == "render":
        tmpl, role, base, service, bmenv = a[2:7]
        env = [(n, l.strip()) for n, l in enumerate(open(bmenv), 1) if l.strip()]
        bad = [n for n, l in env if not ENVKEY.match(l.partition("=")[0]) or "=" not in l]
        if bad:
            sys.exit("%s line %d: expected KEY=VALUE" % (bmenv, bad[0]))
        block = "\n".join("      %s: %s" % (l.partition("=")[0], q(l.partition("=")[2])) for _, l in env)
        t = open(tmpl).read()
        subs = {"@ROLE@": role, "@B@": base, "@MODEL_BLOCK@": model_block(v, service), "@BMENV@": block}
        for k, x in subs.items():
            t = t.replace(k, x)
        if re.search(r"@[A-Z_]+@", t):
            sys.exit("unfilled placeholder in the template")
        sys.stdout.write(t)


if __name__ == "__main__":
    main(sys.argv[1:])
