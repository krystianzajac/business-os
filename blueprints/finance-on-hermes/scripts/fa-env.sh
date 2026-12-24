# fa-env.sh: shared settings and helpers for the Finance on Hermes kit. Sourced by every script. Holds no secret.
# shellcheck shell=sh disable=SC2034
# FA_TEST_ROOT is for selftest.sh only: it moves every path under a temporary folder and replaces sudo with a stub.
T=${FA_TEST_ROOT:-}
if [ -n "$T" ]; then
  # Only a folder inside the one selftest.sh made in $TMPDIR, with no climb out of it, and never under a real
  # sudo or as root: the stubs then replace sudo, so a stray FA_TEST_ROOT must never reach a real run.
  _r=${T#"${TMPDIR:-/tmp}"/fa-selftest.}
  case $_r in "$T"|*/../*|*/..|../*|..) echo "STOP: FA_TEST_ROOT must be a selftest folder"; exit 1;; */?*) ;; *) echo "STOP: FA_TEST_ROOT must be a selftest folder"; exit 1;; esac
  [ -z "${SUDO_USER:-}" ] && [ "$(id -u)" != 0 ] || { echo "STOP: the selftest never runs under sudo or as root"; exit 1; }
  SUDO=$T/stub/sudo; HOMES=$T/Users; LD=$T/operator/.finance-kit
else
  SUDO=sudo; HOMES=/Users; LD=$HOME/.finance-kit
fi
BOS=$T/opt/bos
B=$BOS/finance-agent                # software and role state, root:fin-agents 0750
OPS=$BOS/finance-ops                # operator's private evidence, inputs and egress logs, admin only 0700
LEDGER=$LD/ledger                   # operator-owned rollback ledger, outside every folder the kit creates
FA=finance-agent                    # the standard user for the Finance department
FG=fin-agents                       # its group; only it may enter $B
ROLES="lead analyst reviewer"
KIT_VERSION=13
HERMES_TAG=v0.23.6
HERMES_COMMIT=a6d60eda2aa6d0bf59189a79647ca8e35600a141
BM_VERSION=1.0.0
PROXY=127.0.0.1:3128
ANCHOR=com.apple/250.FinanceAgent
FA_RULE=fa-out                      # pf label of finance-agent's outbound block rules; C3 reads their counters
KEYCHAIN_SERVICE=bos-finance-provider            # api_key mode only
# Subscription mode: one sign-in, one grant. The Hermes root $CODEX_ROOT holds the only auth.json (finance-agent,
# 0600); each role runs with HERMES_HOME=$CODEX_ROOT/profiles/<role>, a root-owned link to its own home, so Hermes
# v0.23.6 treats the role as a profile that borrows the root's grant and writes rotated tokens back to it
# (agent/credential_pool.py:776-813, hermes_cli/auth.py:494-503, hermes_constants.py:113-121).
CODEX_ROOT=$B/codex
CANARY="periwinkle zeppelin quasar 4417"
BM_TOOLS="bm_read bm_search bm_context bm_list bm_find"
ADMIN=${SUDO_USER:-$(id -un)}
SCAN=                               # prefix for privileged reads (bytescan, lsof); 70-accept.sh sets it to sudo

port() { case $1 in lead) echo 8642;; analyst) echo 8643;; reviewer) echo 8644;; *) return 1;; esac; }

DRY=0
for _a in "$@"; do [ "$_a" = --dry-run ] && DRY=1; done

stop() { echo "STOP: $*"; exit 1; }
need_admin() { [ "$(id -u)" != 0 ] || stop "run as the operator's admin account, not as root"; }
need_fa() { [ -n "$T" ] && [ "${FA_TEST_AS_FA:-}" = 1 ] && return 0; [ "$(id -un)" = "$FA" ] || stop "run as $FA"; }
need_tools() { for _t in "$@"; do command -v "$_t" > /dev/null 2>&1 || stop "tool $_t is missing: the operator decides how to install it"; done; }

run() {     # run <command...>: print, then run unless --dry-run. A dry run writes nothing at all.
  printf '+ %s\n' "$*"
  [ "$DRY" = 1 ] && return 0
  "$@"
}
privcheck() { # privcheck <what> <command...>: a read-only privileged check. In a preview without cached sudo
  # it is reported NOT CHECKED, never guessed; a real run always performs it.
  _w=$1; shift
  if [ "$DRY" = 1 ] && ! $SUDO -n true 2> /dev/null; then
    echo "NOT CHECKED in this preview (needs sudo in the operator's Terminal): $_w"; return 0; fi
  "$@"
}

