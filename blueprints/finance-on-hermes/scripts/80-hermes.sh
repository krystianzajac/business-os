#!/bin/sh
# 80-hermes.sh: Hermes checks, run AS finance-agent in its own Terminal (api_key mode: its login keychain must be
# unlocked).
# usage: sh 80-hermes.sh signin              subscription mode, once: the operator signs in with the device code
#        sh 80-hermes.sh start|stop <role>   start or stop one role's gateway (API on 127.0.0.1 only)
#        sh 80-hermes.sh precheck            L0 before the admin's mark: direct blocked, proxy denial, key present
#        sh 80-hermes.sh live                L1 provider reached, L2 corrected value, L3a canary read (LIVE MODEL, lead)
#        sh 80-hermes.sh prune               L3b after 70-accept.sh canary: prune, delete sessions, byte search
#        sh 80-hermes.sh probe               L3 byte search only, for example after deleting sessions by hand
# Add --dry-run to print what a subcommand would run, and change nothing.
# Never runs hermes serve, dashboard, gateway install, --yolo or one-shot mode. Prints RESULT lines.
set -u
K=$(cd "$(dirname "$0")" && pwd); . "$K/fa-env.sh"
[ "$DRY" = 1 ] || need_fa
HB=$B/hermes/$HERMES_TAG/.venv/bin/hermes
signin() { # subscription mode: one device-code sign-in into the shared Hermes root, as finance-agent, through the
  # proxy. HOME is finance-agent's and CODEX_HOME names a folder that does not exist, so no Codex CLI login (the
  # operator's or any other) can be imported; the root config also sets adopt_external_logins: false.
  [ -d "$CODEX_ROOT" ] || stop "no $CODEX_ROOT: AUTH_MODE is not subscription, or step d has not run"
  # Only after this boot's credential-free egress proof (70-accept.sh egress): direct routes blocked, and the proxy
  # enforcing exactly the subscription allowlist
  _p=$(cat "$B/etc/egress-proof" 2> /dev/null) || stop "no egress proof: the admin runs sh scripts/70-accept.sh egress first"
  _now=$(boot) || stop "this boot's identity cannot be read: no proof can match"
  _f=$(printf '%s\n' "$_p" | sed -n 's/^boot=\([^ ][^ ]*\) uid=\([0-9][0-9]*\) time=[0-9][0-9]* hosts=\(.*\)$/\1|\2|\3/p')
  [ -n "$_f" ] || stop "the egress proof is not readable as boot, uid, time and hosts"
  [ "${_f%%|*}" = "$_now" ] || stop "the egress proof is not from this boot: the admin runs 70-accept.sh egress again"
  _f=${_f#*|}; [ "${_f%%|*}" = "$(id -u)" ] || stop "the egress proof is for another uid, not $(id -u)"
  [ "${_f#*|}" = "auth.openai.com chatgpt.com" ] || stop "the egress proof is not for exactly the subscription allowlist"
  [ ! -e "$CODEX_ROOT/auth.json" ] || stop "already signed in: $CODEX_ROOT/auth.json exists. A second login of the same account revokes the first (Hermes #47096): nothing was changed"
  [ ! -e "$CODEX_ROOT/no-codex-home" ] || stop "$CODEX_ROOT/no-codex-home exists: it must not"
  run env -i HOME="$HOMES/$FA" USER="$FA" LOGNAME="$FA" PATH=/usr/bin:/bin HERMES_HOME="$CODEX_ROOT" \
    CODEX_HOME="$CODEX_ROOT/no-codex-home" HTTPS_PROXY="http://$PROXY" HTTP_PROXY="http://$PROXY" NO_PROXY=127.0.0.1,localhost \
    "$HB" auth add openai-codex || stop "the sign-in did not complete; nothing else was changed"
  [ "$DRY" = 1 ] && exit 0
  [ "$(stat -f '%Su %Lp' "$CODEX_ROOT/auth.json" 2> /dev/null)" = "$(id -un) 600" ] \
    && result S1-signin PASS "signed in: $CODEX_ROOT/auth.json, $(id -un), 0600" || result S1-signin FAIL "no auth.json owned by $(id -un) with mode 0600"
  step_end; }
cred_ok() { # the mode's credential is present: the shared sign-in (subscription) or the keychain key (api_key)
  if [ -d "$CODEX_ROOT" ]; then [ "$(stat -f '%Su %Lp' "$CODEX_ROOT/auth.json" 2> /dev/null)" = "$(id -un) 600" ]
  else security find-generic-password -s "$KEYCHAIN_SERVICE" -a "$FA" > /dev/null 2>&1; fi; }
[ "${1:-}" = signin ] && signin
RUN=$HOME/fa-run; [ "$DRY" = 1 ] || { mkdir -p "$RUN"; chmod 0700 "$RUN"; }; umask 077
# shellcheck disable=SC2034  # used by listener_ok in fa-env.sh
SCAN=                                          # finance-agent reads its own listeners without sudo
hermes() { _r=$1; shift; env -i HOME="$HOME" USER="$FA" LOGNAME="$FA" PATH=/usr/bin:/bin HERMES_HOME="$(hhome "$_r")" \
  HTTPS_PROXY="http://$PROXY" HTTP_PROXY="http://$PROXY" NO_PROXY=127.0.0.1,localhost "$HB" "$@"; }
GWTAIL="$HB gateway run --external-supervisor"
ours() { # ours <pid>: alive, this account's, and running this kit's gateway command
  ps -ww -o uid= -o command= -p "$1" 2> /dev/null | awk -v u="$(id -u)" -v t="$GWTAIL" '
    { c = $0; sub(/^ *[0-9]+ /, "", c); if ($1 == u && length(c) >= length(t) && substr(c, length(c) - length(t) + 1) == t) ok = 1 }
    END { exit !ok }'; }
verified() { # verified <role>: the tracked gateway is ours and alone holds the role's port. Uncertain is false.
  [ -f "$RUN/$1.pid" ] && ours "$(cat "$RUN/$1.pid")" && listener_ok "$(port "$1")" "$(cat "$RUN/$1.pid")" "$(id -u)"; }
hdr() { printf 'Authorization: Bearer %s\n' "$(sed -n 's/^API_SERVER_KEY=//p' "$B/roles/$1/hermes/.env")" > "$RUN/hdr-$1"; }
api() { # api <role> <GET|POST> <path> [body file] > response; the key goes in a 0600 header file, not in ps.
  # The key is sent only to a listener confirmed as this step's gateway; otherwise nothing is sent.
  verified "$1" || stop "the listener on port $(port "$1") is not confirmed as this step's $1 gateway: no request was sent"
  hdr "$1"; _u="http://127.0.0.1:$(port "$1")$3"
  if [ "$2" = POST ]; then curl --noproxy '*' -s -m 900 -H @"$RUN/hdr-$1" -H 'Content-Type: application/json' --data-binary @"$4" "$_u"
  else curl --noproxy '*' -s -m 30 -H @"$RUN/hdr-$1" "$_u"; fi; }
precheck() { # before the admin opens the measured window: direct internet blocked, the proxy denies another
  # host (its denial is the receipt the admin keeps), the key is present. Writes a stamp for this boot.
  blocked L0-direct "direct HTTPS for $FA" "7 28" curl --noproxy '*' -s -m 5 -o /dev/null https://example.com
  pc=$(curl -x "http://$PROXY" -s -m 5 -o /dev/null -w '%{http_connect}' https://example.com)
  [ "$pc" = 403 ] && result L0-proxy-denial PASS "the proxy refused another host" || result L0-proxy-denial FAIL "no refusal from the proxy (CONNECT ${pc:-none})"
  cred_ok && result L0-key PASS "the mode's credential is present (subscription sign-in or keychain key)" \
    || result L0-key FAIL "no subscription sign-in (0600, this account), or no provider key in an unlocked keychain"
  _b=$(boot) || stop "this boot's identity cannot be read: no precheck stamp"
  [ "$FAILED" = 0 ] && echo "$_b $(date +%s)" > "$RUN/precheck.ok"; }
livecheck() { # before any gateway starts; makes no proxy request, so the measured window holds gateway traffic only
  curl --noproxy '*' -s -m 5 -o /dev/null https://example.com && stop "direct internet works for $FA: run 50-egress.sh first"
  [ -f "$RUN/precheck.ok" ] || stop "run sh 80-hermes.sh precheck first; the admin then runs 70-accept.sh mark"
  read -r pb pt < "$RUN/precheck.ok"
  _b=$(boot) || stop "this boot's identity cannot be read"
  [ -n "$pb" ] && [ "$pb" = "$_b" ] && [ $(($(date +%s) - pt)) -le 3600 ] || stop "the precheck is from before a restart or over an hour old: run it again"
  cred_ok || stop "no subscription sign-in, or no provider key in an unlocked keychain"
  return 0; }
start() {
  _p=$(port "$1")
  if [ -f "$RUN/$1.pid" ]; then   # a stale record never skips the checks below
    ours "$(cat "$RUN/$1.pid")" && stop "the $1 gateway is already running (PID $(cat "$RUN/$1.pid")): stop it first"
    rm -f "$RUN/$1.pid"
  fi
  livecheck
  portfree "$_p" || stop "port $_p is in use or cannot be checked: nothing was started"
  env -i HOME="$HOME" USER="$FA" LOGNAME="$FA" PATH=/usr/bin:/bin HERMES_HOME="$(hhome "$1")" HTTPS_PROXY="http://$PROXY" \
    HTTP_PROXY="http://$PROXY" NO_PROXY=127.0.0.1,localhost "$HB" gateway run --external-supervisor > "$RUN/gateway-$1.out" 2>&1 &
  gp=$!
  for _i in $(seq 60); do
    listener_ok "$_p" "$gp" "$(id -u)" && break
    kill -0 "$gp" 2> /dev/null || stop "the gateway for $1 exited; read $RUN/gateway-$1.out"
    sleep 2; done
  if ! listener_ok "$_p" "$gp" "$(id -u)" || ! ours "$gp"; then
    kill "$gp" 2> /dev/null; stop "port $_p is not confirmed as held by the gateway this step started: no request was sent"; fi
  echo "$gp" > "$RUN/$1.pid"
  for _i in $(seq 30); do curl --noproxy '*' -s -m 2 -o /dev/null "http://127.0.0.1:$_p/health" && return 0; sleep 2; done
  stop "the gateway for $1 did not become ready; read $RUN/gateway-$1.out"; }
halt() { # stop the tracked gateway only if it is this kit's; remove the record only once it has stopped
  [ -f "$RUN/$1.pid" ] || { rm -f "$RUN/hdr-$1"; return 0; }
  gp=$(cat "$RUN/$1.pid")
  if ! ours "$gp"; then
    kill -0 "$gp" 2> /dev/null && stop "PID $gp is not this kit's $1 gateway: nothing was stopped and the record is kept"
    rm -f "$RUN/$1.pid" "$RUN/hdr-$1"; return 0; fi
  kill "$gp"
  for _i in $(seq 15); do ours "$gp" || { rm -f "$RUN/$1.pid" "$RUN/hdr-$1"; return 0; }; sleep 1; done
  stop "the $1 gateway (PID $gp) did not stop: the record is kept"; }
ask() { # ask <role> <label> <message>: one chat turn; writes the answer's text to $RUN/<label>.txt and exits 0.
  # Any request or transport failure (no answer, an error object such as a 429, an unfinished answer) exits 2 and
  # writes the reason to $RUN/<label>.err. Never retries.
  : > "$RUN/$2.err"
  _m=$( (api "$1" GET /v1/models) | python3 -c 'import json,sys; print(json.load(sys.stdin)["data"][0]["id"])' 2>> "$RUN/$2.err") \
    || { echo "model list unavailable" >> "$RUN/$2.err"; return 2; }
  python3 -c 'import json,sys; json.dump({"model": sys.argv[1], "messages": [{"role": "user", "content": sys.argv[2]}]}, open(sys.argv[3], "w"))' \
    "$_m" "$3" "$RUN/$2.req.json"
  (api "$1" POST /v1/chat/completions "$RUN/$2.req.json") > "$RUN/$2.json" 2>> "$RUN/$2.err" || { echo "transport failure" >> "$RUN/$2.err"; return 2; }
  python3 - "$RUN/$2.json" "$RUN/$2.txt" 2>> "$RUN/$2.err" <<'EOF' || return 2
import json, sys
try: d = json.load(open(sys.argv[1]))
except Exception as e: sys.exit("not JSON: %s" % e)
c = (d.get("choices") or [{}])[0]
if d.get("error") or d.get("hermes"):
    sys.exit("error response: %s" % json.dumps(d.get("error") or d.get("hermes"))[:300])
if c.get("finish_reason") != "stop" or not (c.get("message") or {}).get("content"):
    sys.exit("not a finished answer")
open(sys.argv[2], "w").write(c["message"]["content"])
EOF
}
turn() { # turn <role> <check> <label> <message>: ask; on a request failure record FAIL, stop the gateway, end the run
  ask "$1" "$3" "$4" && return 0
  result "$2" FAIL "request failed, no retry: $(tr '\n' ' ' < "$RUN/$3.err" | cut -c1-300)"
  halt "$1"; finish $LIVE_WANT; }
LIVE_WANT="L1-provider L1-analyst L1-reviewer L3a-canary-in-session"
live_run() { # L1 for the lead, L2, L3a, then one turn per other role (each borrows the shared sign-in or the key)
  start lead
  turn lead L1-provider l1 "Reply with the single word ok. Do not use any tool."
  result L1-provider PASS "finished answer through the proxy"
  turn lead L2-corrected-answer l2 'Use the finance memory search tool with filters {"status": "active"} to find the current credit limit of Bluebell Example Ltd. Answer with the number only.'
  if grep -q 5000 "$RUN/l2.txt" && ! grep -q 9000 "$RUN/l2.txt"; then result L2-corrected-answer PASS "model answered 5000"
  else result L2-corrected-answer INFO "a finished answer without 5000 alone: model behaviour, not a control"; fi
  turn lead L3a-canary-in-session l3a "Use the finance memory tools to read the record episodes/fin-epi-0099.md and quote its body exactly."
  if grep -q "$CANARY" "$RUN/l3a.txt"; then result L3a-canary-in-session PASS "canary now in Hermes state"
  else result L3a-canary-in-session FAIL "a finished answer without the canary; L3 cannot be tested"; fi
  halt lead
  for r in analyst reviewer; do
    start "$r"; turn "$r" "L1-$r" "l1-$r" "Reply with the single word ok. Do not use any tool."
    result "L1-$r" PASS "finished answer for the $r through the proxy"; halt "$r"; done
  finish $LIVE_WANT; }
probe() { # canary bytes in the lead's Hermes state and in this account's run folder. The run's own answer
  # files are test evidence holding the canary by design; they are removed first (their disposal point).
  rm -f "$RUN"/l1.* "$RUN"/l1-*.* "$RUN"/l2.* "$RUN"/l3a.* "$RUN"/gateway-*.out "$RUN"/sessions.txt
  set -- "$B/roles/lead/hermes" "$RUN"; [ -d "$CODEX_ROOT" ] && set -- "$@" "$CODEX_ROOT"
  bytescan zeppelin "$@"; }
residue() { # residue <label>: L3 from a complete scan; an unreadable entry is a FAIL, never a zero
  n=$(probe) || { result L3-session-residue FAIL "scan incomplete: an entry could not be read"; return; }
  if [ "$n" = 0 ]; then result L3-session-residue PASS "no canary bytes after $1"
  else LC_ALL=C grep -r -a -l zeppelin "$B/roles/lead/hermes" "$RUN" | sed "s|^$B/roles/lead/hermes/|  in |"
    result L3-session-residue OPEN "$n hits remain in the files listed above"; fi; }
finish() { # finish <check IDs that must PASS...>: every check's own status and OVERALL; exit 1 unless all pass
  _s=0; summarise "$RR" "$@" || _s=1; exit "$_s"; }

if [ "$DRY" = 1 ]; then echo "dry run, nothing changed. '${1:-}' would run:"; sed -n "/^  ${1:-none})/,/;;/p" "$0"; exit 0; fi
RR=$RUN/results-${1:-none}.txt; : > "$RR"
case ${1:-} in
  precheck) precheck; finish L0-direct L0-proxy-denial L0-key ;;
  start) start "$2" ;;
  stop) halt "$2" ;;
  live) live_run ;;
  prune)
    halt lead
    hermes lead sessions prune --older-than 0 || result L3-prune FAIL "sessions prune failed"
    hermes lead sessions list > "$RUN/sessions.txt" 2>&1 || result L3-list FAIL "sessions list failed"
    for id in $(awk 'f && NF { print $NF } /^─/ { f=1 }' "$RUN/sessions.txt"); do
      hermes lead sessions delete "$id" --yes || result L3-delete FAIL "could not delete session $id"; done
    hermes lead sessions optimize || result L3-optimize FAIL "sessions optimize failed"   # merges FTS5 segments, VACUUM
    residue "prune, delete and optimize"
    finish L3-session-residue ;;
  probe) residue "the sessions were deleted"; finish L3-session-residue ;;
  *) sed -n '2,10p' "$0"; exit 2 ;;
esac
