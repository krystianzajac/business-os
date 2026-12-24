#!/bin/sh
# report.sh: build the report-back bundle in /opt/bos/finance-ops/report-back. It is a fresh, explicit
# allowlist of files: versions.txt, hashes.txt (recomputed now), results.txt (check IDs and statuses only),
# SHA256SUMS, and optionally notes.txt (at most 40 lines of 200 plain characters, written by the instance).
# Any earlier bundle is removed first, so report-back only ever holds a bundle this invocation verified. The new
# bundle is made read-only and scanned for the expected credentials of the stage the ledger records, business
# terms and anything that looks like a secret. Every expected credential must be read successfully: if any read
# fails, the bundle stays local as report-back.incomplete and nothing is offered. On success the last line is
# "BUNDLE <path> sha256=<checksum of its SHA256SUMS>": export only that path, with that checksum. Run it before
# the teardown, while the role key files still exist. Nothing else in finance-ops leaves the host.
# usage: sh report.sh [file of RESULT lines pasted from finance-agent's Terminal] [notes file]
# Run as the operator's admin account (sudo prompts, to hash the locked files and read the local API keys).
set -eu
K=$(cd "$(dirname "$0")" && pwd); . "$K/fa-env.sh"
need_admin
need_tools python3 shasum
EV=$OPS/evidence; PV=$OPS/private; OUT=$OPS/report-back; NEW=$OPS/report-back.new; BAD=$OPS/report-back.incomplete
[ -d "$EV" ] || stop "no $EV"
for d in "$OUT" "$NEW" "$BAD"; do if [ -e "$d" ]; then chmod -R u+w "$d"; rm -rf "$d"; fi; done
mkdir -m 0700 "$NEW"
DENY=$PV/deny-list; ( umask 077; : > "$DENY" )
trap 'rm -f "$DENY"' EXIT
strip() { awk '$1 == "RESULT" && NF >= 3 { print $1, $2, $3 }' "$@"; }

# versions.txt
{ echo "kit_version=$KIT_VERSION"; echo "macos=$(sw_vers -productVersion) ($(sw_vers -buildVersion))"
  echo "hermes_tag=$HERMES_TAG"; echo "hermes_commit=$HERMES_COMMIT"
  sed -n 's/^python=/hermes_python=/p' "$EV/hermes.txt" 2> /dev/null || true
  echo "basic_memory=$BM_VERSION"
  echo "colima=$(colima version 2> /dev/null | awk 'NR==1 {print $3}')"; } > "$NEW/versions.txt"