# The ledger. For each change "intent <kind> <target>" is written first, then the change is made, then
# "done <kind> <target> <identity>" (inode, uid or gid) once it is verified, or "notours <kind> <target>" if the
# creation failed: whatever is there then belongs to someone else and is never removed. Rollback removes an
# object only if its identity still matches, confirms it is gone, and only then writes "undone". An intent with
# neither done nor notours is uncertain and is kept for the operator, who inspects the object and then runs
# 90-teardown.sh --confirm <kind> <target> (remove it) or --release <kind> <target> (keep it, not the kit's).
ledger_open() { # the first change of a run claims a fresh ledger, exclusively
  if [ "$DRY" = 1 ]; then echo "+ claim a fresh ledger at $LEDGER"; [ ! -e "$LEDGER" ] || stop "$LEDGER exists"; return 0; fi
  mkdir -p "$LD" && chmod 0700 "$LD" || stop "cannot make $LD"
  ( set -C; : > "$LEDGER" ) 2> /dev/null || stop "$LEDGER exists: an earlier run is recorded there. Tear it down or keep it; never reuse it"
  chmod 0600 "$LEDGER"
}
ledger_need() { [ -f "$LEDGER" ] || stop "no ledger at $LEDGER: run step 10 first"; }
ledger_add() { [ "$DRY" = 1 ] || echo "$*" >> "$LEDGER" || stop "cannot write the ledger"; }
intent() { printf '+ ledger intent: %s\n' "$*"; ledger_add intent "$@"; }
mark_done() { ledger_add "done" "$@"; }
mark_undone() { ledger_add undone "$@"; }
mark_notours() { ledger_add notours "$@"; }
state_of() { # state_of <kind> <target>: the ledger's last word on it
  [ -f "$LEDGER" ] && awk -v k="$1" -v t="$2" '$2 == k && $3 == t { s = $1 } END { print s }' "$LEDGER"; }
pending() { case $(state_of "$1" "$2") in intent|done|confirm) return 0;; *) return 1;; esac; }
recorded() { # recorded <kind> <target>: the identity written with its last done or confirm entry
  awk -v k="$1" -v t="$2" '($1 == "done" || $1 == "confirm") && $2 == k && $3 == t { v = $4 } END { print v }' "$LEDGER"; }
outstanding() { # outstanding [dir...]: every entry whose last word is intent, done or confirm, except the dir
  # entries named. No pipeline: the exit status is the read's own, and a caller must check it before using the list.
  [ -r "$LEDGER" ] || return 2
  awk -v x=" $* " '{ s[$2 " " $3] = $1 } END { for (e in s) { split(e, p, " ")
    if (s[e] ~ /^(intent|done|confirm)$/ && !(p[1] == "dir" && index(x, " " p[2] " "))) print s[e], e } }' "$LEDGER"; }
dirid() { $SUDO stat -f 'inode=%d:%i' "$1" 2> /dev/null; }
stage() { # stage <name>: record in the ledger that the run reached a stage, BEFORE its sensitive material exists.
  # report.sh derives the credentials it must screen for from these lines (roles: the role keys; inputs: the
  # provider host, base URL and model ID).
  grep -qx "stage $1" "$LEDGER" 2> /dev/null || ledger_add stage "$1"; }
# Live identities, for rollback. Each prints the identity and exits 0 if present, prints nothing and exits 1 if
# confirmed absent, exits 2 if the state cannot be read. A failed lookup is never taken as absence.
pfid() { # the anchor's live rules, as a short hash
  _r=$($SUDO pfctl -a "$ANCHOR" -sr 2> /dev/null) || return 2
  [ -n "$_r" ] || return 1
  printf 'live=%s\n' "$(printf '%s\n' "$_r" | shasum -a 256 | cut -c1-16)"; }
ifid() { # pflog0: present, confirmed absent ("does not exist"), or unreadable
  _o=$(ifconfig pflog0 2>&1) && { echo present; return 0; }
  printf '%s' "$_o" | grep -q 'does not exist' && return 1; return 2; }
dsid() { # dsid <Users|Groups> <name> <attribute>: the directory service's own answer; eDSRecordNotFound is absence
  _o=$(dscl . -read "/$1/$2" "$3" 2>&1); _rc=$?
  _v=$(printf '%s\n' "$_o" | awk -v a="$3:" '$1 == a { print $2 }')
  if [ "$_rc" = 0 ] && [ -n "$_v" ]; then echo "$_v"; return 0; fi
  printf '%s' "$_o" | grep -q 'eDSRecordNotFound' && return 1; return 2; }
