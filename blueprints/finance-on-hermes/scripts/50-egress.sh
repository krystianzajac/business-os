#!/bin/sh
# 50-egress.sh: finance-agent may reach only loopback; its only way out is the allowlist proxy, which allows
# only the model provider's host on port 443. pf rules sit in their own anchor; /etc/pf.conf is not edited.
# usage: sh 50-egress.sh [--dry-run]          start (rerun after every restart of the Studio: pf rules and the
#        sh 50-egress.sh --off [--dry-run]    proxy do not survive a restart)
# Method: pf "user" rules plus a forward proxy. Not yet proven on this Mac; check C4 proves it or fails.
# Ownership: the anchor and the pf enable reference are written to the ledger before they change. Kit versions
# before 9 also created a pflog0 interface: an entry for it left open is still reported here, never destroyed. An anchor that already holds rules this run did not record stops the step untouched.
# The proxy is identified by the admin's user ID and its exact command line from the process table.
set -eu
K=$(cd "$(dirname "$0")" && pwd); . "$K/fa-env.sh"
need_admin
need_tools python3 pfctl ifconfig lsof nc
[ "$DRY" = 1 ] || ledger_need
E=$OPS/egress
rmproof                                          # load, reload and rollback all void the egress proof first

anchor_rules() { # the anchor's live rules; exit 1 if pfctl cannot be read (UNREADABLE is never "empty")
  $SUDO pfctl -a "$ANCHOR" -sr 2> /dev/null; }
undo_net() { # undo_net <kind> <target> <identity function> <remove command...>: only a confirmed object of this
  # run's whose live identity matches the ledger is removed; it is marked undone only once confirmed gone
  _k=$1; _t=$2; _f=$3; shift 3
  _st=$(state_of "$_k" "$_t"); _rc=0; _now=$($_f) || _rc=$?
  case $_rc in
    1) [ "$DRY" = 1 ] || mark_undone "$_k" "$_t"; echo "$_k $_t: confirmed absent"; return 0 ;;
    2) echo "$_k $_t: its state cannot be read; the entry stays open"; return 1 ;;
  esac
  if [ "$_st" = intent ]; then
    echo "$_k $_t: UNCERTAIN (the change was interrupted): left in place. Inspect it, then 90-teardown.sh --confirm $_k $_t or --release $_k $_t"; return 1; fi
  [ "$_now" = "$(recorded "$_k" "$_t")" ] || { echo "$_k $_t ($_now) does not match the ledger: left in place"; return 1; }
  run "$@"; [ "$DRY" = 1 ] && return 0
  _rc=0; $_f > /dev/null || _rc=$?
  [ "$_rc" = 1 ] && { mark_undone "$_k" "$_t"; echo "$_k $_t: removed"; return 0; }
  echo "$_k $_t: not confirmed gone; the entry stays open"; return 1; }
if [ "${1:-}" = --off ]; then
  open=0
  if [ -f "$E/proxy.cmd" ]; then stopproc "$ADMIN" "$(cat "$E/proxy.cmd")" "allowlist proxy"; run rm -f "$E/proxy.cmd"; fi
  if pending pf "$ANCHOR"; then undo_net pf "$ANCHOR" pfid $SUDO pfctl -a "$ANCHOR" -F all || open=1
  else echo "anchor $ANCHOR is not recorded as this run's: left untouched"; fi
  ens=$(awk '$2 == "pfenable" && !seen[$3]++ { print $3 }' "$LEDGER") || { echo "cannot read the ledger: pf references left as they are"; exit 1; }
  for e in $ens; do
    case $(state_of pfenable "$e") in
      done|confirm) tok=$(recorded pfenable "$e"); tok=${tok#tok=}
        if [ -z "$tok" ]; then [ "$DRY" = 1 ] || mark_undone pfenable "$e"; continue; fi     # confirmed by the operator
        run $SUDO pfctl -X "$tok"; [ "$DRY" = 1 ] && continue
        if refs=$($SUDO pfctl -s References 2> /dev/null); then
          if printf '%s\n' "$refs" | grep -qw "$tok"; then echo "pf reference $tok is still held: its entry stays open"; open=1
          else mark_undone pfenable "$e"; fi
        else echo "pf references cannot be read: the entry for $tok stays open"; open=1; fi ;;
      intent) echo "a pf enable was interrupted before its reference was recorded ($e): the operator reads 'sudo pfctl -s References', then runs 90-teardown.sh --confirm pfenable $e"; open=1 ;;
    esac
  done
  if pending iface pflog0; then _rc=0; ifid > /dev/null || _rc=$?
    if [ "$_rc" = 1 ]; then [ "$DRY" = 1 ] || mark_undone iface pflog0; echo "pflog0: confirmed absent"
    else open=1
      case $_rc:$(state_of iface pflog0) in
        0:done|0:confirm) echo "pflog0: LEFT IN PLACE. The ledger records it as created by this run, but the kit cannot prove it is the same interface now, nor that nothing else uses it." ;;
        2:*) echo "pflog0: LEFT IN PLACE. Its state cannot be read, so ownership is uncertain." ;;
        *) echo "pflog0: LEFT IN PLACE. Its creation was interrupted, so the kit does not know whether this run made it." ;;
      esac
      echo "  Remove it by hand only after confirming it is this run's and unused (START-HERE step h). Otherwise leave the entry open,"
      echo "  or record a decision to keep it: sh 90-teardown.sh --release iface pflog0"; fi; fi
  exit "$open"
