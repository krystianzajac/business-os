#!/bin/sh
# 90-teardown.sh: roll back to nothing. Acts ONLY on what the ledger (~/.finance-kit/ledger) records as this
# run's, and only after checking each object's identity (folder inode, account uid, group gid) against the
# value recorded when it was made. An entry is marked "undone" only after the object is confirmed gone, so a
# failed removal leaves the ledger open for a retry. "notours" entries (creation failed) are never touched.
# An "intent" with no outcome is uncertain: it is reported and kept until the operator inspects the object.
# usage: sh 90-teardown.sh [--dry-run]                  stop, unlock, remove software, roles, pf, user and group
#        sh 90-teardown.sh --purge-ops [--dry-run]      afterwards, once the report back is copied: remove
#                                                       finance-ops; close the ledger only if nothing is outstanding
#        sh 90-teardown.sh --confirm <kind> <target>    operator: an uncertain object IS this run's; remove it next run
#        sh 90-teardown.sh --release <kind> <target>    operator: keep an outstanding object; the kit will not touch it
# Read this file before running it. It deletes /opt/bos/finance-agent and the finance-agent account with its
# home folder and keychain (sysadminctl -deleteUser removes the home folder). Revoke the provider key at the
# provider as well: deleting the keychain does not revoke it.
set -u
K=$(cd "$(dirname "$0")" && pwd); . "$K/fa-env.sh"
need_admin
ledger_need
echo "ledger entries:"; sed 's/^/  /' "$LEDGER"

identity() { # identity <kind> <target>: the object's identity now, in the ledger's form.
  # Exit 0 present (prints it), 1 confirmed absent, 2 the lookup failed: a failed lookup is never absence.
  case $1 in
    dir) if [ -d "$(dirname "$2")" ] && [ -x "$(dirname "$2")" ]; then [ -e "$2" ] || [ -L "$2" ] || return 1
         elif absent "$2"; then return 1; fi
         dirid "$2" || return 2 ;;
    user) _v=$(dsid Users "$2" UniqueID) || return $?; echo "uid=$_v" ;;
    group) _v=$(dsid Groups "$2" PrimaryGroupID) || return $?; echo "gid=$_v" ;;
    pf) pfid ;;
    iface) ifid ;;
    *) return 2 ;;
  esac; }
case ${1:-} in --confirm|--release)
  [ $# -ge 3 ] || stop "usage: $1 <kind> <target>"
  pending "$2" "$3" || stop "$2 $3 is not outstanding in the ledger"
  if [ "$1" = --release ]; then ledger_add released "$2" "$3"; echo "released: the kit will not touch $2 $3"; exit 0; fi
  [ "$(state_of "$2" "$3")" = intent ] || stop "$2 $3 is not an uncertain (intent only) entry"
  case $2 in dir|user|group|pf|iface) _rc=0; now=$(identity "$2" "$3") || _rc=$?
      case $_rc in 0) ledger_add confirm "$2" "$3" "$now"; echo "confirmed: $2 $3 ($now) will be removed by the next teardown" ;;
        1) mark_undone "$2" "$3"; echo "$2 $3 is confirmed absent: marked undone" ;;
        *) stop "the state of $2 $3 cannot be read: nothing was recorded" ;; esac ;;
    *) ledger_add confirm "$2" "$3"; echo "confirmed: $2 $3 is resolved" ;;
  esac
  exit 0 ;;
esac

undo() { # undo <kind> <target> <remove command...>: identity check, removal, confirmation, then undone
  _k=$1; _t=$2; shift 2
  _st=$(state_of "$_k" "$_t"); _rc=0; _now=$(identity "$_k" "$_t") || _rc=$?
  case $_rc in
    1) mark_undone "$_k" "$_t"; echo "$_k $_t: confirmed absent"; return 0 ;;
    2) echo "$_k $_t: the lookup failed; the entry stays open for a retry"; return 1 ;;
  esac
  if [ "$_st" = intent ]; then
    echo "$_k $_t: UNCERTAIN (creation was interrupted). Inspect it, then: sh 90-teardown.sh --confirm $_k $_t (remove) or --release $_k $_t (keep)"; return 1; fi
  if [ "$_now" != "$(recorded "$_k" "$_t")" ]; then echo "$_k $_t ($_now) does not match the ledger: left in place for the operator"; return 1; fi
  run "$@"
  [ "$DRY" = 1 ] && return 0
  _rc=0; identity "$_k" "$_t" > /dev/null || _rc=$?
  case $_rc in
    1) mark_undone "$_k" "$_t"; echo "$_k $_t: removed"; return 0 ;;
    2) echo "$_k $_t: removal not confirmed (lookup failed); the entry stays open for a retry"; return 1 ;;
  esac
  echo "$_k $_t: removal failed; the ledger entry stays open for a retry"; return 1; }