# hashes.txt, recomputed now; whether each matches its record goes into results.txt
H=$NEW/hashes.txt; RES=$NEW/results.txt; : > "$H"; echo "[manifest]" > "$RES"
_ks=$(cd "$K" && shasum -a 256 ./*.sh ./*.py ./*.sb ./*.txt templates/*) || stop "cannot checksum the kit"
printf '%s\n' "$_ks" | sed 's|  \./|  kit/|; s|  templates/|  kit/templates/|' >> "$H"
verify() { # verify <id> <label> <recorded hash or empty> <command printing the current hash>
  _id=$1; _lb=$2; _rec=$3; shift 3
  _now=$("$@" 2> /dev/null | awk '{ print $1 }') || _now=
  if [ -n "$_now" ]; then echo "$_now  $_lb" >> "$H"; fi
  if [ -z "$_now" ]; then echo "RESULT $_id NOT-CHECKED" >> "$RES"
  elif [ -z "$_rec" ]; then echo "RESULT $_id INFO" >> "$RES"
  elif [ "$_now" = "$_rec" ]; then echo "RESULT $_id PASS" >> "$RES"
  else echo "RESULT $_id FAIL" >> "$RES"; fi; }
rec() { awk -v f="$2" '$2 == f { print $1 }' "$1" 2> /dev/null || true; }
verify M1-uvlock hermes/uv.lock "$(awk '{ print $1 }' "$EV/hermes-uvlock.sha256" 2> /dev/null || true)" \
  $SUDO shasum -a 256 "$B/hermes/$HERMES_TAG/uv.lock"
verify M2-bm-freeze bm-freeze.txt "$(awk '{ print $1 }' "$EV/bm-freeze.sha256" 2> /dev/null || true)" shasum -a 256 "$EV/bm-freeze.txt"
for r in $ROLES; do for f in hermes/config.yaml hermes/.env hermes/SOUL.md bm/config.json; do
  verify "M3-locked-$r" "roles/$r/$f" "$(rec "$EV/locked-$r.sha256" "$B/roles/$r/$f")" $SUDO shasum -a 256 "$B/roles/$r/$f"
done; done
verify M4-pf-anchor pf.anchor "" shasum -a 256 "$OPS/egress/pf.anchor"

# results.txt: each step's and each acceptance run's check IDs and statuses, never their details
[ -f "$EV/steps.txt" ] && { echo "[steps]"; strip "$EV/steps.txt"; } >> "$RES"
for s in base tools precheck canary proxylog; do
  [ -f "$EV/summary-$s.txt" ] && { echo "[$s]"; grep -E '^(CHECK|OVERALL) ' "$EV/summary-$s.txt" | awk '{ print $1, $2, $3 }' | sed 's/ $//'; } >> "$RES"
done
[ -n "${1:-}" ] && { echo "[finance-agent]"; strip "$1"; } >> "$RES"
[ -n "${2:-}" ] && cp "$2" "$NEW/notes.txt"

# The deny list, one "tag<TAB>value" per line. The stage the ledger records decides which credentials must
# be present: "stage roles" (written by step 40 before any key exists): each role's local API key; "stage
# inputs" (written by 40-roles.sh --inputs before inputs.env exists): the model ID, and in api_key mode the
# provider host and base URL; "stage signin" (written by step 40 in subscription mode before the shared Hermes
# root exists): the access and refresh tokens in its auth.json (and any ID token).
# A failed stage lookup, a file present without its stage, or a missing file or value, or a value under 4
# characters (the scan cannot look for it, so it is never listed as SCREENED), means the coverage
# cannot be established, and the report stays local. bundlecheck.py checks the coverage again.
missing=; need=
deny() { printf '%s\t%s\n' "$1" "$2" >> "$DENY"; }
has() { grep -qx "stage $1" "$LEDGER"; }   # exit 0 recorded, 1 not recorded, 2 the ledger cannot be read
pstate() { # pstate <path>: one privileged check of the entry itself: 10 present, 11 absent (ENOENT), else an error
  _rc=0; $SUDO python3 -I -c 'import os, sys
try:
    os.lstat(sys.argv[1])
except FileNotFoundError:
    sys.exit(11)
sys.exit(10)' "$1" 2> /dev/null || _rc=$?
  return "$_rc"; }
nostage() { # nostage <stage> <path>: with no stage recorded, the path must be confirmed absent
  _rc=0; pstate "$2" || _rc=$?
  case $_rc in 11) ;; 10) missing="$missing $1-stage ($2 exists, the ledger has no $1 stage)" ;;
    *) missing="$missing $1-check (cannot inspect $2, exit $_rc)" ;; esac; }
st_roles=0; has roles || st_roles=$?; st_inputs=0; has inputs || st_inputs=$?; st_signin=0; has signin || st_signin=$?
if [ "$st_roles" = 2 ] || [ "$st_inputs" = 2 ] || [ "$st_signin" = 2 ]; then missing=" the-ledger (the stage reached cannot be established)"
else
  [ "$st_inputs" = 0 ] || [ ! -e "$OPS/inputs.env" ] || missing="$missing inputs-stage (inputs.env exists, the ledger has no inputs stage)"
  [ "$st_roles" = 0 ] || nostage roles "$B/roles"
  [ "$st_signin" = 0 ] || nostage signin "$CODEX_ROOT"
  if [ "$st_roles" = 0 ]; then
    for r in $ROLES; do
      need="$need role-key-$r"
      v=$($SUDO sed -n 's/^API_SERVER_KEY=//p' "$B/roles/$r/hermes/.env" 2> /dev/null) && [ ${#v} -ge 4 ] && deny "role-key-$r" "$v" || missing="$missing role-key-$r"
    done
  fi
  if [ "$st_inputs" = 0 ]; then
    mode=$(python3 -I "$K/inputs.py" get "$OPS/inputs.env" AUTH_MODE 2> /dev/null) || mode=
    case $mode in subscription) keys=MODEL_ID;; api_key) keys="PROVIDER_HOST BASE_URL MODEL_ID";; *) keys=; missing="$missing input-AUTH_MODE";; esac
    for k in $keys; do
      need="$need input-$k"
      v=$(python3 -I "$K/inputs.py" get "$OPS/inputs.env" "$k" 2> /dev/null) && [ ${#v} -ge 4 ] && deny "input-$k" "$v" || missing="$missing input-$k"
    done
  fi
  if [ "$st_signin" = 0 ]; then   # every token in the shared auth.json, wherever Hermes keeps a copy of it
    need="$need auth-access-token auth-refresh-token"
    # Read as the recorded Finance uid, never as root: no symlink is followed, and the opened file must be a regular
    # file owned by that uid with mode 0600. Anything else is no reading, and the report stays local.
    fuid=$(recorded user "$FA"); fuid=${fuid#uid=}
    if [ -n "$fuid" ] && tok=$($SUDO -u "#$fuid" python3 -I -c 'import json, os, stat, sys
fd = os.open(sys.argv[1], os.O_RDONLY | os.O_NOFOLLOW)
st = os.fstat(fd)
if not stat.S_ISREG(st.st_mode) or st.st_uid != int(sys.argv[2]) or stat.S_IMODE(st.st_mode) != 0o600:
    sys.exit("auth.json is not a regular file owned by uid %s with mode 0600" % sys.argv[2])
seen = set()
def walk(x, k=""):
    if isinstance(x, dict):
        for kk, v in x.items(): walk(v, kk)
    elif isinstance(x, list):
        for v in x: walk(v, k)
    elif isinstance(x, str) and k in ("access_token", "refresh_token", "id_token") and x not in seen:
        seen.add(x); print("auth-%s\t%s" % (k.replace("_", "-"), x))
walk(json.load(os.fdopen(fd)))' "$CODEX_ROOT/auth.json" "$fuid" 2> /dev/null); then
      for t in auth-access-token auth-refresh-token; do
        printf '%s\n' "$tok" | awk -F '\t' -v t="$t" '$1 == t && length($2) >= 4 { f = 1 } END { exit !f }' || missing="$missing $t"; done
      printf '%s\n' "$tok" | awk -F '\t' 'length($2) >= 4' >> "$DENY"
    else missing="$missing auth-tokens (cannot read $CODEX_ROOT/auth.json as uid ${fuid:-unknown}: missing, a link, not 0600 or not that owner)"; fi
  fi
fi
deny canary "$CANARY"; deny canary zeppelin; deny canary periwinkle; deny host "$(hostname -s)"; deny admin "$ADMIN"
# The deny list is built from the records; a search that fails is never an empty list of terms.
_g=$(grep -rhE '^(entity|title):' "$K/../records") || stop "cannot read the records to build the deny list"
printf '%s\n' "$_g" | sed 's/^[a-z]*: *//; s/^"//; s/"$//; s/^[a-z]*\///' | while IFS= read -r v; do deny record "$v"; done
_g=$(grep -rhoE '[A-Z]+-ONLY-MARKER-[a-z]+' "$K/../records") || { [ $? = 1 ] || stop "cannot read the records to build the deny list"; _g=; }
printf '%s\n' "$_g" | while IFS= read -r v; do [ -z "$v" ] || deny record "$v"; done

_sums=$(cd "$NEW" && shasum -a 256 ./*.txt) || stop "cannot checksum the bundle"
printf '%s\n' "$_sums" | sed 's|  \./|  |' > "$NEW/SHA256SUMS"
# A folder is renamed only while it is writable: some macOS versions (15 on CI) refuse to rename a read-only one.
chmod 0400 "$NEW"/*
if [ -n "$missing" ]; then
  mv "$NEW" "$BAD"; chmod 0500 "$BAD"
  stop "INCOMPLETE: could not read, or cannot screen (under 4 characters), the expected credentials:$missing. The bundle stays local at $BAD; nothing is offered"
fi
chmod 0500 "$NEW"                                      # a read-only snapshot; the scan reads only that
if python3 -I "$K/bundlecheck.py" "$NEW" "$DENY" "$(echo $need | tr ' ' ',')"; then
  chmod 0700 "$NEW"; mv "$NEW" "$OUT"; chmod 0500 "$OUT"
  # Scanned again where it is offered, read-only once more: what is offered is exactly what passed.
  dg=$(python3 -I "$K/bundlecheck.py" "$OUT" "$DENY" "$(echo $need | tr ' ' ',')" | sed -n 's/^DIGEST //p') && [ -n "$dg" ] \
    || { chmod -R u+w "$OUT"; rm -rf "$OUT"; stop "the bundle failed its second scan after the move and was deleted; nothing is offered"; }
  # The hand-off, before anything is shown or offered: the same full check again (allowlist, regular read-only
  # files, no link, checksums, deny list), naming the same SHA256SUMS digest, and the folder holds exactly the
  # files SHA256SUMS lists plus itself (nothing added, nothing missing).
  hd=$(python3 -I "$K/bundlecheck.py" "$OUT" "$DENY" "$(echo $need | tr ' ' ',')" | sed -n 's/^DIGEST //p') \
    && [ -n "$hd" ] && [ "$hd" = "$dg" ] \
    && [ "$(ls -A "$OUT" | sort)" = "$({ cut -c67- "$OUT/SHA256SUMS"; echo SHA256SUMS; } | sort)" ] \
    || { chmod -R u+w "$OUT"; rm -rf "$OUT"; stop "the bundle changed after its scan and was deleted; nothing is offered"; }
  cat "$OUT/versions.txt" "$OUT/results.txt"
  echo "SCREENED:${need:- nothing (no stage recorded)}"
  echo "Read-only. The operator reads every file, then copies only this bundle to the business's own private store, for its own owner (never to Business OS):"
  echo "BUNDLE $OUT sha256=$dg"
else
  chmod -R u+w "$NEW"; rm -rf "$NEW"; stop "the new bundle failed its scan and was deleted; nothing is offered"
fi