dsfree() { # dsfree <Users|Groups> <name> <attribute>: exit 0 only on confirmed absence; otherwise print why not
  _rc=0; dsid "$@" > /dev/null || _rc=$?
  case $_rc in 1) return 0;; 0) echo "$2 exists";; *) echo "the directory service lookup for $2 failed";; esac; return 1; }
readback() { # readback <kind> <target> <prefix> <identity command...>: after a creation, record what was made.
  # An unreadable state keeps the intent open: it is never taken as "not created" or "not ours".
  _k=$1; _t=$2; _p=$3; shift 3; _rc=0; _v=$("$@") || _rc=$?
  case $_rc in
    0) mark_done "$_k" "$_t" "$_p$_v" ;;
    1) mark_undone "$_k" "$_t"; stop "$_k $_t was not created" ;;
    *) stop "$_k $_t: its state cannot be read after the attempt to create it. The intent stays open: the operator checks it, then runs 90-teardown.sh --confirm $_k $_t or --release $_k $_t" ;;
  esac; }
mkowned() { # mkowned <path> <mode>: intent, then mkdir (which refuses any existing path), then done with its inode
  intent dir "$1"
  if [ "$DRY" = 1 ]; then echo "+ $SUDO mkdir -m $2 $1"; return 0; fi
  if ! $SUDO mkdir -m "$2" "$1"; then mark_notours dir "$1"; stop "could not create $1: whatever is there is not this run's and is left untouched"; fi
  _id=$(dirid "$1") || stop "cannot read $1 after creating it (the ledger keeps the intent for the operator)"
  mark_done dir "$1" "$_id"
}
absent() { # absent <path>: nothing at all there, not even a link. Pre-existing targets are never adopted.
  # A check that cannot run (sudo refused) counts as present, so the caller stops.
  if [ -d "$(dirname "$1")" ] && [ -x "$(dirname "$1")" ]; then [ ! -e "$1" ] && [ ! -L "$1" ]; return; fi
  if [ "$(dirname "$1")" != / ] && [ ! -e "$(dirname "$1")" ] && absent "$(dirname "$1")"; then return 0; fi
  [ "$($SUDO sh -c '[ ! -e "$1" ] && [ ! -L "$1" ] && echo ABSENT' _ "$1" 2> /dev/null)" = ABSENT ]; }

# Processes are identified from the system's process table by numeric user and exact command line,
# never from a PID file that another account could write.
findproc() { # findproc <uid> <exact command line>: prints the one PID. Exit 1 if none, 2 if ambiguous.
  _t=$(ps -axww -o pid= -o uid= -o command=) || return 3     # an unreadable process table is never "none"
  printf '%s\n' "$_t" | awk -v u="$1" -v c="$2" '
    { cmd = $0; sub(/^ *[0-9]+ +[0-9]+ /, "", cmd); if ($2 == u && cmd == c) { n++; p = $1 } }
    END { if (n == 1) print p; exit (n == 0 ? 1 : (n == 1 ? 0 : 2)) }'; }
stopproc() { # stopproc <user> <exact command line> <label>: stop it as its own user, refuse if ambiguous, confirm exit
  _u=$(id -u "$1") || stop "no user $1"
  _rc=0; _p=$(findproc "$_u" "$2") || _rc=$?
  case $_rc in 0) ;; 1) echo "$3: not running"; return 0;; 2) stop "$3: more than one matching process; nothing was stopped";; *) stop "$3: the process table cannot be read; nothing was stopped";; esac
  if [ "$1" = "$(id -un)" ]; then run kill "$_p"; else run $SUDO -u "$1" kill "$_p"; fi
  [ "$DRY" = 1 ] && return 0
  for _i in 1 2 3 4 5 6 7 8 9 10; do _r=0; findproc "$_u" "$2" > /dev/null || _r=$?; [ "$_r" = 1 ] && return 0; sleep 1; done
  stop "$3 (PID $_p) did not exit"; }