case " $* " in *" --purge-ops "*)
  # Every obligation other than the two purge folders must be settled before any evidence is deleted.
  left=$(outstanding "$OPS" "$BOS") || stop "cannot read the ledger: nothing in $OPS was deleted"
  if [ -n "$left" ]; then echo "outstanding:"; printf '%s\n' "$left" | sed 's/^/  /'
    stop "entries are outstanding: nothing in $OPS was deleted. Retry the teardown or reconcile them first"; fi
  absent "$B" || stop "$B still exists: run the teardown first"
  if pending dir "$OPS"; then undo dir "$OPS" $SUDO rm -rf "$OPS"; fi
  if pending dir "$BOS"; then undo dir "$BOS" $SUDO rmdir "$BOS" || echo "$BOS is not empty or not this run's: left in place"; fi
  [ "$DRY" = 1 ] && exit 0
  absent "$OPS" && result T6-ops PASS "removed" || result T6-ops FAIL "$OPS remains"
  left=$(outstanding) || { result T7-ledger NOT-CHECKED "cannot read the ledger: it stays open"; step_end; }
  if [ -z "$left" ]; then
    closed=$LEDGER.closed-$(date -u +%Y%m%dT%H%M%SZ)
    if mv "$LEDGER" "$closed" && [ -f "$closed" ] && [ ! -e "$LEDGER" ]; then result T7-ledger PASS "nothing outstanding; ledger closed and kept at $closed"
    else result T7-ledger FAIL "the ledger could not be renamed: it stays open"; fi
  else echo "outstanding:"; printf '%s\n' "$left" | sed 's/^/  /'; result T7-ledger OPEN "entries outstanding: the ledger stays open"; fi
  step_end ;;
esac

rmproof                                          # the egress proof is void from here on
if pending user "$FA" && [ "$(state_of user "$FA")" != intent ] && uid_now=$(identity user "$FA") && [ "$uid_now" = "$(recorded user "$FA")" ]; then
  run $SUDO pkill -u "$FA" || true; fi                                       # its gateways, servers, sessions
if pending pf "$ANCHOR" || pending iface pflog0 || [ -f "$OPS/egress/proxy.cmd" ] || grep -q ' pfenable ' "$LEDGER"; then
  # shellcheck disable=SC2046  # an empty word when not a dry run
  run sh "$K/50-egress.sh" --off $( [ "$DRY" = 1 ] && echo --dry-run ) || echo "egress rollback left entries open"; fi
if pending dir "$B"; then undo dir "$B" sh -c "$SUDO chflags -R noschg '$B' && $SUDO rm -rf '$B'"; fi
if pending user "$FA"; then undo user "$FA" $SUDO sysadminctl -deleteUser "$FA"; fi
if pending group "$FG"; then undo group "$FG" $SUDO dseditgroup -o delete "$FG"; fi
[ "$DRY" = 1 ] && exit 0

# Checks: each needs a successful observation; an unreadable state is NOT-CHECKED, never PASS
look() { # look <check> <kind> <target>: PASS only on confirmed absence
  _rc=0; identity "$2" "$3" > /dev/null || _rc=$?
  case $_rc in 1) result "$1" PASS "confirmed absent";; 0) result "$1" FAIL "$3 still exists";; *) result "$1" NOT-CHECKED "UNREADABLE: the lookup failed";; esac; }
look T1-user user "$FA"
absent "$HOMES/$FA" && result T1-home PASS "removed" || result T1-home FAIL "$HOMES/$FA remains"
look T2-group group "$FG"
absent "$B" && result T3-files PASS "removed" || result T3-files FAIL "$B still exists"
if r=$($SUDO pfctl -a "$ANCHOR" -sr 2> /dev/null); then [ -z "$r" ] && result T4-pf PASS "anchor empty" || result T4-pf FAIL "rules remain"
else result T4-pf NOT-CHECKED "UNREADABLE: pfctl could not be read"; fi
t5=PASS; t5d="ports 3128 and 8642 to 8645 refuse connections"
for p in 3128 8642 8643 8644 8645; do
  case $(portstate "$p") in free) ;; open) t5=FAIL; t5d="port $p is listening";; *) [ "$t5" = FAIL ] || { t5=NOT-CHECKED; t5d="port $p: UNREADABLE"; };; esac
done
result T5-listeners "$t5" "$t5d"
if ! left=$(outstanding "$OPS" "$BOS"); then result T0-ledger NOT-CHECKED "UNREADABLE: the ledger could not be read"
elif [ -z "$left" ]; then result T0-ledger PASS "only finance-ops remains, for --purge-ops"
else echo "outstanding:"; printf '%s\n' "$left" | sed 's/^/  /'; result T0-ledger OPEN "entries outstanding: retry, or reconcile as shown above"; fi
echo "Private evidence stays in $OPS and never leaves the Studio. Copy only the report back (sh scripts/report.sh),"
echo "then run: sh 90-teardown.sh --purge-ops"
echo "Revoke the provider key at the provider and record the revocation reference (never the key)."
step_end