fi

if [ "$DRY" = 1 ]; then inputs; else stage inputs; inputs --live; fi
portfree "${PROXY#*:}" || stop "port ${PROXY#*:} is already in use: nothing was started"
reloadable() { # a recorded anchor is reloaded only if its entry is confirmed and its live rules are empty
  # (after a restart) or still exactly the rules this run loaded
  [ "$(state_of pf "$ANCHOR")" = intent ] && stop "the anchor's ledger entry is uncertain (interrupted): reconcile it first with 90-teardown.sh --confirm or --release"
  _rc=0; _now=$(pfid) || _rc=$?
  case $_rc in
    0) [ "$_now" = "$(recorded pf "$ANCHOR")" ] || stop "anchor $ANCHOR no longer holds the rules this run loaded: left untouched"; echo "anchor $ANCHOR matches the ledger: reloading it" ;;
    1) echo "anchor $ANCHOR is recorded and now empty (for example after a restart): reloading it" ;;
    *) stop "cannot read anchor $ANCHOR: nothing was changed" ;;
  esac; }
if pending pf "$ANCHOR"; then privcheck "the recorded anchor still matches the ledger" reloadable
else
  live=$(privcheck "anchor $ANCHOR is empty" anchor_rules) || stop "cannot read anchor $ANCHOR: nothing was changed"
  case $live in ""|"NOT CHECKED"*) [ -z "$live" ] || echo "$live";; *) stop "anchor $ANCHOR already holds rules this run did not create: left untouched";; esac
fi

rules() { printf '%s\n' \
  "# finance-agent only: loopback passes; everything else it sends by TCP or UDP is dropped and counted (label)." \
  "pass out quick on lo0 proto { tcp udp } all user $FA" \
  "block drop out quick proto { tcp udp } all user $FA label \"$FA_RULE\""; }
if [ "$DRY" = 1 ]; then rules; else rules > "$E/pf.anchor"; fi
intent pf "$ANCHOR"
run $SUDO pfctl -a "$ANCHOR" -f "$E/pf.anchor" || stop "pfctl could not load the anchor (the ledger keeps the intent)"
if [ "$DRY" = 0 ]; then pid_=$(pfid) || stop "the loaded anchor cannot be read back (the ledger keeps the intent)"; mark_done pf "$ANCHOR" "$pid_"; fi
EN=e$(date -u +%Y%m%dT%H%M%SZ)
intent pfenable "$EN"
if [ "$DRY" = 0 ]; then
  tok=$($SUDO pfctl -E 2>&1 | sed -n 's/^Token : //p')
  [ -n "$tok" ] || stop "pfctl -E returned no token (the ledger keeps the intent)"
  mark_done pfenable "$EN" "tok=$tok"
else echo "+ $SUDO pfctl -E (records the returned reference in the ledger)"; fi

# The proxy: started as the admin, then identified by its exact command line, never by a PID file.
# The allowlist is the mode's: subscription allows exactly auth.openai.com and chatgpt.com, api_key exactly the
# provider host (see inputs.py).
set --; for h in $ALLOW_HOSTS; do set -- "$@" --allow "$h:443"; done
if [ "$DRY" = 1 ]; then echo "+ nohup python3 $K/allowproxy.py --listen $PROXY $* --log $E/proxy.log"; exit 0; fi
nohup python3 "$K/allowproxy.py" --listen "$PROXY" "$@" --log "$E/proxy.log" > "$E/proxy.out" 2>&1 &
pp=$!
sleep 1
ps -ww -o command= -p "$pp" > "$E/proxy.cmd" || stop "the proxy exited at once; read $E/proxy.out"
listener_ok "${PROXY#*:}" "$pp" "$(id -u)" && result E0-proxy PASS "this run's proxy owns $PROXY" \
  || result E0-proxy FAIL "the listener on $PROXY is not confirmed as this run's proxy"
# The native parser prints one rule per protocol: both labelled block rules must be loaded, each for the Finance
# account (the parser prints the user as "user = <uid>"; the uid is the one the ledger recorded at step 10)
if r=$(anchor_rules); then
  _n=$(printf '%s\n' "$r" | fa_awk '{ p = farule($0); if (p != "") s[p] = 1 } END { print s["tcp"] + s["udp"] }')
  [ "$_n" = 2 ] && result E0-pf-loaded PASS "the TCP and UDP $FA_RULE block rules are loaded" || result E0-pf-loaded FAIL "the TCP and UDP $FA_RULE block rules are not both loaded"
else result E0-pf-loaded NOT-CHECKED "UNREADABLE: pfctl could not be read"; fi
step_end