# C3 reads pf's own counters for the rules labelled $FA_RULE: they block only finance-agent's outbound traffic, so
# a rise in their summed Packets counter is a blocked attempt by finance-agent. No capture and no background process.
# Format, from pfctl's print_rule and pfctl_print_rule_counters (OpenBSD and FreeBSD source, which Apple's pfctl
# follows; Apple does not publish its pfctl source): with -vv each rule line starts "@<nr> " and ends with
# ' label "<label>"', and the next line is "  [ Evaluations: <n>  Packets: <n>  Bytes: <n>  States: <n>]".
fa_awk() { # fa_awk <awk program>: awk with farule(line), shared by step 50's E0 and fa_count. farule returns "tcp" or
  # "udp" for a Finance block rule as the native parser prints it ("@N " prefix optional): "block drop out quick proto
  # tcp|udp", the label, and "user = <uid>" naming the uid the ledger recorded for $FA (or the name). Else "".
  _u=$(recorded user "$FA" 2> /dev/null); _u=${_u#uid=}
  awk -v lbl="label \"$FA_RULE\"" -v uid="$_u" -v nm="$FA" '
    function farule(x,   f, n, i) { sub(/^@[0-9]+ /, "", x)
      if (x !~ /^block drop out quick proto (tcp|udp) / || !index(x, lbl) || uid == "") return ""
      n = split(x, f, " "); for (i = 1; i + 2 <= n; i++) if (f[i] == "user" && f[i + 1] == "=" && (f[i + 2] == uid || f[i + 2] == nm)) return f[6]
      return "" }
    '"$1"; }
fa_count() { # the summed Packets counter of the two Finance block rules in the live anchor, exactly one TCP and one
  # UDP (farule). No partial sum: exit 1 if pfctl cannot be read, a labelled rule is not a Finance rule (another
  # user, another protocol), either rule is missing or repeated, or the line after a Finance rule is not exactly
  # the native counters line "[ Evaluations: N  Packets: N  Bytes: N  States: N ]" (any spacing).
  _o=$($SUDO pfctl -a "$ANCHOR" -vvsr 2> /dev/null) || return 1
  printf '%s\n' "$_o" | fa_awk '
    want { want = 0
      if ($0 !~ /^[ \t]*\[[ \t]*Evaluations:[ \t]*[0-9]+[ \t]+Packets:[ \t]*[0-9]+[ \t]+Bytes:[ \t]*[0-9]+[ \t]+States:[ \t]*[0-9]+[ \t]*\][ \t]*$/) { bad = 1; next }
      v = $0; sub(/.*Packets:[ \t]*/, "", v); sub(/[^0-9].*/, "", v); sum += v; next }
    /^@[0-9]+ / && index($0, lbl) { p = farule($0); if (p == "") bad = 1; else { c[p]++; want = 1 } }
    END { if (want || bad || c["tcp"] != 1 || c["udp"] != 1) exit 1; print sum }'; }
c3control() { # c3control (needs asfa): C3CTL=1 only if finance-agent's direct probe is refused and the counter of
  # the Finance block rules rises across it
  C3CTL=0; _a=$(fa_count) || _a=ERR
  _rc=0; asfa curl --noproxy '*' -s -m 5 -o /dev/null https://1.1.1.1/ || _rc=$?
  case $_rc in 7|28) ;; 0) result C3-pf-control FAIL "the probe reached 1.1.1.1"; return;;    # the probe result wins
    *) result C3-pf-control NOT-CHECKED "the probe failed with exit $_rc, not a refusal"; return;; esac
  _b=$(fa_count) || _b=ERR
  if [ "$_a" = ERR ] || [ "$_b" = ERR ]; then result C3-pf-control NOT-CHECKED "cannot read the counters of the rules labelled $FA_RULE"; return; fi
  if [ "$_b" -gt "$_a" ]; then C3CTL=1; result C3-pf-control PASS "probe refused (exit $_rc); the $FA_RULE counter rose from $_a to $_b"
  else result C3-pf-control NOT-CHECKED "probe refused (exit $_rc), but the $FA_RULE counter did not rise ($_a to $_b)"; fi; }
c3verdict() { # c3verdict <control passed 1/0> <workload exit> <counter before or ERR> <counter after or ERR>
  if [ "$1" != 1 ] || [ "$2" != 0 ] || [ "$3" = ERR ] || [ "$4" = ERR ]; then result C3-bm-no-outbound NOT-CHECKED "control, workload or counter read failed: nothing is proven"
  elif [ "$4" = "$3" ]; then result C3-bm-no-outbound PASS "the $FA_RULE counter stayed at $3 during an unsandboxed session and reindex"
  else result C3-bm-no-outbound FAIL "the $FA_RULE counter moved from $3 to $4: basic-memory tried a direct connection"; fi; }
