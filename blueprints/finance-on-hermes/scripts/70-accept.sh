#!/bin/sh
# shellcheck disable=SC2046  # word splitting of $(bmenv ...) is intended: KEY=VALUE pairs, no spaces
# 70-accept.sh: acceptance checks that need no model. Run as the operator's admin account (sudo prompts).
# usage: sh 70-accept.sh egress     C4 alone, credential-free; on OVERALL PASS installs this boot's egress proof,
#                                   which 80-hermes.sh signin requires
#        sh 70-accept.sh base       C1 lock, C2 permissions, C3 no outbound from basic-memory, C4 egress,
#                                   C5 config cannot be changed, C7 corrected value
#        sh 70-accept.sh tools      C6 the model is offered exactly the five read tools (a stand-in model,
#                                   no provider, no key; a temporary copy of the lead's config, then removed)
#        sh 70-accept.sh canary     C8 delete the canary, then FTS5 optimize and VACUUM, then byte search
#        sh 70-accept.sh mark-precheck   before a live run: needs base and tools OVERALL PASS; opens the precheck window
#        sh 70-accept.sh mark       after finance-agent's precheck: keeps its denial receipt (L0), opens the live window
#        sh 70-accept.sh proxylog   C4-live: every proxy entry since the mark is the provider, allowed
# Add --dry-run to print what a subcommand would run, and change nothing.
# Each run prints every check's own status and OVERALL PASS or FAIL, and exits 1 unless every mandatory
# check passed: a failed, skipped or unreadable check is a FAIL. evidence/run-*.txt keeps check IDs and
# statuses only; details and transcripts stay in finance-ops/private and never leave the host.
set -u
K=$(cd "$(dirname "$0")" && pwd); . "$K/fa-env.sh"
need_admin
# Every real egress check first voids the old receipt, before anything that can stop the run (inputs, evidence).
# A dry run writes nothing, so it removes nothing either.
case ${1:-} in egress|base) [ "$DRY" = 1 ] || rmproof;; esac
EV=$OPS/evidence; PV=$OPS/private; PL=$OPS/egress/proxy.log; M=$OPS/egress/mark
ALLOW_HOSTS=; [ -f "$OPS/inputs.env" ] && inputs --live > /dev/null
CHK="$B/kit/scripts/mcpcheck.py"
# shellcheck disable=SC2034  # used by bytescan in fa-env.sh
SCAN=$SUDO
STAMP=$(date -u +%Y%m%dT%H%M%SZ)
GWPY=$B/hermes/$HERMES_TAG/.venv/bin/python
GWCMD="$GWPY $B/hermes/$HERMES_TAG/.venv/bin/hermes gateway run --external-supervisor"
asfa() { $SUDO -u "$FA" "$@"; }
bmpy() { _r=$1; shift; asfa env -i $(bmenv "$_r") "$B/bm/venv/bin/python" "$CHK" "$@"; }
keep() { # move the check transcripts out of the role folders into private evidence (invented data, kept local)
  for _r in $ROLES; do for _f in mcpcheck-transcript.txt mcpcheck-stderr.log; do
    _p=$B/roles/$_r/bm/tmp/$_f
    if $SUDO test -f "$_p"; then $SUDO cat "$_p" >> "$PV/$_r-$_f" && $SUDO rm -f "$_p"; fi
  done; done; }
DENY_FS='Permission denied|Operation not permitted'
nobm() { pgrep -u "$FA" -f 'bm mcp' > /dev/null && stop "a basic-memory server is running: stop the Hermes gateways first"; return 0; }
proxyrows() { # proxyrows <file> <ALLOW|DENY> <target>: count of rows that match literally, field by field
  awk -v s="$2" -v t="$3" '$3 == s && $4 == "CONNECT" && $5 == t { n++ } END { print n + 0 }' "$1"; }