portstate() { # portstate <port>: free, open or unknown, from a real connection attempt to 127.0.0.1
  if [ -n "$T" ]; then cat "$T/state/port-$1" 2> /dev/null || echo free; return; fi
  python3 -I -c 'import socket, sys
s = socket.socket(); s.settimeout(2)
try:
    s.connect(("127.0.0.1", int(sys.argv[1]))); print("open")
except ConnectionRefusedError:
    print("free")
except Exception:
    print("unknown")' "$1"; }
portfree() { [ "$(portstate "$1")" = free ]; }
listener_ok() { # listener_ok <port> <pid> <uid>: exactly one listener on the port, held by that process and user
  _l=$($SCAN lsof -nP -iTCP:"$1" -sTCP:LISTEN -Fpu 2> /dev/null) || return 1
  [ "$(printf '%s\n' "$_l" | grep -c '^p')" = 1 ] && printf '%s\n' "$_l" | grep -qx "p$2" && printf '%s\n' "$_l" | grep -qx "u$3"; }

# Negative checks need a positive observation of the policy's own refusal. Success is a FAIL, and so is any
# other failure (tool missing, wrong identity, missing file), because it proves nothing about the policy.
denied() { # denied <check> <label> <refusal pattern> <command...>
  _c=$1; _l=$2; _pat=$3; shift 3
  _rc=0; _e=$("$@" 2>&1 > /dev/null) || _rc=$?
  if [ "$_rc" = 0 ]; then result "$_c" FAIL "$_l succeeded"
  elif printf '%s' "$_e" | grep -Eq "$_pat"; then result "$_c" PASS "$_l refused by policy"
  else result "$_c" FAIL "$_l failed for another reason (exit $_rc): $(printf '%s' "$_e" | head -1 | cut -c1-120)"; fi; }
whoami_ok() { # whoami_ok <check> <user> <command prefix...>: the probes really run as that user, with their tools
  _c=$1; _w=$2; shift 2
  [ "$("$@" id -un 2> /dev/null)" = "$_w" ] && "$@" sh -c 'command -v curl && command -v dig && command -v cat' > /dev/null 2>&1 \
    && { result "$_c" PASS "probes run as $_w with curl, dig and cat"; return 0; }
  result "$_c" FAIL "probes do not run as $_w, or a tool is missing: every probe below proves nothing"; return 1; }
route_verdict() { # route_verdict <check> <label> <admin comparison exit> <probe exit> "<blocked exits>"
  # A blocked probe counts only against a working comparison on the same route (the admin's same probe).
  # Without one it is inconclusive (NOT-CHECKED), which holds the live check.
  _c=$1; _l=$2; _ctl=$3; _prc=$4; _codes=" $5 "
  if [ "$_prc" = 0 ]; then result "$_c" FAIL "$_l succeeded (admin exit $_ctl, finance-agent exit 0)"; return; fi
  case $_codes in *" $_prc "*) ;; *) result "$_c" FAIL "$_l: a tool error, not a block (admin exit $_ctl, finance-agent exit $_prc)"; return;; esac
  if [ "$_ctl" = 0 ]; then result "$_c" PASS "$_l blocked (finance-agent exit $_prc); the same route works for the admin (exit 0)"
  else result "$_c" NOT-CHECKED "$_l: inconclusive, the same route fails for the admin too (admin exit $_ctl, finance-agent exit $_prc)"; fi; }
cannot() { # cannot <check> <user> <test flag> <path> [folder]: PASS only if a shell really ran as the user and the test said no,
  # and only after the same path was shown to be there and usable by the intended role ($FA): a regular file it may
  # execute or, where the call says "folder", a folder it may enter; the one never passes for the other. A refusal of something that is not there proves nothing. A probe that could not
  # run (a refused sudo, a missing account) is NOT-CHECKED, never a PASS, and never ends the script.
  _c=$1; _u=$2; _f=$3; _x=$4
  case ${5:-file} in file) _t=-f; _w="a regular file $FA can run";; folder) _t=-d; _w="a folder $FA can enter";; *) stop "cannot: unknown kind $5";; esac
  _q=$($SUDO -u "$FA" sh -c 'if test "$1" "$2" && [ ! -L "$2" ] && [ -x "$2" ]; then echo YES; else echo NO; fi' _ "$_t" "$_x" 2> /dev/null) || _q=
  case $_q in
    YES) ;;
    NO) result "$_c" FAIL "$_x is not $_w: a refusal would prove nothing"; return 0;;
    *) result "$_c" NOT-CHECKED "could not be checked: $FA's own access to $_x could not be read"; return 0;;
  esac
  _a=$($SUDO -u "$_u" sh -c 'if test "$1" "$2"; then echo CAN; else echo CANNOT; fi' _ "$_f" "$_x" 2> /dev/null) || _a=
  case $_a in
    CANNOT) result "$_c" PASS "$_u cannot test $_f $_x";;
    CAN) result "$_c" FAIL "$_u can: test $_f $_x";;
    *) result "$_c" NOT-CHECKED "could not be checked: the probe as $_u could not run";;
  esac; return 0; }
nowrite() { # nowrite <check> <path...>: PASS only if find ran to the end and found nothing group- or world-writable
  _c=$1; shift
  if _w=$($SUDO find "$@" \( -perm -g+w -o -perm -o+w \) ! -type l -print 2> /dev/null); then
    if [ -z "$_w" ]; then result "$_c" PASS "no group or world write"
    else result "$_c" FAIL "writable: $(printf '%s\n' "$_w" | sed -n 1p)"; fi
  else result "$_c" FAIL "the check could not run (find failed)"; fi; }
fcount() { # fcount <find args...>: prints how many files are found. Exit 1 if find failed: a listing cut short is never a count.
  _o=$($SUDO find "$@" -print 2> /dev/null) || return 1
  if [ -z "$_o" ]; then echo 0; else printf '%s\n' "$_o" | wc -l | tr -d ' '; fi; }
modes() { # modes <path...>: the distinct octal modes, on one line. Exit 1 if stat failed on any path.
  _o=$($SUDO stat -f %Lp "$@" 2> /dev/null) || return 1
  printf '%s\n' "$_o" | sort -u | tr '\n' ' '; }
# The checks of steps 20, 30 and 60, shared by those steps and by verify-existing.sh. They only read.
verify_hermes() { # H1 to H5 on the installed Hermes; sets HERMES_PY
  _h=$B/hermes/$HERMES_TAG
  nowrite H1-readonly "$B/hermes" "$B/python"
  HERMES_PY=$($SUDO -u "$FA" "$_h/.venv/bin/python" -B -c 'import sys; print(sys.version.split()[0])' 2> /dev/null) || HERMES_PY=
  case $HERMES_PY in 3.14.*) result H2-python PASS "$HERMES_PY";; *) result H2-python FAIL "${HERMES_PY:-could not run}";; esac
  if $SUDO -u "$FA" "$_h/.venv/bin/python" -B -c 'import mcp' 2> /dev/null; then result H5-mcp-sdk PASS "mcp extra installed"
  else result H5-mcp-sdk FAIL "without it Hermes silently skips every MCP server"; fi
  cannot H3-agent-cannot-write "$FA" -w "$_h/.venv/bin/hermes"
  cannot H4-other-users nobody -x "$_h/.venv/bin/hermes"       # only $FG members may run it
}
verify_bm() { # B1 to B3 on the installed basic-memory
  cannot B1-agent-cannot-write "$FA" -w "$B/bm/venv/bin/bm"   # root-owned, so auto-update cannot install either
  cannot B2-closed nobody -x "$B" folder                               # $B is 0750 root:$FG
  if _n=$(fcount "$B/bm/cache" -type f); then
    if [ "$_n" -gt 0 ]; then result B3-model-seeded PASS "$_n cache files"; else result B3-model-seeded FAIL "no model files"; fi
  else result B3-model-seeded FAIL "the listing of $B/bm/cache failed: a cut-short listing is never counted"; fi
}
records_check() { # records_check <role> <what it shows>: L1 for one role's records folder. Only regular files named
  # .md with content count; a folder, a link or an empty file named .md does not, and is named.
  _d=$B/roles/$1/records/$1
  if _n=$(fcount "$_d" -type f -name '*.md' -size +0c) && _x=$($SUDO find "$_d" -name '*.md' ! \( -type f -size +0c \) -print 2> /dev/null); then
    _nm=; [ -z "$_x" ] || _nm=" (not counted: $(printf '%s\n' "$_x" | sed -n '1,3p' | sed "s|^$B/||" | tr '\n' ' ')as it is not a regular file with content)"
    if [ "$_n" -gt 0 ]; then result "L1-loaded-$1" INFO "$_n records, $2$_nm"
    else result "L1-loaded-$1" FAIL "no regular Markdown file with content in $_d$_nm"; fi
  else result "L1-loaded-$1" FAIL "the listing of $_d failed: a cut-short listing is never counted"; fi
}
blocked() { # blocked <check> <label> "<expected exit codes>" <command...>: e.g. curl 7 or 28, dig 9
  _c=$1; _l=$2; _codes=" $3 "; shift 3
  _rc=0; "$@" > /dev/null 2>&1 || _rc=$?
  case $_rc in 0) result "$_c" FAIL "$_l succeeded"; return;; esac
  case $_codes in *" $_rc "*) result "$_c" PASS "$_l blocked (exit $_rc)";; *) result "$_c" FAIL "$_l: a tool error, not a block (exit $_rc)";; esac; }