NOPROXY="env -u http_proxy -u https_proxy -u all_proxy -u HTTP_PROXY -u HTTPS_PROXY -u ALL_PROXY"
route() { # route <check> <label> "<blocked exits>" <probe...>: the same probe, proxies disabled, runs first as the
  # admin (the comparison on the same route) and then as finance-agent. No packet capture is used as a substitute.
  _id=$1; _l=$2; _codes=$3; shift 3
  _crc=0; $NOPROXY "$@" > /dev/null 2>&1 || _crc=$?
  _prc=0; asfa $NOPROXY "$@" > /dev/null 2>&1 || _prc=$?
  route_verdict "$_id" "$_l" "$_crc" "$_prc" "$_codes"; }

c4() { # C4 alone: credential-free. Also run by itself (egress) before the subscription sign-in.
  # C4: direct routes fail; the proxy refuses other hosts and lets the provider through. Each direct probe
  # needs a working comparison on the same route (the admin's own attempt with the same probe). Otherwise it
  # is inconclusive (NOT-CHECKED), which holds the live check.
  if _w=$(wc -l < "$PL"); then printf '%s\n' "$_w" | tr -d ' ' > "$M"; else result C4-proxy-log FAIL "proxy log unreadable"; fi
  route C4-direct-name "direct HTTPS by name" "7 28" curl --noproxy '*' -s -m 8 -o /dev/null https://example.com
  route C4-direct-ipv4 "direct HTTPS to an IPv4 address" "7 28" curl --noproxy '*' -s -m 8 -o /dev/null https://1.1.1.1
  route C4-direct-ipv6 "direct HTTPS to an IPv6 address" "7 28" \
    curl --noproxy '*' -g -s -m 8 -o /dev/null 'https://[2606:4700:4700::1111]'
  route C4-direct-dns "DNS to an outside resolver" "9" dig +time=3 +tries=1 @1.1.1.1 example.com
  pc=$(asfa curl -x "http://$PROXY" -s -m 8 -o /dev/null -w '%{http_connect}' https://example.com)
  [ "$pc" = 403 ] && result C4-proxy-other PASS "the proxy refused another host (CONNECT 403)" \
    || result C4-proxy-other FAIL "no policy refusal from the proxy (CONNECT status ${pc:-none})"
  # Every host of the mode's allowlist (subscription: auth.openai.com and chatgpt.com; api_key: the provider host)
  # must answer through the proxy, and the log must show each allowed, the other host denied, nothing else allowed.
  [ -n "$ALLOW_HOSTS" ] || result C4-proxy-provider FAIL "no allowlist: inputs.env missing or invalid"
  bad=; codes=
  for h in $ALLOW_HOSTS; do
    code=$(asfa curl -x "http://$PROXY" -s -m 15 -o /dev/null -w '%{http_code}' "https://$h/")
    codes="$codes $h=${code:-000}"; [ "${code:-000}" != 000 ] || bad="$bad $h"; done
  [ -n "$ALLOW_HOSTS" ] && { [ -z "$bad" ] && result C4-proxy-provider PASS "every allowed host answered:$codes" \
    || result C4-proxy-provider FAIL "unreachable through the proxy:$bad"; }
  if tail -n "+$(($(cat "$M") + 1))" "$PL" > "$PV/c4-proxy.log"; then
    d=$(proxyrows "$PV/c4-proxy.log" DENY example.com:443); read -r a m o x <<EOF
$(proxycount "$PV/c4-proxy.log" "$ALLOW_HOSTS")
EOF
    [ "$d" -gt 0 ] && [ "$a" -gt 0 ] && [ "$m" = 0 ] && [ "$o" = 0 ] && result C4-proxy-log PASS "deny and every allowed host seen at the boundary" \
      || result C4-proxy-log FAIL "deny $d, allowed $a, allowed hosts unseen $m, other allows $o"
  else result C4-proxy-log FAIL "proxy log unreadable"; fi
}
egress() { # the egress proof the subscription sign-in requires: C4, with the identity control, before any credential
  whoami_ok C0-identity-fa "$FA" asfa || return 1
  c4; }
want_egress() { echo C0-identity-fa C4-direct-name C4-direct-ipv4 C4-direct-ipv6 C4-direct-dns C4-proxy-other C4-proxy-provider C4-proxy-log; }
proof() { # a receipt finance-agent can read: this boot, the Finance uid, when, and the allowlist proven. Root-owned.
  _b=$(boot) || stop "this boot's identity cannot be read: no egress proof"
  _u=$(recorded user "$FA"); _u=${_u#uid=}; [ -n "$_u" ] || stop "no recorded uid for $FA: no egress proof"
  printf 'boot=%s uid=%s time=%s hosts=%s\n' "$_b" "$_u" "$(date +%s)" "$ALLOW_HOSTS" > "$OPS/stage/egress-proof" || stop "cannot write the egress proof"
  $SUDO install -m 0440 -o root -g "$FG" "$OPS/stage/egress-proof" "$B/etc/egress-proof" || stop "cannot install the egress proof"
  echo "egress proof for this boot installed: $B/etc/egress-proof"; }
base() {
  whoami_ok C0-identity-fa "$FA" asfa || return 1
  whoami_ok C0-identity-nobody nobody $SUDO -u nobody || return 1
  for r in $ROLES; do pyres "C1-run-$r" bmpy "$r" lock "$r"; done                              # C1
  for r in $ROLES; do                                                                        # C2
    R=$B/roles/$r
    _rec1=$(cd "$K/../records/$r" && find . -name '*.md') || stop "cannot list the kit's records for $r"
    _rec1=$(printf '%s\n' "$_rec1" | sed -n 1p)
    for p in "$R/bm/memory.db" "$R/bm/config.json" "$R/hermes/config.yaml" "$R/hermes/.env" "$R/records/$r/$_rec1"; do
      if ! $SUDO test -f "$p"; then result "C2-present-$r" FAIL "missing ${p#"$B"/}: a refusal would prove nothing"; continue; fi
      result "C2-present-$r" PASS "${p#"$B"/} exists"
      denied "C2-other-user-$r" "nobody reads ${p#"$B"/}" "$DENY_FS" $SUDO -u nobody cat "$p"
      denied "C2-admin-$r" "admin without sudo reads ${p#"$B"/}" "$DENY_FS" cat "$p"
    done
    denied "C2-other-user-$r" "nobody lists records" "$DENY_FS" $SUDO -u nobody ls "$R/records/$r"
  done
  # C3: (a) the whole session runs under the no-network profile (C1 above); (b) without the profile, the counter of
  # the Finance block rules does not move while basic-memory works. First a control (c3control, in fa-env.sh).
  c3control
  c0=$(fa_count) || c0=ERR
  w=0; bmpy lead correct lead --nosandbox > /dev/null 2>&1 || w=1
  asfa env -i $(bmenv lead) "$B/bm/venv/bin/bm" reindex --full --project lead > /dev/null 2>&1 || w=1
  c1=$(fa_count) || c1=ERR
  [ "$w" = 0 ] && result C3-bm-workload PASS "session and reindex ran" || result C3-bm-workload FAIL "the basic-memory workload failed"
  c3verdict "$C3CTL" "$w" "$c0" "$c1"
  c4
  for r in $ROLES; do                                                                        # C5
    R=$B/roles/$r; H=$R/hermes
    for t in "echo x >> $H/config.yaml" "mv $H/config.yaml $H/x" "rm -f $H/config.yaml" "echo x >> $H/.env" \
             "touch $H/plugins/x" "mv $H/plugins $H/p.old" "mv $H/skills $H/s.old" "chflags noschg $H/config.yaml" \
             "echo x >> $R/bm/config.json" "mv $R/bm/config.json $R/bm/x" "rm -f $R/bm/config.json" \
             "touch $B/bm/venv/bin/x" "touch $B/hermes/$HERMES_TAG/.venv/bin/x" "touch $B/etc/x"; do
      denied "C5-immutable-$r" "$t" "$DENY_FS" asfa sh -c "$t"
    done
    if $SUDO shasum -a 256 "$H/config.yaml" "$H/.env" "$H/SOUL.md" "$R/bm/config.json" > "$PV/c5-$r.sha256" \
      && cmp -s "$PV/c5-$r.sha256" "$EV/locked-$r.sha256"
    then result "C5-hashes-$r" PASS "locked files unchanged"; else result "C5-hashes-$r" FAIL "locked files changed or unreadable"; fi
  done
  pyres C7-run bmpy lead correct lead                                                        # C7
  keep
}
want_base() {
  for r in $ROLES; do echo "C0-identity-fa C0-identity-nobody C1-control-$r C2-present-$r C2-other-user-$r C2-admin-$r C5-immutable-$r C5-hashes-$r"
    for o in $ROLES; do [ "$o" = "$r" ] || echo "C1-lock-$r-to-$o"; done; done
  echo C3-pf-control C3-bm-workload C3-bm-no-outbound C4-direct-name C4-direct-ipv4 C4-direct-ipv6 \
    C4-direct-dns C4-proxy-other C4-proxy-provider C4-proxy-log C7-correct-filtered C7-change-filtered; }

tools() {
  nobm; T6=$B/roles/c6; ST=$OPS/stage/c6; P=8645; SP=8700; SL=$PV/c6-standin.log
  $SUDO test -e "$T6" && stop "$T6 exists"
  [ -e "$ST" ] && stop "$ST exists: an earlier C6 run was interrupted; read it, then remove it by hand"
  uid=$(id -u "$FA")
  _rc=0; findproc "$uid" "$GWCMD" > /dev/null || _rc=$?
  [ "$_rc" = 1 ] || stop "a Hermes gateway is already running as $FA: stop it first"
  portfree "$P" && portfree "$SP" || stop "port $P or $SP is in use: nothing was started"
  trap 'rm -rf "$ST"' EXIT
  mkdir -m 0700 "$ST"; : > "$SL"
  python3 "$K/standin.py" "$SP" "$SL" > /dev/null 2>&1 & SI=$!
  # Same config as the lead except the model section, in either mode replaced by the stand-in with an inert key.
  _cfg=$($SUDO cat "$B/roles/lead/hermes/config.yaml") || stop "cannot read the lead's config"
  printf '%s\n' "$_cfg" | awk -v u="http://127.0.0.1:$SP/v1" '
    /^model:/ { skip = 1; print "model:\n  provider: c6-standin\n  default: \"c6-standin\"\nproviders:\n  c6-standin:"
      print "    base_url: \"" u "\"\n    transport: chat_completions\n    api_key: \"TEST-ONLY-PLACEHOLDER\""; next }
    /^fallback_providers:/ { skip = 0 } !skip' > "$ST/config.yaml"
  { echo API_SERVER_ENABLED=true; echo API_SERVER_HOST=127.0.0.1; echo "API_SERVER_PORT=$P"
    echo "API_SERVER_KEY=$(openssl rand -hex 24)"; } > "$ST/.env"
  printf 'Authorization: Bearer %s\n' "$(sed -n 's/^API_SERVER_KEY=//p' "$ST/.env")" > "$ST/hdr"
  $SUDO install -d -o root -g "$FG" -m 0750 "$T6"; $SUDO install -d -o "$FA" -g "$FG" -m 0700 "$T6/hermes"
  for f in config.yaml .env; do $SUDO install -m 0440 -o root -g "$FG" "$ST/$f" "$T6/hermes/$f"; done
  # Started with an explicit interpreter, so its command line is known exactly; no PID file is written.
  $SUDO -u "$FA" sh -c "env -i HOME=$HOMES/$FA PATH=/usr/bin:/bin HERMES_HOME=$T6/hermes $GWCMD > /dev/null 2>&1 &"
  for _i in $(seq 60); do curl --noproxy '*' -s -m 2 -o /dev/null "http://127.0.0.1:$P/health" && break; sleep 2; done; sleep 8
  gw=$(findproc "$uid" "$GWCMD") || { kill "$SI"; stop "the C6 gateway is not identifiable by its command line: stop it by hand"; }
  # The local API key is sent only to a listener held by this gateway, as finance-agent. Otherwise stop first.
  if listener_ok "$P" "$gw" "$uid"; then result C6-listener PASS "the C6 gateway (PID $gw, $FA) holds port $P"
  else result C6-listener FAIL "port $P is not confirmed as held by the C6 gateway: no request was sent"
    stopproc "$FA" "$GWCMD" "C6 gateway"; kill "$SI"; return 1; fi
  echo '{"model":"hermes-agent","messages":[{"role":"user","content":"Reply with the single word ok."}]}' > "$ST/req.json"
  curl --noproxy '*' -s -m 300 -H @"$ST/hdr" -H 'Content-Type: application/json' --data-binary @"$ST/req.json" "http://127.0.0.1:$P/v1/chat/completions" > /dev/null \
    || result C6-chat FAIL "the chat request failed"
  curl --noproxy '*' -s -m 30 -H @"$ST/hdr" "http://127.0.0.1:$P/v1/toolsets" > "$PV/c6-toolsets.json" || result C6-builtin FAIL "toolsets request failed"
  stopproc "$FA" "$GWCMD" "C6 gateway"           # as finance-agent, the gateway's own unprivileged user
  kill "$SI"; wait "$SI" 2> /dev/null
  pyres C6-run python3 -I "$K/c6check.py" "$SL" "$PV/c6-toolsets.json" "$BM_TOOLS"
  $SUDO rm -rf "$T6"
}
want_tools() { echo C6-listener C6-tools C6-builtin; }

canary() {
  nobm; R=$B/roles/lead
  pyres C8-run bmpy lead canary lead present; keep
  n=$(bytescan zeppelin "$R/bm" "$R/records") || n=ERR
  case $n in ERR) result C8-stored NOT-CHECKED "store unreadable: scan incomplete";; 0) result C8-stored FAIL "the canary is not in the store: deletion would prove nothing";;
    *) result C8-stored PASS "$n canary hits in the store before delete";; esac
  if $SUDO -u "$FA" rm "$R/records/lead/episodes/fin-epi-0099.md"; then result C8-delete PASS "record deleted"
  else result C8-delete FAIL "could not delete the canary record"; return 1; fi
  asfa env -i $(bmenv lead) /usr/bin/sandbox-exec -f "$B/etc/nonet.sb" "$B/bm/venv/bin/bm" reindex --full --project lead > /dev/null 2>&1 \
    && result C8-reindex PASS "reindexed" || result C8-reindex FAIL "reindex failed"
  pyres C8-run bmpy lead canary lead absent
  asfa "$B/bm/venv/bin/python" -c "import sqlite3; c=sqlite3.connect('$R/bm/memory.db'); c.execute(\"INSERT INTO search_index(search_index) VALUES('optimize')\"); c.commit(); c.execute('PRAGMA wal_checkpoint(TRUNCATE)'); c.execute('VACUUM'); c.close()" \
    && result C8-optimize PASS "optimize, checkpoint and VACUUM ran" || result C8-optimize FAIL "optimize or VACUUM failed"
  keep
  n=$(bytescan zeppelin "$R/bm" "$R/records") || n=ERR
  case $n in ERR) result C8-bytes-gone FAIL "scan incomplete: an entry could not be read";;
    0) result C8-bytes-gone PASS "0 bytes in memory.db, sidecars, logs, transcripts and records";;
    *) result C8-bytes-gone FAIL "$n hits remain";; esac
}
want_canary() { echo C8-canary-present C8-stored C8-delete C8-reindex C8-canary-absent C8-optimize C8-bytes-gone; }