# Results. Each RESULT line is printed with its detail; the run's results file keeps only the ID and status.
RR=; FAILED=0
[ "$DRY" = 0 ] && [ -d "$OPS/evidence" ] && [ -w "$OPS/evidence" ] && RR=$OPS/evidence/steps.txt
result() {  # result <check> <PASS|FAIL|OPEN|INFO|BLOCKED|NOT-CHECKED> [detail]
  echo "RESULT $1 $2 ${3:-}"
  case $2 in PASS|INFO) ;; *) FAILED=1;; esac
  [ -z "$RR" ] || echo "RESULT $1 $2" >> "$RR"
  return 0; }
step_end() { # the step's exit: 1 if any of its checks did not pass
  if [ "$FAILED" = 0 ]; then echo "OVERALL PASS"; exit 0; else echo "OVERALL FAIL: read the RESULT lines above"; exit 1; fi; }
pyres() {   # pyres <label> <command...>: run a check that prints RESULT lines; a non-zero exit is a FAIL
  _l=$1; shift
  _rc=0; _o=$("$@" 2>&1) || _rc=$?
  printf '%s\n' "$_o"
  [ -z "$RR" ] || printf '%s\n' "$_o" | awk '$1 == "RESULT" { print $1, $2, $3 }' >> "$RR"
  [ "$_rc" = 0 ] || result "$_l" FAIL "the check exited $_rc"
  return "$_rc"; }
summarise() { # summarise <results file> <check IDs that must PASS...>: every check's own status, then OVERALL.
  # Any FAIL, OPEN, BLOCKED, NOT-CHECKED, unknown status or missing check makes the run FAIL (exit 1).
  [ -r "$1" ] || { echo "OVERALL FAIL (results file unreadable)"; return 1; }
  _f=$1; shift
  awk -v want="$*" '
    function rank(s) { return (s == "PASS" || s == "INFO") ? 1 : (s == "OPEN" || s == "BLOCKED" || s == "NOT-CHECKED") ? 3 : 4 }
    BEGIN { n = split(want, w, " "); for (i = 1; i <= n; i++) { must[w[i]] = 1; st[w[i]] = "" } }
    $1 == "RESULT" { id = $2; s = $3; if (st[id] == "" || rank(s) > rank(st[id])) st[id] = s }
    END { bad = 0
      for (id in st) { s = st[id]; if (s == "") s = "NOT-CHECKED"
        if (!(s == "PASS" || (s == "INFO" && !(id in must)))) bad = 1
        printf "CHECK %s %s\n", id, s | "sort" }
      close("sort"); print (bad ? "OVERALL FAIL" : "OVERALL PASS"); exit bad }' "$_f"; }
bytescan() { # bytescan <word> <dir...>: count of the word in every file under the dirs, read with $SCAN.
  # Exit 2 if a dir is missing or any file is unreadable: an incomplete scan is never a zero.
  _w=$1; shift
  for _d in "$@"; do $SCAN test -d "$_d" || { echo "missing: $_d" >&2; return 2; }; done
  _rc=0; _o=$($SCAN env LC_ALL=C grep -r -a -o -F -- "$_w" "$@" 2> /dev/null) || _rc=$?
  [ "$_rc" -le 1 ] || { echo "unreadable entries under: $*" >&2; return 2; }
  if [ -z "$_o" ]; then echo 0; else printf '%s\n' "$_o" | wc -l | tr -d ' '; fi; }

inputs() {  # inputs [--live]: read $OPS/inputs.env as data, never as shell, and check it. Sets AUTH_MODE,
  # ALLOW_HOSTS (the proxy allowlist for the mode, space separated) and PROVIDER_HOST (api_key mode only)
  _f=$OPS/inputs.env
  if [ ! -f "$_f" ] && [ "$DRY" = 1 ]; then _f=$K/inputs.env.example; echo "preview: using the inert example inputs"; fi
  python3 -I "$K/inputs.py" check "$_f" "$@" || stop "inputs.env failed its check"
  AUTH_MODE=$(python3 -I "$K/inputs.py" get "$_f" AUTH_MODE)
  PROVIDER_HOST=$(python3 -I "$K/inputs.py" get "$_f" PROVIDER_HOST)
  _hs=$(python3 -I "$K/inputs.py" hosts "$_f") || stop "inputs.env gives no readable proxy allowlist"
  ALLOW_HOSTS=$(printf '%s\n' "$_hs" | tr '\n' ' ' | sed 's/ $//')
  [ -n "$ALLOW_HOSTS" ] || stop "inputs.env gives no proxy allowlist"
  INPUTS_FILE=$_f; }
proxycount() { # proxycount <proxy log> "<hosts>": four counts: allowed CONNECTs to a listed host:443, listed hosts
  # with no allowed CONNECT, allowed rows to anything else, and rows other than START and allowed listed CONNECTs
  awk -v hs="$2" 'BEGIN { n = split(hs, h, " "); for (i = 1; i <= n; i++) want[h[i] ":443"] = 1 }
    $3 == "ALLOW" && $4 == "CONNECT" && ($5 in want) { a++; seen[$5] = 1; next }
    $3 == "ALLOW" { o++ }
    $3 != "START" { x++ }
    END { m = 0; for (k in want) if (!(k in seen)) m++; print a + 0, m, o + 0, x + 0 }' "$1"; }
boot() { # this boot's identity: kern.bootsessionuuid, else kern.boottime's sec and usec. Exit 1, printing nothing,
  # if neither can be read and parsed: no identity means no proof.
  _b=$(sysctl -n kern.bootsessionuuid 2> /dev/null) && printf '%s\n' "$_b" | grep -Eqx '[0-9A-Fa-f]{8}(-[0-9A-Fa-f]{4}){3}-[0-9A-Fa-f]{12}' \
    && { echo "uuid-$_b"; return 0; }
  _b=$(sysctl -n kern.boottime 2> /dev/null) || return 1
  _b=$(printf '%s\n' "$_b" | sed -n 's/^{ sec = \([0-9][0-9]*\), usec = \([0-9][0-9]*\) }.*/\1.\2/p')
  [ -n "$_b" ] || return 1; echo "time-$_b"; }
rmproof() { # remove the egress proof (as root) before any egress check or network change: a failed recheck or
  # rollback then leaves no usable receipt
  run $SUDO rm -f "$B/etc/egress-proof" || stop "cannot remove the egress proof $B/etc/egress-proof: nothing was changed"; }
hhome() { # hhome <role>: the role's HERMES_HOME: the profile link in subscription mode, else the role's own home
  if [ -L "$CODEX_ROOT/profiles/$1" ]; then echo "$CODEX_ROOT/profiles/$1"; else echo "$B/roles/$1/hermes"; fi; }

bmenv() {   # bmenv <role>: the environment for basic-memory, one KEY=VALUE per line, no spaces
  _R=$B/roles/$1
  cat <<EOF
HOME=$_R/bm/home
PATH=/usr/bin:/bin
TMPDIR=$_R/bm/tmp
XDG_CACHE_HOME=$_R/bm/home/.cache
XDG_CONFIG_HOME=$_R/bm/home/.config
XDG_DATA_HOME=$_R/bm/home/.local/share
BASIC_MEMORY_CONFIG_DIR=$_R/bm
BASIC_MEMORY_HOME=$_R/records/$1
BASIC_MEMORY_PROJECT_ROOT=$_R/records
BASIC_MEMORY_AUTO_UPDATE=false
BASIC_MEMORY_FORCE_LOCAL=true
BASIC_MEMORY_CLOUD_PROMO_OPT_OUT=true
BASIC_MEMORY_LOGFIRE_ENABLED=false
BASIC_MEMORY_NO_PROMOS=1
DO_NOT_TRACK=1
HF_HUB_DISABLE_TELEMETRY=1
HF_HUB_OFFLINE=1
HF_HOME=$B/bm/cache/hf
FASTEMBED_CACHE_PATH=$B/bm/cache/fastembed
FASTMCP_CHECK_FOR_UPDATES=off
FASTMCP_SHOW_SERVER_BANNER=false
EOF
}