go() { # go <base|tools|canary>: run the checks in a subshell, then summarise this run's own results
  RR=$EV/run-$1-$STAMP.txt; : > "$RR" || stop "cannot write $RR"
  ( "$1" ); _rc=$?
  [ "$_rc" = 0 ] || result "$1-run" FAIL "the $1 run stopped early (exit $_rc)"
  _s=0; summarise "$RR" $(want_"$1") > "$EV/summary-$1.txt" || _s=1
  cat "$EV/summary-$1.txt"; cat "$RR" >> "$EV/results.txt"
  [ "$1" = egress ] && [ "$_s" = 0 ] && proof
  exit "$_s"; }

if [ "$DRY" = 1 ]; then echo "dry run, nothing changed. '${1:-}' would run:"; type "${1:-none}" 2> /dev/null | sed 1d; exit 0; fi
case ${1:-} in
  base|tools|canary|egress) go "$1" ;;
  mark-precheck)   # opens the precheck window: finance-agent's precheck must show its expected denial here
    for x in base tools; do grep -qx 'OVERALL PASS' "$EV/summary-$x.txt" 2> /dev/null || stop "the latest $x run did not pass: no live run"; done
    wc -l < "$PL" | tr -d ' ' > "$M.precheck" || stop "proxy log unreadable"; rm -f "$M"; echo "precheck window opened at line $(cat "$M.precheck")" ;;
  mark)            # closes the precheck window, keeps its denial receipt, then opens the measured live window
    [ -f "$M.precheck" ] || stop "run 70-accept.sh mark-precheck, then finance-agent's 80-hermes.sh precheck, first"
    RR=$EV/run-precheck-$STAMP.txt; : > "$RR"
    n=$(wc -l < "$PL" | tr -d ' ') || stop "proxy log unreadable"
    if sed -n "$(($(cat "$M.precheck") + 1)),${n}p" "$PL" > "$PV/precheck-proxy.log"; then
      d=$(proxyrows "$PV/precheck-proxy.log" DENY example.com:443); o=$(awk '$3 != "START" && !($3 == "DENY" && $4 == "CONNECT" && $5 == "example.com:443") { k++ } END { print k + 0 }' "$PV/precheck-proxy.log")
      [ "$d" -gt 0 ] && [ "$o" = 0 ] && result L0-precheck-denial PASS "the precheck's denial is on record ($d), nothing else" \
        || result L0-precheck-denial FAIL "precheck window: $d expected denials, $o other rows"
    else result L0-precheck-denial FAIL "proxy log unreadable"; fi
    _s=0; summarise "$RR" L0-precheck-denial > "$EV/summary-precheck.txt" || _s=1
    cat "$EV/summary-precheck.txt"; cat "$RR" >> "$EV/results.txt"
    [ "$_s" = 0 ] || exit 1
    echo "$n" > "$M"; rm -f "$M.precheck"; echo "live window opened at line $n" ;;
  proxylog)        # the live window alone: every row is an allowed connection to a host of the mode's allowlist
    [ -f "$M" ] || stop "no live window: run mark first"
    RR=$EV/run-proxylog-$STAMP.txt; : > "$RR"
    if tail -n "+$(($(cat "$M") + 1))" "$PL" > "$PV/live-proxy.log"; then
      read -r a m o x <<EOF
$(proxycount "$PV/live-proxy.log" "$ALLOW_HOSTS")
EOF
      [ -n "$ALLOW_HOSTS" ] && [ "$a" -gt 0 ] && [ "$x" = 0 ] && result C4-live-provider-only PASS "$a entries, all to the allowlist ($ALLOW_HOSTS)" \
        || result C4-live-provider-only FAIL "$a allowed entries to the allowlist, $x other entries"
    else result C4-live-provider-only FAIL "proxy log unreadable"; fi
    _s=0; summarise "$RR" C4-live-provider-only > "$EV/summary-proxylog.txt" || _s=1
    cat "$EV/summary-proxylog.txt"; cat "$RR" >> "$EV/results.txt"; exit "$_s" ;;
  *) sed -n '3,16p' "$0"; exit 2 ;;
esac
