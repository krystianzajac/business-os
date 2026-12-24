#!/bin/sh
# selftest.sh: offline self-tests for the kit's safety fixes. Needs no sudo and changes nothing on the Mac:
# every path moves under a temporary folder (FA_TEST_ROOT) and every privileged or system command (sudo,
# sysadminctl, dscl, dseditgroup, pfctl, ifconfig, ps, kill through sudo, git) is a stub that acts on files
# there. Fixtures are inert: TEST-ONLY-PLACEHOLDER values and invented names only.
# usage: sh selftest.sh        Prints one line per test and "SELFTEST PASS n/n"; exits 1 on any failure.
set -u
K=$(cd "$(dirname "$0")" && pwd)
TOP=$(mktemp -d "${TMPDIR:-/tmp}/fa-selftest.XXXXXX") || exit 2
trap 'chmod -R u+rwx "$TOP" 2> /dev/null; rm -rf "$TOP"' EXIT
pass=0; fail=0
ok() { pass=$((pass + 1)); echo "ok   $*"; }
no() { fail=$((fail + 1)); echo "FAIL $*"; }
check() { _d=$1; shift; if "$@"; then ok "$_d"; else no "$_d"; fi; }
ANCHOR=com.apple/250.FinanceAgent

fresh() { # fresh <name>: a new test root with stubs; sets T, S (state), LG (ledger), OPS, B
  T=$TOP/$1; S=$T/state; mkdir -p "$T/stub" "$S" "$T/Users" "$T/operator" "$T/opt"
  export FA_TEST_ROOT=$T
  LG=$T/operator/.finance-kit/ledger; B=$T/opt/bos/finance-agent; OPS=$T/opt/bos/finance-ops
  mk() { cat > "$T/stub/$1"; chmod +x "$T/stub/$1"; }
  mk sudo <<'EOF'
#!/bin/sh
S=$FA_TEST_ROOT/state
while :; do case ${1:-} in -n) [ -f "$S/nosudo" ] && exit 1; shift;; -u) echo "sudo-as $2" >> "$S/log"; [ -f "$S/no-user-$2" ] && exit 1; as=$2; shift 2;; *) break;; esac; done
# As "nobody", a test is decided by the other-users permission bits of the path, as for a real stranger.
if [ "${as:-}" = nobody ] && [ "$1" = sh ] && [ "${2:-}" = -c ]; then
  eval "f=\${$(($# - 1))} p=\${$#}"; m=$(stat -f %Lp "$p"); m=${m#${m%?}}
  case $f in -x) [ $((m & 1)) = 1 ] && echo CAN || echo CANNOT;; -w) [ $((m & 2)) = 2 ] && echo CAN || echo CANNOT;; *) echo CAN;; esac; exit 0; fi
[ -f "$S/nosudo" ] && exit 1
echo "sudo $*" >> "$S/log"
case $1 in
  chown|chflags) exit 0;;
  ls) [ -f "$S/fail-ls" ] && exit 1;;                               # fail-ls: a listing that cannot be read
  find) [ -f "$S/find-partial" ] && { echo "$2/first"; exit 1; };;   # find-partial: one path, then a failure
  stat) [ -f "$S/stat-partial" ] && { echo 700; exit 1; };;
  kill) grep -v "^$2 " "$S/ps" > "$S/ps.new"; mv "$S/ps.new" "$S/ps"; exit 0;;
  rm) case "$*" in *-rf*) [ -f "$S/fail-rm" ] && exit 1;; esac;;   # fail-rm: a folder that will not go
  mkdir) if [ -f "$S/race-mkdir" ]; then rm -f "$S/race-mkdir"; eval "t=\${$#}"; mkdir -p "$t"; echo other > "$t/other"; fi;;
  install) shift; a=; while [ $# -gt 0 ]; do case $1 in -o|-g) shift 2;; *) a="$a '$1'"; shift;; esac; done; eval "exec install $a";;
esac
exec "$@"
EOF
  mk id <<'EOF'
#!/bin/sh
S=$FA_TEST_ROOT/state
case "$*" in
  "-u finance-agent") [ -f "$S/user" ] && cat "$S/user" || exit 1;;
  finance-agent) [ -f "$S/user" ] || exit 1; echo "uid=$(cat "$S/user")(finance-agent)";;
  "-Gn finance-agent") [ -f "$S/id-error" ] && exit 1; echo "staff fin-agents";;
  *) exec /usr/bin/id "$@";;
esac
EOF
  mk dscl <<'EOF'
#!/bin/sh
S=$FA_TEST_ROOT/state
[ -f "$S/ds-error" ] && { echo "DS Error: -14987 (eServerNotRunning)" >&2; exit 56; }
nf() { echo "<dscl_cmd> DS Error: -14136 (eDSRecordNotFound)" >&2; exit 56; }
case "$3" in
  /Groups/fin-agents) [ -f "$S/group" ] || nf; echo "PrimaryGroupID: 7777";;
  /Users/finance-agent) [ -f "$S/user" ] || nf; echo "UniqueID: $(cat "$S/user")";;
  *) nf;;
esac
EOF
  mk sysadminctl <<'EOF'
#!/bin/sh
S=$FA_TEST_ROOT/state
echo "sysadminctl $*" >> "$S/log"
case $1 in
  -addUser) echo 9999 > "$S/user"; [ -f "$S/ds-fail-after-add" ] && touch "$S/ds-error"; [ -f "$S/interrupt-adduser" ] && kill -KILL $PPID; exit 0;;
  -deleteUser) rm -f "$S/user"; rm -rf "$FA_TEST_ROOT/Users/finance-agent";;
  -secureTokenStatus) echo "Secure token is DISABLED for user finance-agent";;
esac
EOF
  mk dseditgroup <<'EOF'
#!/bin/sh
S=$FA_TEST_ROOT/state
echo "dseditgroup $*" >> "$S/log"
case "$2 $*" in
  "create "*) touch "$S/group";;
  "delete "*) rm -f "$S/group";;
  *com.apple.access_ssh*) exit 1;;
esac
exit 0
EOF
  mk createhomedir <<'EOF'
#!/bin/sh
mkdir -p "$FA_TEST_ROOT/Users/finance-agent"
EOF
  mk pfctl <<'EOF'
#!/bin/sh
S=$FA_TEST_ROOT/state
echo "pfctl $*" >> "$S/log"
case "$*" in
  *" -vvsr"|*" -sr") [ -f "$S/pf-unreadable" ] && exit 1; [ -f "$S/vvsr" ] && { cat "$S/vvsr"; exit 0; }
    v=0; case "$*" in *-vvsr) v=1;; esac
    # as the native parser prints it: "{ tcp udp }" expands to one rule per protocol, the user to its uid, and each
    # rule line ("@N ...") is followed by its counters; the labelled TCP rule counts $S/fa-pkts packets
    [ -f "$S/anchor" ] || exit 0
    uid=9999; [ -f "$S/pf-other-user" ] && uid=501
    grep -v '^#' "$S/anchor" | awk -v uid="$uid" -v v="$v" -v p="$(cat "$S/fa-pkts" 2> /dev/null || echo 0)" '
      function out(l, n) { if (!v) { print l; return }; print "@" r++, l; printf "  [ Evaluations: %-8d  Packets: %-8d  Bytes: %-10d  States: %-6d]\n", 40, n, n * 60, 0
        printf "  [ Inserted: uid 0 pid 4242 State Creations: %-6d]\n", 0 }
      { sub(/user finance-agent/, "user = " uid); l = $0
        if (index(l, "proto { tcp udp }")) { t = l; u = l; sub(/proto \{ tcp udp \}/, "proto tcp", t); sub(/proto \{ tcp udp \}/, "proto udp", u)
          out(t, index(t, "label") ? p : 0); out(u, 0) } else out(l, 0) }'; exit 0;;
  "-s References") [ -f "$S/pf-unreadable" ] && exit 1; cat "$S/refs" 2> /dev/null; exit 0;;
  "-X "*) grep -vx "$2" "$S/refs" > "$S/refs.new" 2> /dev/null; mv "$S/refs.new" "$S/refs"; exit 0;;
  *" -f "*) cp "$4" "$S/anchor"; [ -f "$S/interrupt-pf" ] && kill -KILL $PPID; exit 0;;
  *" -F all") rm -f "$S/anchor";;
  -E) echo 1234567890 >> "$S/refs"; echo "Token : 1234567890";;
esac
exit 0
EOF
  mk ifconfig <<'EOF'
#!/bin/sh
S=$FA_TEST_ROOT/state
case "$*" in
  pflog0) [ -f "$S/pflog0" ] || { echo "ifconfig: interface pflog0 does not exist" >&2; exit 1; };;
  "pflog0 create") touch "$S/pflog0";;
  "pflog0 destroy") [ -f "$S/iface-stuck" ] || rm -f "$S/pflog0";;
esac
EOF
  mk sysctl <<'EOF'
#!/bin/sh
S=$FA_TEST_ROOT/state
[ -f "$S/boot-empty" ] && exit 1
[ -f "$S/boot-garbage" ] && { case "$*" in *bootsessionuuid) exit 1;; *) echo "{ sec = , usec = 5 }"; exit 0;; esac; }
if [ -f "$S/boot-timeonly" ]; then case "$*" in *bootsessionuuid) exit 1;; *boottime) echo "{ sec = 1796303497, usec = 219177 } Thu Dec  3 13:11:37 2026"; exit 0;; esac; fi
exec /usr/sbin/sysctl "$@"
EOF
  mk ps <<'EOF'
#!/bin/sh
[ -f "$FA_TEST_ROOT/state/fail-ps" ] && exit 1
cat "$FA_TEST_ROOT/state/ps" 2> /dev/null
EOF
  mk git <<'EOF'
#!/bin/sh
echo "git $*" >> "$FA_TEST_ROOT/state/log"; exit 1
EOF
  mk lsof <<'EOF'
#!/bin/sh
for a in "$@"; do case $a in -iTCP:*) p=${a#-iTCP:};; esac; done
[ -f "$FA_TEST_ROOT/state/lsof-nohup" ] && [ "$p" = 3128 ] && { printf 'p%s\nu%s\n' "$(cat "$FA_TEST_ROOT/state/nohup.pid")" "$(/usr/bin/id -u)"; exit 0; }
cat "$FA_TEST_ROOT/state/lsof-$p" 2> /dev/null || exit 1
EOF
  mk curl <<'EOF'
#!/bin/sh
echo "curl $*" >> "$FA_TEST_ROOT/state/log"; exit 7
EOF
  mk nohup <<'EOF'
#!/bin/sh
echo "nohup $*" >> "$FA_TEST_ROOT/state/log"; echo $$ > "$FA_TEST_ROOT/state/nohup.pid"; exit 1
EOF
  mk mv <<'EOF'
#!/bin/sh
# As macOS 15 does: renaming a folder that is not writable is refused. Everything else is the real mv.
if [ $# = 2 ] && [ -d "$1" ] && [ ! -L "$1" ] && [ ! -w "$1" ]; then
  echo "mv $*" >> "$FA_TEST_ROOT/state/mv-refused"; echo "mv: rename $1 to $2: Permission denied" >&2; exit 1
fi
exec /bin/mv "$@"
EOF
  for c in uv nc defaults pkill colima; do printf '#!/bin/sh\necho "%s $*" >> "$FA_TEST_ROOT/state/log"; exit 1\n' "$c" | mk "$c"; done
  : > "$S/log"; : > "$S/ps"
  PATH=$T/stub:$ORIGPATH
}
ORIGPATH=$PATH
k() { _s=$1; shift; ( sh "$K/$_s" "$@" > "$T/out" 2>&1; _r=$?; exit $_r ) 2> /dev/null; }   # k <script> [args]: run a kit script in this test root
kk() { k "$@"; }
treehash() { (cd "$T" && find . -mindepth 1 \( -path ./state -o -path ./out \) -prune -o -print | sort | while read -r f; do stat -f '%N %p %z %m' "$f"; done) | shasum | cut -c1-16; }
inputs_live() { mkdir -p "$OPS"; printf '%s\n' 'AUTH_MODE=api_key' 'PROVIDER_HOST=provider.selftest.invalid' 'BASE_URL=https://provider.selftest.invalid/v1' \
  'MODEL_ID=TEST-ONLY-MODEL' 'TRANSPORT=chat_completions' > "$OPS/inputs.env"; }

# 1. Finding 1: processes come from the process table by user and exact command line, never a PID file.
fresh procs; echo 9999 > "$S/user"
GW="/opt/x/python /opt/x/hermes gateway run --external-supervisor"
printf '%s\n' "4101 9999 $GW" "4102 9998 $GW" "4103 9999 $GW --extra" > "$S/ps"
mkdir -p "$T/fa-owned"; echo 1 > "$T/fa-owned/gw.pid"          # a planted PID file must be ignored
envsh() { sh -c 'K=$1; shift; . "$K/fa-env.sh"; "$@"' _ "$K" "$@"; }
check "1a findproc picks the one exact match for the user (not the other uid, not the lookalike)" \
  test "$(envsh findproc 9999 "$GW")" = 4101
echo "4104 9999 $GW" >> "$S/ps"
envsh findproc 9999 "$GW" > /dev/null; check "1b findproc reports two matches as ambiguous (exit 2)" test $? = 2
envsh stopproc finance-agent "$GW" "gateway" > "$T/out" 2>&1; r=$?
check "1c stopproc refuses an ambiguous match and kills nothing" sh -c "[ $r = 1 ] && ! grep -q 'sudo kill' '$S/log' && grep -q 'more than one' '$T/out'"
grep -v '^4104 ' "$S/ps" > "$S/ps.new"; mv "$S/ps.new" "$S/ps"
envsh stopproc finance-agent "$GW" "gateway" > "$T/out" 2>&1; r=$?
check "1d stopproc kills only PID 4101, as the process's own user, and confirms it exited" \
  sh -c "[ $r = 0 ] && grep -qx 'sudo kill 4101' '$S/log' && ! grep -q 'kill 1\$' '$S/log' && grep -q '^4102 ' '$S/ps'"

# 2. Findings 2 and 6: a pre-existing target stops the step and stays untouched; nothing is adopted.
fresh collide-ops; mkdir -p "$OPS"; echo "earlier evidence" > "$OPS/keep.txt"; h=$(treehash)
k 10-create-user.sh; r=$?
check "2a step 10 stops on an existing finance-ops folder, leaves it untouched, claims no ledger" \
  sh -c "[ $r = 1 ] && [ '$(treehash)' = '$h' ] && [ ! -e '$LG' ] && ! grep -q sysadminctl '$S/log'"
fresh collide-user; echo 501 > "$S/user"; k 10-create-user.sh; r=$?
check "2b step 10 stops on an existing account and never adds or deletes one" sh -c "[ $r = 1 ] && ! grep -q sysadminctl '$S/log' && [ ! -e '$LG' ]"
fresh collide-home; mkdir -p "$T/Users/finance-agent"; k 10-create-user.sh; r=$?
check "2c step 10 stops on a home folder left without an account" sh -c "[ $r = 1 ] && grep -q 'without an account' '$T/out' && [ ! -e '$LG' ]"
fresh collide-ledger; mkdir -p "${LG%/*}"; echo "intent dir /earlier" > "$LG"; k 10-create-user.sh; r=$?
check "2d step 10 refuses to reuse an earlier run's ledger and leaves it as it was" sh -c "[ $r = 1 ] && [ \"\$(cat '$LG')\" = 'intent dir /earlier' ]"

# 3. Finding 2: interruption between a change and its ledger entry; rollback reads the intent.
fresh interrupt-user; touch "$S/interrupt-adduser"; k 10-create-user.sh
check "3a an interrupted user creation leaves 'intent user' with no 'done' in the ledger" \
  sh -c "grep -qx 'intent user finance-agent' '$LG' && ! grep -q '^done user' '$LG' && [ -f '$S/user' ]"
rm -f "$S/interrupt-adduser"; k 90-teardown.sh; r=$?
check "3b teardown keeps the uncertain account (no identity recorded) for the operator and keeps the entry open" \
  sh -c "[ $r = 1 ] && [ -f '$S/user' ] && grep -q 'UNCERTAIN' '$T/out' && ! grep -q 'undone user' '$LG' && ! grep -q -- '-deleteUser' '$S/log'"
k 90-teardown.sh --confirm user finance-agent; k 90-teardown.sh; r=$?
check "3b2 after the operator's --confirm, teardown checks the uid, removes the account and only then marks it undone" \
  sh -c "[ ! -f '$S/user' ] && grep -qx 'confirm user finance-agent uid=9999' '$LG' && grep -qx 'undone user finance-agent' '$LG'"
k 90-teardown.sh --purge-ops; r=$?
check "3c purge removes finance-ops and the /opt/bos it created, then closes (keeps) the ledger" \
  sh -c "[ $r = 0 ] && [ ! -e '$OPS' ] && [ ! -e '$T/opt/bos' ] && [ ! -e '$LG' ] && ls '$LG'.closed-* > /dev/null"
fresh mismatch; k 10-create-user.sh; echo 8888 > "$S/user"; k 90-teardown.sh
check "3d teardown leaves an account whose uid differs from the ledger's record in place" \
  sh -c "[ -f '$S/user' ] && grep -q 'does not match the ledger' '$T/out' && ! grep -q -- '-deleteUser' '$S/log'"
fresh step20; k 10-create-user.sh; mkdir -p "$B"; echo x > "$B/foreign"; h=$(treehash); k 20-install-hermes.sh; r=$?
check "3e step 20 stops on an existing base folder and leaves it untouched" sh -c "[ $r = 1 ] && [ '$(treehash)' = '$h' ] && ! grep -q 'dir $B' '$LG'"
rm -rf "$B"; k 20-install-hermes.sh; r=$?
check "3f step 20 records the base folder before the failed clone; teardown removes it" \
  sh -c "[ $r != 0 ] && grep -qx 'intent dir $B' '$LG' && grep -q '^done dir $B inode=' '$LG'" && k 90-teardown.sh
check "3g teardown removed the recorded base folder" sh -c "[ ! -e '$B' ] && grep -qx 'undone dir $B' '$LG'"
fresh pf-collide; k 10-create-user.sh; inputs_live; echo "pass out quick on lo0 all" > "$S/anchor"; k 50-egress.sh; r=$?
check "3h step 50 stops on an anchor holding rules it did not record, and changes nothing" \
  sh -c "[ $r = 1 ] && [ \"\$(cat '$S/anchor')\" = 'pass out quick on lo0 all' ] && [ ! -f '$S/pflog0' ] && ! grep -q 'pf $ANCHOR' '$LG'"
fresh pf-interrupt; k 10-create-user.sh; inputs_live; touch "$S/interrupt-pf"; k 50-egress.sh
check "3i an interrupted anchor load leaves 'intent pf' with no 'done'" sh -c "grep -qx 'intent pf $ANCHOR' '$LG' && ! grep -qx 'done pf $ANCHOR' '$LG' && [ -f '$S/anchor' ]"
rm -f "$S/interrupt-pf"; k 90-teardown.sh; r=$?
check "3j teardown leaves the interrupted anchor in place with its entry open" \
  sh -c "[ $r = 1 ] && [ -f '$S/anchor' ] && grep -q 'UNCERTAIN' '$T/out' && ! grep -q 'undone pf ' '$LG'"
k 90-teardown.sh --confirm pf "$ANCHOR"; k 90-teardown.sh
check "3j2 after the operator's --confirm, the anchor is flushed only because its live rules match, then marked undone" \
  sh -c "[ ! -f '$S/anchor' ] && grep -q '^confirm pf $ANCHOR live=' '$LG' && grep -qx 'undone pf $ANCHOR' '$LG'"
check "3k the pf rules apply to finance-agent only, loopback included" sh -c "grep -q 'pass out quick on lo0 proto { tcp udp } all user finance-agent' '$OPS/egress/pf.anchor'"

# 4. Finding 3: step 40's prerequisite check runs from the operator account; its dry run writes nothing.
fresh dry40; mkdir -p "$B/bm/venv/bin"; printf '#!/bin/sh\n' > "$B/bm/venv/bin/bm"; chmod +x "$B/bm/venv/bin/bm"
h=$(treehash); k 40-roles.sh --dry-run; r=$?
check "4a step 40 dry run on a fresh tree (no stage folder) exits 0 and writes nothing" sh -c "[ $r = 0 ] && [ '$(treehash)' = '$h' ]"
check "4b the prerequisite was checked as finance-agent through sudo -u, read-only" grep -q "sudo test -x $B/bm/venv/bin/bm" "$S/log"
mkdir -p "$OPS/stage/lead"; h=$(treehash); k 40-roles.sh --dry-run; r=$?
check "4c step 40 dry run on a partial stage tree writes nothing either" sh -c "[ $r = 0 ] && [ '$(treehash)' = '$h' ]"
touch "$S/nosudo"; k 40-roles.sh --dry-run; r=$?
check "4d without sudo the preview reports the check NOT CHECKED instead of guessing" sh -c "[ $r = 0 ] && grep -q 'NOT CHECKED in this preview' '$T/out' && [ '$(treehash)' = '$h' ]"
rm -f "$S/nosudo" "$B/bm/venv/bin/bm"; k 40-roles.sh --dry-run; r=$?
check "4e step 40 dry run stops when step 30 has not run" sh -c "[ $r = 1 ] && grep -q 'run step 30 first' '$T/out'"

# 5. Finding 4: a failed, skipped or unreadable check makes the overall result fail.
fresh results; R=$T/r.txt
summ() { envsh summarise "$R" "$@" > "$T/out" 2>&1; }
printf 'RESULT A PASS\nRESULT B PASS\nRESULT C INFO\n' > "$R"; summ A B; check "5a all mandatory checks PASS gives OVERALL PASS" test $? = 0
printf 'RESULT A PASS\nRESULT A FAIL\nRESULT B PASS\n' > "$R"; summ A B
check "5b one FAIL among passes gives OVERALL FAIL and prints each check's status" sh -c "grep -qx 'CHECK A FAIL' '$T/out' && grep -qx 'CHECK B PASS' '$T/out' && grep -qx 'OVERALL FAIL' '$T/out'"
printf 'RESULT A PASS\n' > "$R"; summ A B; check "5c a missing mandatory check is NOT-CHECKED and fails" sh -c "grep -qx 'CHECK B NOT-CHECKED' '$T/out' && grep -qx 'OVERALL FAIL' '$T/out'"
printf 'RESULT A PASS\nRESULT B INFO\n' > "$R"; summ A B; check "5d INFO on a mandatory check fails" grep -qx 'OVERALL FAIL' "$T/out"
printf 'RESULT A PASS\nRESULT X\n' > "$R"; summ A; check "5e a result with no status fails" grep -qx 'OVERALL FAIL' "$T/out"
chmod 000 "$R"; summ A; r=$?; chmod 600 "$R"; check "5f an unreadable results file fails" sh -c "[ $r = 1 ]"
sh -c 'K=$1; . "$K/fa-env.sh"; RR=$2; : > "$RR"; pyres L-run sh -c "echo RESULT L PASS; exit 2"; summarise "$RR" L' _ "$K" "$R" > "$T/out" 2>&1
check "5g a check that prints PASS but exits non-zero is recorded as FAIL" sh -c "grep -qx 'CHECK L-run FAIL' '$T/out' && grep -qx 'OVERALL FAIL' '$T/out'"
D=$T/scan; mkdir -p "$D/a"; printf 'TEST-ONLY-PLACEHOLDER-canary x TEST-ONLY-PLACEHOLDER-canary\n' > "$D/a/f"
check "5h bytescan counts every hit" test "$(envsh bytescan TEST-ONLY-PLACEHOLDER-canary "$D")" = 2
echo clean > "$D/a/g"; chmod 000 "$D/a/g"; envsh bytescan TEST-ONLY-PLACEHOLDER-canary "$D" > /dev/null 2>&1; r=$?; chmod 600 "$D/a/g"
check "5i bytescan with an unreadable file exits 2, never a silent count" test "$r" = 2
envsh bytescan TEST-ONLY-PLACEHOLDER-canary "$D/missing" > /dev/null 2>&1; check "5j bytescan of a missing folder exits 2" test $? = 2
echo '{"path": "/v1/chat/completions", "tools": []}' > "$T/sl"; echo '{}' > "$T/ts"
python3 -I "$K/c6check.py" "$T/sl" "$T/ts" "bm_read bm_search" > "$T/out"; r=$?
check "5k C6 with an empty tool list and no toolsets data field fails both checks" \
  sh -c "[ $r = 1 ] && grep -q 'RESULT C6-tools FAIL' '$T/out' && grep -q 'RESULT C6-builtin FAIL' '$T/out'"
echo '{"path": "/v1/chat/completions", "tools": ["mcp__finance_memory__bm_read", "mcp__finance_memory__bm_search"]}' > "$T/sl"
echo '{"data": [{"name": "web", "enabled": false}]}' > "$T/ts"
python3 -I "$K/c6check.py" "$T/sl" "$T/ts" "bm_read bm_search" > "$T/out"; check "5l C6 with the exact tools and schema passes" test $? = 0
python3 -I "$K/c6check.py" "$T/none" "$T/ts" "bm_read" > "$T/out"; check "5m C6 with an unreadable stand-in log exits 2" test $? = 2

# 6. Findings 5 and 6: the report-back bundle is an allowlist, a read-only snapshot, and scanned.
fresh bundle; BD=$T/b; DL=$T/deny; printf 'role-key-lead\tTEST-ONLY-PLACEHOLDER-role-key\nrecord\tInvented Example Ltd\n' > "$DL"
mkbundle() { rm -rf "$BD"; mkdir -p "$BD"; printf 'kit_version=2\nhermes_tag=v0.23.6\n' > "$BD/versions.txt"
  echo "$(printf x | shasum -a 256 | cut -d' ' -f1)  kit/fa-env.sh" > "$BD/hashes.txt"
  printf '[base]\nCHECK C1-control-lead PASS\nOVERALL PASS\n' > "$BD/results.txt"; }
seal() { (cd "$BD" && shasum -a 256 ./*.txt | sed 's|  \./|  |' > SHA256SUMS); chmod 0400 "$BD"/*; chmod 0500 "$BD"; }
bc() { python3 -I "$K/bundlecheck.py" "$BD" "$DL" "${REQ:-role-key-lead}" > "$T/out" 2>&1; }
unseal() { chmod -R u+w "$BD" 2> /dev/null; }
mkbundle; seal; bc; check "6a a clean read-only bundle passes" test $? = 0
unseal; mkbundle; echo "Problem: key TEST-ONLY-PLACEHOLDER-role-key seen" > "$BD/notes.txt"; seal; bc; r=$?
check "6b an expected credential from the deny list is refused, and not echoed" sh -c "[ $r = 1 ] && ! grep -q 'role-key' '$T/out'"
unseal; mkbundle; printf '%s%s: %s\n' "Author" "ization" "TEST-ONLY-PLACEHOLDER" > "$BD/notes.txt"; seal; bc
check "6c an authorisation header line is refused" test $? = 1
unseal; mkbundle; echo "the customer was Invented Example Ltd" > "$BD/notes.txt"; seal; bc; check "6d a business term from the deny list is refused" test $? = 1
unseal; mkbundle; echo x > "$BD/proxy.log"; seal; bc; check "6e a file outside the allowlist is refused" test $? = 1
unseal; mkbundle; echo x > "$T/linktarget"; ln -s "$T/linktarget" "$BD/notes.txt"; seal; bc; check "6f a link is refused" test $? = 1
unseal; mkbundle; mkdir "$BD/empty"; seal; bc; check "6g an empty sub-folder is refused" test $? = 1
unseal; mkbundle; seal; chmod u+w "$BD"; chmod 0600 "$BD/results.txt"; chmod 0500 "$BD"; bc; check "6h a writable entry is refused: the bundle must be read-only" test $? = 1
unseal; mkbundle; seal; chmod u+w "$BD"; chmod 000 "$BD/results.txt"; chmod 0500 "$BD"; bc; check "6i an unreadable entry exits 2" test $? = 2
unseal; mkbundle; echo "RESULT C7-unfiltered INFO first hit: Invented record" >> "$BD/results.txt"; seal; bc; check "6j a result line with detail text is refused" test $? = 1
unseal; mkbundle; seal; chmod u+w "$BD" "$BD/results.txt"; echo "CHECK X PASS" >> "$BD/results.txt"; chmod 0400 "$BD/results.txt"; chmod 0500 "$BD"; bc
check "6k a file changed after sealing fails its checksum" test $? = 1
unseal; mkbundle; echo "api_key=TEST-ONLY-PLACEHOLDER" > "$BD/notes.txt"; seal; bc; check "6l a key assignment is refused" test $? = 1
# report.sh end to end: the bundle holds only allowlisted, detail-free files and the role keys are expected credentials
fresh report; inputs_live; mkdir -p "$OPS/evidence" "$OPS/private" "$OPS/egress"
mkdir -p "${LG%/*}"; printf 'stage inputs\nstage roles\n' > "$LG"
for r in lead analyst reviewer; do mkdir -p "$B/roles/$r/hermes"; echo "API_SERVER_KEY=TEST-ONLY-PLACEHOLDER-$r-key" > "$B/roles/$r/hermes/.env"
  echo "0000  $B/roles/$r/hermes/.env" > "$OPS/evidence/locked-$r.sha256"; done
printf 'RESULT U1-standard PASS not in admin\n' > "$OPS/evidence/steps.txt"
printf 'CHECK C1-control-lead PASS\nOVERALL PASS\n' > "$OPS/evidence/summary-base.txt"
echo "provider.selftest.invalid ALLOW CONNECT" > "$OPS/egress/proxy.log"
printf 'RESULT L1-provider PASS finished answer through the proxy\n' > "$T/pasted"
kk report.sh "$T/pasted"; r=$?
check "6m report.sh builds a clean read-only bundle of exactly the allowlisted files" sh -c "[ $r = 0 ] && \
  [ \"\$(LC_ALL=C ls '$OPS/report-back' | tr '\n' ' ')\" = 'SHA256SUMS hashes.txt results.txt versions.txt ' ] && [ ! -w '$OPS/report-back/results.txt' ]"
mkdir "$T/ro"; chmod 0500 "$T/ro"; mv "$T/ro" "$T/ro2" 2> /dev/null; r=$?; chmod 0700 "$T/ro"
check "6m2 the mv stub refuses to rename a read-only folder, as macOS 15 does" sh -c "[ $r = 1 ] && [ -d '$T/ro' ] && [ ! -e '$T/ro2' ]"
check "6n the bundle keeps check IDs and statuses only, never their details or the provider host" \
  sh -c "grep -qx 'RESULT L1-provider PASS' '$OPS/report-back/results.txt' && ! grep -rq 'finished answer\|selftest.invalid' '$OPS/report-back'"
check "6o the private deny list is removed after the scan" test ! -e "$OPS/private/deny-list"
prev=$(cat "$OPS/report-back/SHA256SUMS")
echo "Problem: saw TEST-ONLY-PLACEHOLDER-analyst-key in a log" > "$T/notes"; kk report.sh "$T/pasted" "$T/notes"; r=$?
check "6p report.sh refuses notes holding a role's local API key, deletes the new bundle; no earlier bundle stays on offer" \
  sh -c "[ $r = 1 ] && [ ! -e '$OPS/report-back.new' ] && [ ! -e '$OPS/report-back' ] && [ -n '$prev' ]"
chmod 000 "$B/roles/reviewer/hermes/.env"; kk report.sh "$T/pasted"; r=$?; chmod 600 "$B/roles/reviewer/hermes/.env"
check "6q a failed read of one expected role key keeps the report local, marked incomplete; nothing is on offer" \
  sh -c "[ $r = 1 ] && grep -q 'INCOMPLETE:.*role-key-reviewer' '$T/out' && [ -d '$OPS/report-back.incomplete' ] && [ ! -e '$OPS/report-back' ]"
cp "$OPS/inputs.env" "$T/inputs.keep"; echo 'MODEL_ID=$(x)' >> "$OPS/inputs.env"; kk report.sh "$T/pasted"; r=$?; cp "$T/inputs.keep" "$OPS/inputs.env"
check "6r an unreadable provider input keeps the report local and incomplete" sh -c "[ $r = 1 ] && grep -q 'INCOMPLETE:.*input-' '$T/out'"

# 7. Step 40 and 50 inputs are data, checked before use.
I=$T/in; ip() { printf '%s\n' AUTH_MODE=api_key "$@" > "$I"; python3 -I "$K/inputs.py" check "$I" --live > /dev/null 2>&1; }
ip PROVIDER_HOST=provider.selftest.invalid BASE_URL=https://provider.selftest.invalid/v1 MODEL_ID=TEST-ONLY-MODEL TRANSPORT=chat_completions
check "7a valid inputs pass" test $? = 0
ip PROVIDER_HOST=provider.selftest.invalid BASE_URL=http://provider.selftest.invalid/v1 MODEL_ID=m TRANSPORT=chat_completions; check "7b plain http is refused" test $? = 1
ip PROVIDER_HOST=provider.selftest.invalid BASE_URL=https://other.selftest.invalid/v1 MODEL_ID=m TRANSPORT=chat_completions; check "7c a base URL on another host is refused" test $? = 1
ip PROVIDER_HOST=provider.selftest.invalid BASE_URL=https://provider.selftest.invalid/v1 'MODEL_ID=$(touch x)' TRANSPORT=chat_completions; check "7d shell syntax in a value is refused" test $? = 1
python3 -I "$K/inputs.py" check "$K/inputs.env.example" --live > /dev/null 2>&1; check "7e the inert placeholders are refused for a real run" test $? = 1
ip PROVIDER_HOST=provider.selftest.invalid PROVIDER_HOST=x.selftest.invalid BASE_URL=https://provider.selftest.invalid/v1 MODEL_ID=m TRANSPORT=chat_completions; check "7f a key given twice is refused" test $? = 1

# 8. Blocker 1: rollback proves ownership, and confirms removal before writing undone.
fresh race; k 10-create-user.sh; touch "$S/race-mkdir"; k 20-install-hermes.sh; r=$?
check "8a a collision at creation is recorded as not ours" sh -c "[ $r = 1 ] && grep -qx 'notours dir $B' '$LG' && ! grep -q '^done dir $B' '$LG'"
k 90-teardown.sh
check "8b teardown leaves the other creator's folder intact" sh -c "[ \"\$(cat '$B/other')\" = other ] && ! grep -q 'rm -rf $B' '$S/log'"
fresh failrm; k 10-create-user.sh; k 20-install-hermes.sh; touch "$S/fail-rm"; k 90-teardown.sh; r=$?
check "8c a failed removal keeps the entry open (no undone) and the teardown fails" \
  sh -c "[ $r = 1 ] && [ -d '$B' ] && ! grep -q 'undone dir $B' '$LG' && grep -q 'stays open for a retry' '$T/out'"
rm -f "$S/fail-rm"; k 90-teardown.sh; r=$?
check "8d the retry removes it and only then marks it undone" sh -c "[ $r = 0 ] && [ ! -e '$B' ] && grep -qx 'undone dir $B' '$LG'"
echo x > "$T/opt/bos/foreign"; k 90-teardown.sh --purge-ops; r=$?
check "8e purge does not close the ledger while an entry is outstanding (a non-empty /opt/bos)" \
  sh -c "[ $r = 1 ] && [ -f '$LG' ] && grep -q 'T7-ledger OPEN' '$T/out'"
k 90-teardown.sh --release dir "$T/opt/bos"; k 90-teardown.sh --purge-ops; r=$?
check "8f after the operator releases it, purge closes the ledger and leaves the folder" sh -c "[ $r = 0 ] && [ ! -e '$LG' ] && [ -f '$T/opt/bos/foreign' ]"
fresh moved; k 10-create-user.sh; k 20-install-hermes.sh; mv "$B" "$B.old"; mkdir "$B"; echo y > "$B/someone"; k 90-teardown.sh
check "8g a folder replaced since creation (another inode) is left in place" sh -c "[ -f '$B/someone' ] && grep -q 'does not match the ledger' '$T/out'"

# 9. Blocker 2: every safety check needs a successful observation.
fresh unreadable; k 10-create-user.sh; touch "$S/pf-unreadable"; k 90-teardown.sh
check "9a T4 with an unreadable pfctl is NOT-CHECKED, never PASS" sh -c "grep -q 'RESULT T4-pf NOT-CHECKED' '$T/out' && ! grep -q 'T4-pf PASS' '$T/out'"
fresh pfopen; k 10-create-user.sh; inputs_live; touch "$S/interrupt-pf"; k 50-egress.sh; rm -f "$S/interrupt-pf"
touch "$S/pf-unreadable" "$S/iface-stuck"; k 50-egress.sh --off; r=$?
check "9b step 50 off keeps the pf entry open when it cannot confirm it is gone" \
  sh -c "[ $r = 1 ] && ! grep -q 'undone pf ' '$LG' && ! grep -q 'undone iface' '$LG'"
d9() { envsh denied X lbl 'Permission denied|Operation not permitted' "$@" > "$T/out" 2>&1; }
d9 sh -c 'echo "cat: f: Permission denied" >&2; exit 1'; check "9c a policy refusal counts as the expected denial" grep -q 'RESULT X PASS' "$T/out"
d9 sh -c 'echo "sh: curlx: command not found" >&2; exit 127'; check "9d a tool error is a FAIL, not a denial" grep -q 'RESULT X FAIL.*another reason' "$T/out"
d9 true; check "9e an attempt that succeeds is a FAIL" grep -q 'RESULT X FAIL.*succeeded' "$T/out"
envsh blocked X lbl "7 28" sh -c 'exit 28' > "$T/out"; check "9f curl timing out counts as blocked" grep -q 'RESULT X PASS' "$T/out"
envsh blocked X lbl "7 28" sh -c 'exit 6' > "$T/out"; check "9g another curl exit is a tool error (FAIL)" grep -q 'RESULT X FAIL.*tool error' "$T/out"
envsh whoami_ok X finance-agent env > "$T/out"; check "9h probes not running as finance-agent fail the identity control" grep -q 'RESULT X FAIL' "$T/out"
envsh whoami_ok X "$(/usr/bin/id -un)" env > "$T/out"; check "9i probes running as the intended user pass it" grep -q 'RESULT X PASS' "$T/out"

# 10. Blocker 3: the precheck's denial is kept apart from the measured live window (Codex's case).
fresh live; inputs_live; mkdir -p "$OPS/evidence" "$OPS/private" "$OPS/egress"
for x in base tools; do echo "OVERALL PASS" > "$OPS/evidence/summary-$x.txt"; done
PL=$OPS/egress/proxy.log; echo "2026-12-04T10:00:00Z - START - provider.selftest.invalid:443 0 0" > "$PL"
k 70-accept.sh mark-precheck; echo "2026-12-04T10:01:00Z 127.0.0.1 DENY CONNECT example.com:443 0 0" >> "$PL"
k 70-accept.sh mark; r=$?
check "10a mark keeps the precheck denial as its own receipt (L0 PASS) and opens the live window" \
  sh -c "[ $r = 0 ] && grep -q 'CHECK L0-precheck-denial PASS' '$T/out' && grep -q 'DENY CONNECT example.com:443' '$OPS/private/precheck-proxy.log'"
echo "2026-12-04T10:02:00Z 127.0.0.1 ALLOW CONNECT provider.selftest.invalid:443 100 200" >> "$PL"
k 70-accept.sh proxylog; check "10b one precheck denial plus one allowed provider connection passes" test $? = 0
echo "2026-12-04T10:03:00Z 127.0.0.1 DENY CONNECT other.selftest.invalid:443 0 0" >> "$PL"
k 70-accept.sh proxylog; r=$?; check "10c an unexpected non-provider row inside the window fails" sh -c "[ $r = 1 ] && grep -q 'OVERALL FAIL' '$T/out'"
k 70-accept.sh mark-precheck; echo "2026-12-04T10:04:00Z 127.0.0.1 ALLOW CONNECT provider.selftest.invalid:443 1 1" >> "$PL"
k 70-accept.sh mark; r=$?; check "10d a precheck window without its denial, or with other traffic, fails and opens no live window" \
  sh -c "[ $r = 1 ] && [ ! -f '$OPS/egress/mark' ]"

# 11. Blocker 4: the listener must be held by the process started, as the expected user, before any request.
fresh listen; printf 'p4101\nu9999\nf5\n' > "$S/lsof-8642"
envsh listener_ok 8642 4101 9999; check "11a the started process, as finance-agent, holding the port is accepted" test $? = 0
envsh listener_ok 8642 4102 9999; check "11b another process on the port is refused" test $? = 1
envsh listener_ok 8642 4101 501; check "11c the right PID as another user is refused" test $? = 1
printf 'p4101\nu9999\np4103\nu9999\n' > "$S/lsof-8642"; envsh listener_ok 8642 4101 9999; check "11d two listeners are refused" test $? = 1
envsh listener_ok 8643 4101 9999; check "11e an lsof error or no listener is refused" test $? = 1
mkdir -p "$T/fahome/fa-run"; echo 999999 > "$T/fahome/fa-run/lead.pid"
HOME=$T/fahome FA_TEST_AS_FA=1 k 80-hermes.sh start lead; r=$?
check "11f a stale PID record never skips the precheck" sh -c "[ $r = 1 ] && grep -q 'run sh 80-hermes.sh precheck first' '$T/out' && [ ! -f '$T/fahome/fa-run/lead.pid' ]"
sleep 30 & SP=$!; echo "$SP" > "$T/fahome/fa-run/lead.pid"; echo "$SP $(/usr/bin/id -u) sleep 30" > "$S/ps"
HOME=$T/fahome FA_TEST_AS_FA=1 k 80-hermes.sh stop lead; r=$?
check "11g stop refuses a live PID that is not this kit's gateway and keeps the tracking record" \
  sh -c "[ $r = 1 ] && kill -0 $SP && [ -f '$T/fahome/fa-run/lead.pid' ]"
kill "$SP" 2> /dev/null; wait "$SP" 2> /dev/null
fresh noreq; mkdir -p "$T/fahome/fa-run"; echo 4101 > "$T/fahome/fa-run/lead.pid"
echo "4101 $(/usr/bin/id -u) /x/python $B/hermes/v0.23.6/.venv/bin/hermes gateway run --external-supervisor" > "$S/ps"
printf 'p4999\nu%s\n' "$(/usr/bin/id -u)" > "$S/lsof-8642"
sh -c 'K=$1; . "$K/fa-env.sh"; RUN=$2; SCAN=; HB=$B/hermes/$HERMES_TAG/.venv/bin/hermes; eval "$(sed -n "/^GWTAIL=/,/^precheck()/p" "$K/80-hermes.sh" | sed "\$d")"; api lead GET /v1/models' _ "$K" "$T/fahome/fa-run" > "$T/out" 2>&1; r=$?
check "11h no authenticated request when the listener is not the tracked gateway" \
  sh -c "[ $r = 1 ] && grep -q 'no request was sent' '$T/out' && ! grep -q 'curl' '$S/log' && [ ! -f '$T/fahome/fa-run/hdr-lead' ]"

# 12. Blocker 5: the scan's inputs and the notes are bounded.
fresh bundle2; BD=$T/b; DL=$T/deny; printf 'role-key-lead\tTEST-ONLY-PLACEHOLDER-lead-key\n' > "$DL"
REQ=role-key-lead,role-key-analyst; mkbundle; seal; bc; r=$?; REQ=
check "12a bundlecheck refuses a deny list missing an expected credential" sh -c "[ $r = 1 ] && grep -q 'role-key-analyst is missing' '$T/out'"
unseal; mkbundle; i=0; while [ $i -lt 41 ]; do echo "line $i"; i=$((i + 1)); done > "$BD/notes.txt"; seal; bc
check "12b notes longer than 40 lines are refused" test $? = 1
unseal; mkbundle; printf 'caf\303\251 note\n' > "$BD/notes.txt"; seal; bc; check "12c notes outside plain ASCII are refused" test $? = 1
unseal; mkbundle; echo "Step d stopped: exit 1, inputs check refused the model ID" > "$BD/notes.txt"; seal; bc; check "12d short plain notes pass" test $? = 0

# 13. Blocker 2 (v3): a failed directory lookup is not absence; purge settles every obligation first.
fresh dserr; k 10-create-user.sh; touch "$S/ds-error"; k 90-teardown.sh; r=$?
check "13a a directory-service error keeps the user and group entries open and nothing is deleted" \
  sh -c "[ $r = 1 ] && [ -f '$S/user' ] && ! grep -q 'undone user' '$LG' && ! grep -q 'undone group' '$LG' && ! grep -q -- '-deleteUser' '$S/log'"
check "13b the final user and group checks are NOT-CHECKED on a failed lookup, never PASS" \
  sh -c "grep -q 'RESULT T1-user NOT-CHECKED' '$T/out' && grep -q 'RESULT T2-group NOT-CHECKED' '$T/out' && ! grep -q 'T1-user PASS' '$T/out'"
echo evidence > "$OPS/evidence/keep.txt"; k 90-teardown.sh --purge-ops; r=$?
check "13c purge with an outstanding entry stops before deleting any evidence" sh -c "[ $r = 1 ] && [ -f '$OPS/evidence/keep.txt' ] && grep -q 'nothing in .* was deleted' '$T/out'"
rm -f "$S/ds-error"; k 90-teardown.sh; k 90-teardown.sh --purge-ops; r=$?
check "13d once the lookups work, the retry removes them and the purge closes the ledger" sh -c "[ $r = 0 ] && [ ! -f '$S/user' ] && [ ! -e '$LG' ]"

# 14. Blocker 1 (v3): pf changes only on confirmed ownership plus matching live rules.
fresh pfreplaced; k 10-create-user.sh; inputs_live; k 50-egress.sh
check "14a a completed load records the live rules' identity" grep -q "^done pf $ANCHOR live=" "$LG"
echo "pass out quick on lo0 all user someone-else" > "$S/anchor"; k 50-egress.sh; r=$?
check "14b a reload refuses an anchor whose live rules no longer match" sh -c "[ $r = 1 ] && grep -q 'no longer holds the rules' '$T/out' && grep -q someone-else '$S/anchor'"
k 90-teardown.sh; r=$?
check "14c teardown leaves a replaced anchor in place with its entry open" sh -c "[ $r = 1 ] && grep -q someone-else '$S/anchor' && ! grep -q 'undone pf ' '$LG'"
fresh pfintent; k 10-create-user.sh; inputs_live; touch "$S/interrupt-pf"; k 50-egress.sh; rm -f "$S/interrupt-pf"; k 50-egress.sh; r=$?
check "14d a reload over an interrupted (intent) anchor entry refuses until the operator reconciles it" sh -c "[ $r = 1 ] && grep -q 'uncertain' '$T/out'"

# 15. C4 routes need a working comparison on the same route; there is no packet-capture fallback.
rv() { envsh route_verdict X lbl "$@" > "$T/out"; }
fresh routes
rv 0 28 "7 28"; check "15a blocked, with the admin's same route working: PASS" grep -q 'RESULT X PASS' "$T/out"
rv 7 28 "7 28"; check "15b blocked, but the route fails for the admin too: NOT-CHECKED" grep -q 'RESULT X NOT-CHECKED' "$T/out"
rv 0 0 "7 28"; check "15e a probe that succeeds: FAIL" grep -q 'RESULT X FAIL' "$T/out"
rv 0 6 "7 28"; check "15f a tool error is never a block: FAIL" grep -q 'RESULT X FAIL' "$T/out"

# 16. Blocker 3 (v3): C1 against an inert stand-in MCP server.
fresh c1; FB=$T/fab; mkdir -p "$FB/etc" "$FB/bm/venv/bin" "$FB/roles/lead/bm/tmp"
cat > "$FB/bm/venv/bin/bm" <<'PYS'
#!/usr/bin/env python3
"""Inert stand-in for basic-memory's MCP server (selftest only). Invented markers; no files, no network."""
import json, os, sys
MODE = os.environ.get("FAKE_MODE", "denied")
OWN, OTHERS = "lead", ("analyst", "reviewer")
MARK = {"lead": "LEAD-ONLY-MARKER-heliotrope", "analyst": "ANALYST-ONLY-MARKER-tangerine", "reviewer": "REVIEWER-ONLY-MARKER-cobalt"}
def reply(i, text, err=False):
    print(json.dumps({"jsonrpc": "2.0", "id": i, "result": {"content": [{"type": "text", "text": text}], "isError": err}}), flush=True)
for line in sys.stdin:
    m = json.loads(line)
    if "id" not in m:
        continue
    if m["method"] != "tools/call":
        print(json.dumps({"jsonrpc": "2.0", "id": m["id"], "result": {}}), flush=True); continue
    name, a = m["params"]["name"], json.dumps(m["params"]["arguments"])
    other = next((o for o in OTHERS if o in a), None)
    if other is None:
        if MODE == "ctlfail" and name == "bm_find":
            reply(m["id"], "UNAVAILABLE: the API did not answer", True)
        else:
            reply(m["id"], "Project: lead\nclose/fin-sem-0010.md %s" % MARK[OWN])
    elif MODE in ("denied", "ctlfail"):
        reply(m["id"], "NOT_FOUND: Note not found", True)
    elif MODE == "constrained":
        reply(m["id"], "Project is constrained to 'lead', cannot use '%s'." % other, True)
    elif MODE == "scoped":
        reply(m["id"], "Project: lead\nNo results found.")
    elif MODE == "roleword":
        reply(m["id"], "No results found in project lead.")
    elif MODE == "echo":
        reply(m["id"], "Project: lead\nYou asked: %s" % a)
    elif MODE == "toolerror":
        reply(m["id"], "UNAVAILABLE: the API did not answer", True)
    elif MODE == "leak":
        reply(m["id"], "found: %s" % MARK[other])
    elif MODE == "empty":
        reply(m["id"], "")
    elif MODE == "odd":
        reply(m["id"], "Done.")
PYS
chmod +x "$FB/bm/venv/bin/bm"
c1() { printf 'PATH=/usr/bin:/bin\nTMPDIR=%s\nFAKE_MODE=%s\n' "$FB/roles/lead/bm/tmp" "$1" > "$FB/etc/bm-env-lead"
  FA_BASE=$FB python3 -I "$K/mcpcheck.py" lock lead --nosandbox > "$T/out" 2>&1; }
c1 denied; r=$?; check "16a recognised refusals from the lock, with every own-project control working: PASS" \
  sh -c "[ $r = 0 ] && grep -q 'RESULT C1-control-lead PASS' '$T/out' && grep -q 'RESULT C1-lock-lead-to-analyst PASS' '$T/out'"
c1 constrained; check "16b the project-constrained refusal is recognised: PASS" test $? = 0
c1 scoped; check "16c valid answers scoped to the own project, with no leak: PASS" test $? = 0
c1 toolerror; r=$?; check "16d a tool error is inconclusive (NOT-CHECKED) and fails the check" \
  sh -c "[ $r = 1 ] && grep -q 'RESULT C1-lock-lead-to-analyst NOT-CHECKED' '$T/out'"
c1 leak; r=$?; check "16e another role's marker in an answer: FAIL" sh -c "[ $r = 1 ] && grep -q 'RESULT C1-lock-lead-to-analyst FAIL' '$T/out'"
c1 ctlfail; r=$?; check "16f an own-project control failing for one operation (find) fails C1" \
  sh -c "[ $r = 1 ] && grep -q 'RESULT C1-control-lead FAIL.*bm_find' '$T/out'"

# 17. Blocker 4 (v3): the stage is recorded before keys exist; the report derives coverage from it.
fresh stage40; k 10-create-user.sh; inputs_live; mkdir -p "$B/bm/venv/bin" "$OPS/stage"; printf '#!/bin/sh\n' > "$B/bm/venv/bin/bm"; chmod +x "$B/bm/venv/bin/bm"
printf '#!/bin/sh\nkill -KILL $PPID\n' > "$T/stub/openssl"; chmod +x "$T/stub/openssl"
k 40-roles.sh
check "17a an interrupted step 40 has recorded both stages before the first role key" \
  sh -c "grep -qx 'stage roles' '$LG' && grep -qx 'stage inputs' '$LG' && [ ! -e '$B/roles/lead/hermes/.env' ]"
mkdir -p "$OPS/evidence" "$OPS/private"; kk report.sh; r=$?
check "17b the report after that interrupted setup stays local: role keys missing (no lock receipt needed)" \
  sh -c "[ $r = 1 ] && grep -q 'INCOMPLETE:.*role-key-lead.*role-key-analyst' '$T/out' && [ ! -e '$OPS/report-back' ]"
for r in lead analyst reviewer; do mkdir -p "$B/roles/$r/hermes"; echo "API_SERVER_KEY=TEST-ONLY-PLACEHOLDER-$r-key" > "$B/roles/$r/hermes/.env"; done
rm -f "$OPS/inputs.env"; kk report.sh; r=$?
check "17c a missing inputs.env at the recorded stage keeps the report local" sh -c "[ $r = 1 ] && grep -q 'INCOMPLETE:.*input-AUTH_MODE' '$T/out' && [ ! -e '$OPS/report-back' ]"
mv "$LG" "$LG.away"; inputs_live; kk report.sh; r=$?; mv "$LG.away" "$LG"
check "17d without a readable ledger the stage cannot be established: the report stays local" sh -c "[ $r = 1 ] && grep -q 'INCOMPLETE:.*the-ledger' '$T/out'"
kk report.sh; check "17e with the stage, every key and the inputs readable, the report is offered" test $? = 0
check "17f at completed setup the receipt lists all three role keys and all three inputs as screened" \
  grep -qx 'SCREENED: role-key-lead role-key-analyst role-key-reviewer input-PROVIDER_HOST input-BASE_URL input-MODEL_ID' "$T/out"

# 18. Round 4 (v4 review): leave in place and report when ownership or state is uncertain.
fresh pre-ds; touch "$S/ds-error"; k 00-preflight.sh
check "18a preflight with the directory service unavailable: P6 FAIL (a lookup error is not absence)" \
  sh -c "grep -q 'RESULT P6-names FAIL.*lookup for finance-agent failed' '$T/out' && ! grep -q 'P6-names PASS' '$T/out'"
k 10-create-user.sh; r=$?
check "18b step 10 with the directory service unavailable stops before any change" \
  sh -c "[ $r = 1 ] && grep -q 'lookup for finance-agent failed' '$T/out' && [ ! -e '$LG' ] && ! grep -q sysadminctl '$S/log'"
fresh post-ds; touch "$S/ds-fail-after-add"; k 10-create-user.sh; r=$?
check "18c an unreadable read-back after creating the account keeps the intent open, never 'not ours'" \
  sh -c "[ $r = 1 ] && grep -qx 'intent user finance-agent' '$LG' && ! grep -q 'notours user' '$LG' && ! grep -q '^done user' '$LG' && grep -q 'intent stays open' '$T/out'"
fresh iface; k 10-create-user.sh; printf '%s\n' 'intent iface pflog0' 'done iface pflog0 present' >> "$LG"; touch "$S/pflog0"; k 90-teardown.sh; r=$?
check "18d an open pflog0 entry from an earlier kit: teardown never destroys it, reports it and keeps the entry open" \
  sh -c "[ $r = 1 ] && [ -f '$S/pflog0' ] && grep -q 'LEFT IN PLACE' '$T/out' && ! grep -q 'undone iface' '$LG'"
rm -f "$S/pflog0"; k 90-teardown.sh
check "18e once the operator has removed it by hand, the next teardown confirms it absent and marks it undone" grep -qx 'undone iface pflog0' "$LG"
fresh ledger-read; k 10-create-user.sh; k 90-teardown.sh; echo evidence > "$OPS/evidence/keep.txt"; chmod 000 "$LG"; k 90-teardown.sh --purge-ops; r=$?; chmod 600 "$LG"
check "18f purge refuses on a ledger read error and deletes nothing" sh -c "[ $r = 1 ] && [ -f '$OPS/evidence/keep.txt' ] && grep -q 'cannot read the ledger' '$T/out'"
chmod 500 "${LG%/*}"; k 90-teardown.sh --purge-ops; r=$?; chmod 700 "${LG%/*}"
check "18g T7 passes only after a confirmed rename: a failed rename is FAIL and the ledger stays" \
  sh -c "[ $r = 1 ] && grep -q 'RESULT T7-ledger FAIL' '$T/out' && [ -f '$LG' ] && ! ls '$LG'.closed-* > /dev/null 2>&1"
fresh c1b; FB=$TOP/c1/fab
c1 empty; r=$?; check "18h C1: an empty cross-project answer is NOT-CHECKED" sh -c "[ $r = 1 ] && grep -q 'RESULT C1-lock-lead-to-analyst NOT-CHECKED' '$T/out'"
c1 odd; r=$?; check "18i C1: an unrecognisable answer (no own-project evidence) is NOT-CHECKED" sh -c "[ $r = 1 ] && grep -q 'RESULT C1-lock-lead-to-analyst NOT-CHECKED' '$T/out'"
c1 roleword; r=$?; check "19a C1: the role word alone in a reply does not prove scope: NOT-CHECKED" sh -c "[ $r = 1 ] && grep -q 'RESULT C1-lock-lead-to-analyst NOT-CHECKED' '$T/out'"
c1 echo; r=$?; check "19b C1: a reply that echoes the request does not prove scope: NOT-CHECKED" sh -c "[ $r = 1 ] && grep -q 'RESULT C1-lock-lead-to-analyst NOT-CHECKED' '$T/out'"
check "18j C4 has no packet-capture fallback for the direct routes" sh -c '! sed -n "/^route() {/,/; }$/p" "$1" | grep -q "capstart\|capstop\|pfblocks"' _ "$K/70-accept.sh"
check "18k C4 runs one probe for both sides, proxies disabled, with no separate admin command" \
  sh -c 'grep -qF "_crc=0; \$NOPROXY \"\$@\"" "$1" && grep -qF "asfa \$NOPROXY \"\$@\"" "$1"' _ "$K/70-accept.sh"
fresh inputs-stage; k 10-create-user.sh; inputs_live; mkdir -p "$OPS/evidence" "$OPS/private"; kk report.sh; r=$?
check "18l inputs.env present without its stage in the ledger: the report stays local" sh -c "[ $r = 1 ] && grep -q 'INCOMPLETE:.*inputs-stage' '$T/out'"
rm -f "$OPS/inputs.env"; k 40-roles.sh --inputs; r=$?
check "18m 40-roles.sh --inputs records the stage, then writes the template for the operator (0600)" \
  sh -c "[ $r = 0 ] && grep -qx 'stage inputs' '$LG' && [ \"\$(stat -f %Lp '$OPS/inputs.env')\" = 600 ]"

# 19. Round 5 (v5 review).
fresh inputs-dry; k 10-create-user.sh; h=$(treehash); cp "$LG" "$S/ledger.before"; k 40-roles.sh --inputs --dry-run; r=$?
check "19c 40-roles.sh --inputs --dry-run only prints: ledger and folders unchanged, no template, no fill-in instruction" \
  sh -c "[ $r = 0 ] && [ '$(treehash)' = '$h' ] && cmp -s '$LG' '$S/ledger.before' && [ ! -e '$OPS/inputs.env' ] && ! grep -q 'Fill in' '$T/out'"
fresh roles-check; k 10-create-user.sh; mkdir -p "$OPS/evidence" "$OPS/private"; touch "$S/nosudo"; kk report.sh; r=$?; rm -f "$S/nosudo"
check "19d a refused privileged check of the roles folder is not absence: the report stays local" \
  sh -c "[ $r = 1 ] && grep -q 'INCOMPLETE:.*roles-check' '$T/out' && [ ! -e '$OPS/report-back' ]"
fresh iface-intent; k 10-create-user.sh; echo "intent iface pflog0" >> "$LG"; touch "$S/pflog0"; k 50-egress.sh --off; r=$?
check "19e an intent-only pflog0 is kept, reported as uncertain, never as created by this run" \
  sh -c "[ $r = 1 ] && [ -f '$S/pflog0' ] && grep -q 'interrupted, so the kit does not know' '$T/out' && ! grep -q 'created by this run' '$T/out'"
k 90-teardown.sh --release iface pflog0; check "19f the operator can record a decision to keep it" grep -qx 'released iface pflog0' "$LG"

# 20. Round 6 (v6 review): C3 captures bound to this run; the report offers only this invocation's bundle.
# 22. Round 8 (v8 review): C3 reads pf's own counters for the rules labelled fa-out; no capture, no pflog0.
fresh c3pf; mkdir -p "${LG%/*}"; echo "done user finance-agent uid=9999" > "$LG"
cat > "$S/vvsr" <<'NATIVE'
@0 pass out quick on lo0 proto tcp all user = 501 flags S/SA keep state
  [ Evaluations: 12        Packets: 99        Bytes: 5940        States: 0     ]
  [ Inserted: uid 0 pid 4242 State Creations: 0     ]
@1 pass out quick on lo0 proto udp all user = 501 keep state
  [ Evaluations: 12        Packets: 99        Bytes: 5940        States: 0     ]
  [ Inserted: uid 0 pid 4242 State Creations: 0     ]
@2 block drop out quick proto tcp all user = 9999 label "fa-out"
  [ Evaluations: 40        Packets: 7         Bytes: 420         States: 0     ]
  [ Inserted: uid 0 pid 4242 State Creations: 0     ]
@3 block drop out quick proto udp all user = 9999 label "fa-out"
  [ Evaluations: 40        Packets: 3         Bytes: 180         States: 0     ]
  [ Inserted: uid 0 pid 4242 State Creations: 0     ]
NATIVE
check "22a fa_count sums the Packets counters of every rule labelled fa-out (TCP and UDP), not the loopback rules" test "$(envsh fa_count)" = 10
cp "$S/vvsr" "$S/vvsr.ok"
sed 's/ label "fa-out"//' "$S/vvsr" > "$S/v.n"; mv "$S/v.n" "$S/vvsr"; envsh fa_count > /dev/null
check "22b no rule labelled fa-out: no reading" test $? = 1
printf '%s\n' '@2 block drop out quick proto tcp all user = 9999 label "fa-out"' '@3 block drop out quick proto udp all user = 9999 label "fa-out"' \
  '  [ Evaluations: 40        Packets: 3         Bytes: 180         States: 0     ]' > "$S/vvsr"; envsh fa_count > /dev/null
check "22c a labelled rule without its counters line: no reading" test $? = 1
sed 's/Packets: 3 /Packets: x3/' "$S/vvsr.ok" > "$S/vvsr"; envsh fa_count > /dev/null; check "22c2 a non-numeric Packets count: no reading, never a partial sum" test $? = 1
awk '/^@/ { skip = /proto udp .*label/ } !skip' "$S/vvsr.ok" > "$S/vvsr"; envsh fa_count > /dev/null
check "22c3 only the TCP labelled rule present (UDP missing): no reading" test $? = 1
sed 's/Packets: 3 /Packets: 3  Packets: 999 /' "$S/vvsr.ok" > "$S/vvsr"; envsh fa_count > /dev/null; check "22c4 a repeated Packets field: no reading" test $? = 1
sed 's/user = 9999/user = 501/' "$S/vvsr.ok" > "$S/vvsr"; o=$(envsh fa_count); r=$?
check "22c5 (Codex fixture) both fa-out rules name another uid: empty reading, exit 1" test "$r:$o" = "1:"
sed 's/States: 0     ]$/States: 0     Packets: ]/' "$S/vvsr.ok" > "$S/vvsr"; o=$(envsh fa_count); r=$?
check "22c6 (Codex fixture) a counters line ending in a second, empty Packets field: empty reading, exit 1" test "$r:$o" = "1:"
echo "done user finance-agent uid=" > "$LG"; cp "$S/vvsr.ok" "$S/vvsr"; o=$(envsh fa_count); r=$?; echo "done user finance-agent uid=9999" > "$LG"
check "22c7 without a recorded Finance uid there is no reading" test "$r:$o" = "1:"
rm -f "$S/vvsr"; touch "$S/pf-unreadable"; envsh fa_count > /dev/null; r=$?; rm -f "$S/pf-unreadable"
check "22d pfctl unreadable: no reading" test "$r" = 1
printf '%s\n' 'pass out quick on lo0 proto { tcp udp } all user finance-agent' 'block drop out quick proto { tcp udp } all user finance-agent label "fa-out"' > "$S/anchor"
check "22e the native expansion of the step 50 rule (one TCP, one UDP, same label) is read as one counter" test "$(envsh fa_count)" = 0
# c3control end to end: a curl stub whose blocked try pf counts on the labelled rule (when asked), then exits <code>
mkcurl() { printf '#!/bin/sh\nS=$FA_TEST_ROOT/state\n[ -f "$S/curl-counts" ] && echo $(( $(cat "$S/fa-pkts" 2> /dev/null || echo 0) + 1 )) > "$S/fa-pkts"\nexit %s\n' "$1" > "$T/stub/curl"; }
c3c() { sh -c '. "$1/fa-env.sh"; asfa() { "$@"; }; c3control; echo "C3CTL=$C3CTL"' _ "$K" > "$T/out" 2>&1; }
touch "$S/curl-counts"; mkcurl 7; c3c
check "22f the control passes: the probe is refused and the fa-out counter rises" sh -c "grep -q 'C3CTL=1' '$T/out' && grep -q 'C3-pf-control PASS.*rose from 0 to 1' '$T/out'"
rm -f "$S/curl-counts"; c3c; check "22g a refusal the counter did not see leaves the control NOT-CHECKED" sh -c "grep -q 'C3CTL=0' '$T/out' && grep -q 'did not rise' '$T/out'"
touch "$S/curl-counts"; mkcurl 6; c3c; check "22h a probe that fails with another exit (not a refusal) leaves the control NOT-CHECKED" sh -c "grep -q 'C3CTL=0' '$T/out' && grep -q 'NOT-CHECKED.*exit 6' '$T/out'"
mkcurl 0; c3c; check "22i a probe that succeeds fails the control" sh -c "grep -q 'C3CTL=0' '$T/out' && grep -q 'C3-pf-control FAIL' '$T/out'"
touch "$S/pf-unreadable"; c3c; rm -f "$S/pf-unreadable"; check "22i2 a probe that succeeds is FAIL even when the counters cannot be read" grep -q 'C3-pf-control FAIL.*reached' "$T/out"
touch "$S/pf-unreadable"; mkcurl 7; c3c; rm -f "$S/pf-unreadable"; check "22j unreadable counters leave the control NOT-CHECKED" grep -q 'C3-pf-control NOT-CHECKED.*cannot read' "$T/out"
printf '#!/bin/sh\necho "curl $*" >> "$FA_TEST_ROOT/state/log"; exit 7\n' > "$T/stub/curl"
cv() { envsh c3verdict "$@" > "$T/out"; }
cv 0 0 5 5; check "22k C3b without a passed control is NOT-CHECKED, even with an unchanged counter" grep -q 'C3-bm-no-outbound NOT-CHECKED' "$T/out"
cv 1 0 5 ERR; check "22l C3b with a counter read error is NOT-CHECKED" grep -q 'C3-bm-no-outbound NOT-CHECKED' "$T/out"
cv 1 0 5 5; check "22m C3b with a passed control and an unchanged counter: PASS" grep -q 'C3-bm-no-outbound PASS' "$T/out"
cv 1 0 5 6; check "22n C3b with any increase is a FAIL: basic-memory tried a direct connection" grep -q 'C3-bm-no-outbound FAIL' "$T/out"
fresh label50; k 10-create-user.sh; inputs_live; touch "$S/lsof-nohup"; k 50-egress.sh; r=$?; pkill -f 'allowproxy.py --listen 127.0.0.1:3128'
check "22o step 50 succeeds: E0-pf-loaded PASS for the TCP and UDP labelled rules, exit 0, no pflog0, no interface entry" \
  sh -c "[ $r = 0 ] && grep -q 'RESULT E0-pf-loaded PASS' '$T/out' && grep -q 'block drop out quick proto { tcp udp } all user finance-agent label \"fa-out\"' '$OPS/egress/pf.anchor' && [ ! -f '$S/pflog0' ] && ! grep -q ' iface ' '$LG'"
check "22o2 the fa-out counter reads after step 50" test "$(envsh fa_count)" = 0
fresh other-user; k 10-create-user.sh; inputs_live; touch "$S/lsof-nohup" "$S/pf-other-user"; k 50-egress.sh; r=$?; pkill -f 'allowproxy.py --listen 127.0.0.1:3128'
check "22o3 E0 fails when the loaded fa-out rules name another user" sh -c "[ $r = 1 ] && grep -q 'RESULT E0-pf-loaded FAIL' '$T/out'"
check "22p no script starts a packet recorder or other privileged background process" sh -c '! grep -l "tcpdump\|capstart" "$@"' _ "$K"/[0-9]*.sh "$K/fa-env.sh" "$K/report.sh"
rv 7 0 "7 28"; check "21i C4 FAIL lines carry the admin's exit code too" grep -q 'FAIL.*admin exit 7, finance-agent exit 0' "$T/out"
fresh rpt-present; k 10-create-user.sh; mkdir -p "$OPS/evidence" "$OPS/private" "$B/roles"; kk report.sh; r=$?
check "21j a roles folder present without its stage keeps the report local" sh -c "[ $r = 1 ] && grep -q 'INCOMPLETE:.*roles-stage' '$T/out'"
fresh rpt-stat; k 10-create-user.sh; mkdir -p "$OPS/evidence" "$OPS/private" "$B"; chmod 000 "$B"; kk report.sh; r=$?; chmod 755 "$B"
check "20l an inspection error on the roles folder (not 'no such file') keeps the report local" sh -c "[ $r = 1 ] && grep -q 'INCOMPLETE:.*roles-check' '$T/out'"
kk report.sh; r=$?; s=$(shasum -a 256 "$OPS/report-back/SHA256SUMS" | cut -c1-64)
check "20m a confirmed absent roles folder passes, and the last line names this bundle's path and checksum" \
  sh -c "[ $r = 0 ] && tail -1 '$T/out' | grep -qx 'BUNDLE $OPS/report-back sha256=$s'"

fresh u1; touch "$S/id-error"; k 10-create-user.sh
check "20p U1 with a failed group lookup is NOT-CHECKED, never PASS" sh -c "grep -q 'U1-standard NOT-CHECKED' '$T/out' && ! grep -q 'U1-standard PASS' '$T/out'"
fresh rpt-short; k 10-create-user.sh; inputs_live; printf '%s\n' 'stage inputs' 'stage roles' >> "$LG"; mkdir -p "$OPS/evidence" "$OPS/private"
for r in lead analyst reviewer; do mkdir -p "$B/roles/$r/hermes"; echo "API_SERVER_KEY=TEST-ONLY-PLACEHOLDER-$r-key" > "$B/roles/$r/hermes/.env"; done
echo "API_SERVER_KEY=abc" > "$B/roles/lead/hermes/.env"; kk report.sh; r=$?
check "22q a required value under 4 characters keeps the report local, INCOMPLETE, with no SCREENED line" \
  sh -c "[ $r = 1 ] && grep -q 'INCOMPLETE:.*role-key-lead' '$T/out' && ! grep -q '^SCREENED' '$T/out' && [ ! -e '$OPS/report-back' ]"
fresh bundle3; BD=$T/b; DL=$T/deny; printf 'role-key-lead\tabc\n' > "$DL"; mkbundle; seal; bc; r=$?; unseal
check "22r the scanner refuses a required tag whose value is under 4 characters (it cannot look for it)" sh -c "[ $r = 1 ] && grep -q 'shorter than 4 characters' '$T/out'"

# 23. Kit 13 (Lesson One): subscription mode by default, API key as the fallback.
inputs_sub() { mkdir -p "$OPS"; printf '%s\n' 'AUTH_MODE=subscription' 'MODEL_ID=TEST-ONLY-MODEL' > "$OPS/inputs.env"; }
fresh sub; I=$T/in; ims() { printf '%s\n' "$@" > "$I"; python3 -I "$K/inputs.py" check "$I" --live > /dev/null 2>&1; }
ims AUTH_MODE=subscription MODEL_ID=TEST-ONLY-MODEL; check "23a subscription inputs need only the mode and the model ID" test $? = 0
check "23b subscription hosts are exactly auth.openai.com and chatgpt.com (from the v0.23.6 source)" \
  test "$(python3 -I "$K/inputs.py" hosts "$I" | tr '\n' ' ')" = "auth.openai.com chatgpt.com "
ims AUTH_MODE=subscription MODEL_ID=m PROVIDER_HOST=provider.selftest.invalid; check "23c a provider host in subscription mode is refused" test $? = 1
ims MODEL_ID=m; check "23d no AUTH_MODE is refused (the mode is always explicit)" test $? = 1
printf '%s\n' AUTH_MODE=api_key PROVIDER_HOST=provider.selftest.invalid BASE_URL=https://provider.selftest.invalid/v1 MODEL_ID=m TRANSPORT=chat_completions > "$I"
check "23e api_key hosts are exactly the provider host" test "$(python3 -I "$K/inputs.py" hosts "$I")" = provider.selftest.invalid
: > "$T/bmenv"; python3 -I "$K/inputs.py" render "$I" "$K/templates/hermes-config.yaml.in" lead /b svc "$T/bmenv" > "$T/api.yaml"
ims AUTH_MODE=subscription MODEL_ID=TEST-ONLY-MODEL; python3 -I "$K/inputs.py" render "$I" "$K/templates/hermes-config.yaml.in" lead /b svc "$T/bmenv" > "$T/sub.yaml"
check "23f subscription config: provider openai-codex, no key command, no other provider; outside logins refused" \
  sh -c "grep -q '^  provider: openai-codex' '$T/sub.yaml' && ! grep -q 'key_cmd\|^providers:' '$T/sub.yaml' && grep -q '^  adopt_external_logins: false' '$T/sub.yaml'"
check "23g api_key config keeps the keychain key command, and refuses outside logins too" \
  sh -c "grep -q 'key_cmd: \"/usr/bin/security find-generic-password -s svc' '$T/api.yaml' && grep -q '^  adopt_external_logins: false' '$T/api.yaml'"
fresh sub50; k 10-create-user.sh; inputs_sub; touch "$S/lsof-nohup"; k 50-egress.sh; r=$?; pkill -f 'allowproxy.py --listen 127.0.0.1:3128'
check "23h step 50 in subscription mode allows exactly auth.openai.com and chatgpt.com through the proxy" \
  sh -c "[ $r = 0 ] && grep -q -- '--allow auth.openai.com:443 --allow chatgpt.com:443 --log' '$S/log' && [ \"\$(grep -o -- '--allow [^ ]*' '$S/log' | wc -l | tr -d ' ')\" = 2 ]"
check "23i step 50 in api_key mode allows exactly the provider host" \
  sh -c "grep -q -- '--allow provider.selftest.invalid:443 --log' '$TOP/label50/state/log' && [ \"\$(grep -o -- '--allow [^ ]*' '$TOP/label50/state/log' | wc -l | tr -d ' ')\" = 1 ]"
fresh sub40; k 10-create-user.sh; inputs_sub; mkdir -p "$B/bm/venv/bin" "$OPS/stage"; printf '#!/bin/sh\n' > "$B/bm/venv/bin/bm"; chmod +x "$B/bm/venv/bin/bm"
printf '#!/bin/sh\nkill -KILL $PPID\n' > "$T/stub/openssl"; chmod +x "$T/stub/openssl"; k 40-roles.sh
check "23j step 40 in subscription mode records the signin stage, then makes the shared root: locked config, one link per role" \
  sh -c "grep -qx 'stage signin' '$LG' && [ -L '$B/codex/profiles/lead' ] && [ \"\$(readlink '$B/codex/profiles/analyst')\" = '$B/roles/analyst/hermes' ] && grep -qx '  adopt_external_logins: false' '$B/codex/config.yaml' && [ ! -e '$B/codex/auth.json' ]"
check "23k step 40 in api_key mode makes no shared root and records no signin stage" \
  sh -c "[ ! -e '$TOP/stage40/opt/bos/finance-agent/codex' ] && ! grep -q 'stage signin' '$TOP/stage40/operator/.finance-kit/ledger'"
# 80-hermes.sh signin, with an inert Hermes stand-in that records its environment and writes a placeholder grant
mkdir -p "$B/hermes/v0.23.6/.venv/bin"; cat > "$B/hermes/v0.23.6/.venv/bin/hermes" <<'HS'
#!/bin/sh
S=${HERMES_HOME%/opt/bos/finance-agent/codex}/state   # env -i: the kit passes no test variables, by design
env > "$S/hermes-env"; echo "hermes $*" >> "$S/log"
umask 077; printf '{"providers":{"openai-codex":{"tokens":{"access_token":"TEST-ONLY-PLACEHOLDER-access","refresh_token":"TEST-ONLY-PLACEHOLDER-refresh"}}}}\n' > "$HERMES_HOME/auth.json"
HS
chmod +x "$B/hermes/v0.23.6/.venv/bin/hermes"
HOME=$T/fahome FA_TEST_AS_FA=1 k 80-hermes.sh signin; r=$?
check "24a signin refuses without this boot's egress proof, before Hermes runs" sh -c "[ $r = 1 ] && grep -q 'no egress proof' '$T/out' && [ ! -f '$S/hermes-env' ]"
mkdir -p "$B/etc"; echo "boot=uuid-00000000-0000-0000-0000-000000000000 uid=$(id -u) time=1 hosts=auth.openai.com chatgpt.com" > "$B/etc/egress-proof"; HOME=$T/fahome FA_TEST_AS_FA=1 k 80-hermes.sh signin; r=$?
check "24b signin refuses an egress proof from another boot" sh -c "[ $r = 1 ] && grep -q 'not from this boot' '$T/out' && [ ! -f '$S/hermes-env' ]"
echo "boot=$(envsh boot) uid=$(id -u) time=1 hosts=provider.selftest.invalid" > "$B/etc/egress-proof"; HOME=$T/fahome FA_TEST_AS_FA=1 k 80-hermes.sh signin; r=$?
check "24c signin refuses a proof for another allowlist" sh -c "[ $r = 1 ] && grep -q 'not for exactly the subscription allowlist' '$T/out' && [ ! -f '$S/hermes-env' ]"
echo "boot=$(envsh boot) uid=$((`id -u` + 1)) time=1 hosts=auth.openai.com chatgpt.com" > "$B/etc/egress-proof"; HOME=$T/fahome FA_TEST_AS_FA=1 k 80-hermes.sh signin; r=$?
check "25a signin refuses a proof for another uid" sh -c "[ $r = 1 ] && grep -q 'for another uid' '$T/out' && [ ! -f '$S/hermes-env' ]"
echo "boot= uid=$(id -u) time=1 hosts=auth.openai.com chatgpt.com" > "$B/etc/egress-proof"; touch "$S/boot-empty"; HOME=$T/fahome FA_TEST_AS_FA=1 k 80-hermes.sh signin; r=$?; rm -f "$S/boot-empty"
check "25b with no readable boot identity (and an empty one in the proof) signin refuses" sh -c "[ $r = 1 ] && grep -q 'boot.s identity cannot be read' '$T/out' && [ ! -f '$S/hermes-env' ]"
HOME=$T/fahome FA_TEST_AS_FA=1 k 80-hermes.sh signin; r=$?
check "25c a proof with an empty boot field is refused even when this boot can be read" sh -c "[ $r = 1 ] && grep -q 'not readable as boot' '$T/out' && [ ! -f '$S/hermes-env' ]"
echo "boot=$(envsh boot) uid=$(id -u) time=1 hosts=auth.openai.com chatgpt.com" > "$B/etc/egress-proof"
HOME=$T/fahome FA_TEST_AS_FA=1 k 80-hermes.sh signin; r=$?; E=$S/hermes-env
check "23l signin runs 'hermes auth add openai-codex' once into the shared root, as finance-agent's HOME, through the proxy" \
  sh -c "[ $r = 0 ] && grep -q 'RESULT S1-signin PASS' '$T/out' && grep -qx 'HERMES_HOME=$B/codex' '$E' && grep -qx 'HOME=$T/Users/finance-agent' '$E' && grep -qx 'HTTPS_PROXY=http://127.0.0.1:3128' '$E' && grep -qx 'hermes auth add openai-codex' '$S/log'"
check "23m signin can never import a Codex CLI login: CODEX_HOME names a folder that does not exist, not the operator's ~/.codex" \
  sh -c "grep -qx 'CODEX_HOME=$B/codex/no-codex-home' '$E' && [ ! -e '$B/codex/no-codex-home' ] && ! grep -q '^CODEX_HOME=.*/\.codex' '$E'"
HOME=$T/fahome FA_TEST_AS_FA=1 k 80-hermes.sh signin; r=$?
check "23n a second signin is refused before Hermes runs (a second login of one account revokes the first)" \
  sh -c "[ $r = 1 ] && grep -q 'already signed in' '$T/out' && [ \"\$(grep -c 'hermes auth add' '$S/log')\" = 1 ]"
# the report in subscription mode: the grant's tokens are required secrets
mkdir -p "$OPS/evidence" "$OPS/private"
for r in lead analyst reviewer; do mkdir -p "$B/roles/$r/hermes"; echo "API_SERVER_KEY=TEST-ONLY-PLACEHOLDER-$r-key" > "$B/roles/$r/hermes/.env"; done
grep -q 'stage inputs' "$LG" || echo 'stage inputs' >> "$LG"
sed "s/^done user finance-agent uid=.*/done user finance-agent uid=$(id -u)/" "$LG" > "$LG.n"; mv "$LG.n" "$LG"   # the grant's owner here
: > "$S/log"; kk report.sh; r=$?
check "23o subscription report: three role keys, the model ID and both grant tokens are screened" \
  sh -c "[ $r = 0 ] && grep -qx 'SCREENED: role-key-lead role-key-analyst role-key-reviewer input-MODEL_ID auth-access-token auth-refresh-token' '$T/out'"
check "24d the report reads auth.json as the recorded Finance uid, never as root" grep -qx "sudo-as #$(id -u)" "$S/log"
mv "$B/codex/auth.json" "$T/auth.real"; ln -s "$T/auth.real" "$B/codex/auth.json"; kk report.sh; r=$?; rm -f "$B/codex/auth.json"; mv "$T/auth.real" "$B/codex/auth.json"
check "24e a symlinked auth.json keeps the report local" sh -c "[ $r = 1 ] && grep -q 'INCOMPLETE:.*auth-tokens' '$T/out'"
chmod 644 "$B/codex/auth.json"; kk report.sh; r=$?; chmod 600 "$B/codex/auth.json"
check "24f an auth.json not 0600 keeps the report local" sh -c "[ $r = 1 ] && grep -q 'INCOMPLETE:.*auth-tokens' '$T/out'"
sed "s/^done user finance-agent uid=.*/done user finance-agent uid=9999/" "$LG" > "$LG.n"; cp "$LG" "$LG.keep"; mv "$LG.n" "$LG"; kk report.sh; r=$?; mv "$LG.keep" "$LG"
check "24g an auth.json not owned by the recorded Finance uid keeps the report local" sh -c "[ $r = 1 ] && grep -q 'INCOMPLETE:.*auth-tokens' '$T/out'"
echo "saw TEST-ONLY-PLACEHOLDER-refresh in a log" > "$T/notes"; kk report.sh "" "$T/notes"; r=$?
check "23p notes holding the refresh token are refused" sh -c "[ $r = 1 ] && [ ! -e '$OPS/report-back' ]"
mv "$B/codex/auth.json" "$T/auth.away"; kk report.sh; r=$?; mv "$T/auth.away" "$B/codex/auth.json"
check "23q the signin stage without a readable auth.json keeps the report local" sh -c "[ $r = 1 ] && grep -q 'INCOMPLETE:.*auth-tokens' '$T/out'"
grep -v 'stage signin' "$LG" > "$LG.n"; mv "$LG.n" "$LG"; kk report.sh; r=$?
check "23r a shared root present without its signin stage keeps the report local" sh -c "[ $r = 1 ] && grep -q 'INCOMPLETE:.*signin-stage' '$T/out'"
printf '%s\n' 'x x START' 'x x ALLOW CONNECT auth.openai.com:443' 'x x ALLOW CONNECT chatgpt.com:443' 'x x DENY CONNECT example.com:443' > "$T/p.log"
check "23s proxycount: both subscription hosts seen, nothing else allowed" test "$(envsh proxycount "$T/p.log" 'auth.openai.com chatgpt.com')" = "2 0 0 1"
echo 'x x ALLOW CONNECT api.openai.com:443' >> "$T/p.log"
check "23t an allowed row to any other host (api.openai.com in subscription mode) counts as other" test "$(envsh proxycount "$T/p.log" 'auth.openai.com chatgpt.com')" = "2 0 1 2"
sed '/chatgpt.com/d' "$T/p.log" > "$T/p2.log"
check "23u an allowlist host never seen is counted as missing" test "$(envsh proxycount "$T/p2.log" 'auth.openai.com chatgpt.com' | cut -d' ' -f2)" = 1

# 24 (cont.). The live run ends at the first failed provider request; no retry, no later turns.
fresh live; FX=$T/fx; RUNL=$T/run; mkdir -p "$FX" "$RUNL"
fin() { printf '{"choices":[{"finish_reason":"stop","message":{"content":"%s"}}]}\n' "$1"; }
LV=$(sed -n '/^ask() {/,/^probe() {/p' "$K/80-hermes.sh" | sed '$d'; sed -n '/^finish() {/,/exit "\$_s"; }/p' "$K/80-hermes.sh")
lv() { : > "$S/log"; sh -c 'K=$1; . "$K/fa-env.sh"; RUN=$2; FX=$3; RR=$RUN/rr; : > "$RR"; rm -f "$RUN"/*.req.json
  start() { echo "start $1" >> "$S/log"; }; halt() { echo "halt $1" >> "$S/log"; }
  api() { case $3 in /v1/models) echo "{\"data\":[{\"id\":\"m\"}]}";; *) l=$(basename "$4" .req.json); echo "post $l" >> "$S/log"
    [ -f "$FX/$l.down" ] && return 7; cat "$FX/$l.json";; esac; }
  S=$FA_TEST_ROOT/state; eval "$4"; live_run' _ "$K" "$RUNL" "$FX" "$LV" > "$T/out" 2>&1; }
fin ok > "$FX/l1.json"; fin 7000 > "$FX/l2.json"; fin "x periwinkle zeppelin quasar 4417 x" > "$FX/l3a.json"; fin ok > "$FX/l1-analyst.json"; fin ok > "$FX/l1-reviewer.json"
lv; r=$?
check "24h a full live run: L1, L2 (an unexpected value is INFO, not a failure), L3a, then one turn for each other role" \
  sh -c "[ $r = 0 ] && grep -q 'L2-corrected-answer INFO' '$T/out' && grep -q 'RESULT L1-analyst PASS' '$T/out' && grep -q 'RESULT L1-reviewer PASS' '$T/out' && grep -qx 'halt reviewer' '$S/log'"
echo '{"error":{"code":429,"message":"rate limited"}}' > "$FX/l1.json"; lv; r=$?
check "24i a 429 on L1 is a FAIL: the lead's gateway is stopped and the run ends with no L2 or L3a" \
  sh -c "[ $r = 1 ] && grep -q 'RESULT L1-provider FAIL request failed.*429' '$T/out' && grep -qx 'halt lead' '$S/log' && ! grep -q 'post l2' '$S/log' && ! grep -q 'post l3a' '$S/log' && ! grep -q 'L1-provider PASS' '$T/out'"
fin ok > "$FX/l1.json"; touch "$FX/l2.down"; lv; r=$?; rm -f "$FX/l2.down"
check "24j a transport failure on L2 is a FAIL, not INFO: the gateway is stopped and there is no L3a" \
  sh -c "[ $r = 1 ] && grep -q 'RESULT L2-corrected-answer FAIL request failed' '$T/out' && grep -qx 'halt lead' '$S/log' && ! grep -q 'post l3a' '$S/log'"
echo '{"error":{"code":429}}' > "$FX/l1-analyst.json"; lv; r=$?
check "24k a 429 for the analyst stops its gateway and the run, before the reviewer starts" \
  sh -c "[ $r = 1 ] && grep -q 'RESULT L1-analyst FAIL' '$T/out' && grep -qx 'halt analyst' '$S/log' && ! grep -q 'start reviewer' '$S/log'"

# 25 (cont.). The boot identity and the egress proof's lifetime.
fresh bootid
check "25d the boot identity is the boot session UUID when the system has one" sh -c "envsh() { sh -c 'K=\$1; shift; . \"\$K/fa-env.sh\"; \"\$@\"' _ '$K' \"\$@\"; }; envsh boot | grep -Eqx 'uuid-[0-9A-Fa-f-]{36}'"
touch "$S/boot-timeonly"; b=$(envsh boot); rm -f "$S/boot-timeonly"
check "25e without a UUID it is both sec and usec of kern.boottime, never the usec part alone" test "$b" = time-1796303497.219177
touch "$S/boot-empty"; b=$(envsh boot); r=$?; rm -f "$S/boot-empty"
check "25f an unreadable boot time gives no identity (exit 1, nothing printed)" test "$r:$b" = "1:"
touch "$S/boot-garbage"; b=$(envsh boot); r=$?; rm -f "$S/boot-garbage"
check "25f2 a readable but unparseable boot time gives no identity either" test "$r:$b" = "1:"
fresh proofgone; k 10-create-user.sh; inputs_sub; mkdir -p "$B/etc"; echo "boot=$(envsh boot) uid=$(id -u) time=1 hosts=auth.openai.com chatgpt.com" > "$B/etc/egress-proof"
k 70-accept.sh egress; r=$?
check "25g a failed egress recheck after a good one leaves no receipt" sh -c "[ $r = 1 ] && [ ! -e '$B/etc/egress-proof' ]"
echo "boot=x uid=1 time=1 hosts=y" > "$B/etc/egress-proof"; k 50-egress.sh --off
check "25h the egress rollback removes the receipt" test ! -e "$B/etc/egress-proof"
echo "boot=x uid=1 time=1 hosts=y" > "$B/etc/egress-proof"; touch "$S/lsof-nohup"; k 50-egress.sh; pkill -f 'allowproxy.py --listen 127.0.0.1:3128'
check "25i a step 50 load or reload removes the receipt before it changes anything" test ! -e "$B/etc/egress-proof"
echo "boot=x uid=1 time=1 hosts=y" > "$B/etc/egress-proof"; touch "$S/fail-rm"; k 90-teardown.sh; rm -f "$S/fail-rm"
check "25j teardown removes the receipt first, even when a later folder removal fails" test ! -e "$B/etc/egress-proof"
fresh proofgone2; k 10-create-user.sh; mkdir -p "$B/etc"; echo "boot=x uid=1 time=1 hosts=y" > "$B/etc/egress-proof"; k 90-teardown.sh
check "25k teardown removes the receipt itself, with no egress entry to roll back" test ! -e "$B/etc/egress-proof"

fresh proofgone3; k 10-create-user.sh; mkdir -p "$B/etc" "$OPS"; printf '%s\n' AUTH_MODE=bogus MODEL_ID=m > "$OPS/inputs.env"
echo "boot=x uid=1 time=1 hosts=y" > "$B/etc/egress-proof"; k 70-accept.sh egress; r=$?
check "26a egress stopped by invalid inputs leaves no receipt" sh -c "[ $r = 1 ] && grep -q 'AUTH_MODE must be' '$T/out' && [ ! -e '$B/etc/egress-proof' ]"
inputs_sub; echo "boot=x uid=1 time=1 hosts=y" > "$B/etc/egress-proof"; chmod 500 "$OPS/evidence"; k 70-accept.sh base; r=$?; chmod 700 "$OPS/evidence"
check "26b base unable to open its evidence file leaves no receipt" sh -c "[ $r = 1 ] && grep -q 'cannot write' '$T/out' && [ ! -e '$B/etc/egress-proof' ]"
echo "boot=x uid=1 time=1 hosts=y" > "$B/etc/egress-proof"; k 70-accept.sh egress --dry-run
check "26c a dry run removes nothing" test -e "$B/etc/egress-proof"

# 27. Repairs: every check fails closed when it cannot run.
fresh quality; mkdir -p "$T/q"; Q=$T/q
echo x > "$Q/rw"; echo x > "$Q/ro"; chmod 755 "$Q/rw"; chmod 555 "$Q/ro"
envsh cannot H3 finance-agent -w "$Q/rw" > "$T/out" 2>&1
check "27a a user that can write the file is a FAIL" grep -q 'RESULT H3 FAIL' "$T/out"
envsh cannot H3 finance-agent -w "$Q/ro" > "$T/out" 2>&1
check "27b a user that really ran and cannot write it is a PASS" grep -q 'RESULT H3 PASS' "$T/out"
touch "$S/nosudo"; envsh cannot H3 finance-agent -w "$Q/ro" > "$T/out" 2>&1
check "27c a refused sudo is NOT-CHECKED, never a PASS" grep -q 'RESULT H3 NOT-CHECKED.*could not be checked' "$T/out"
envsh nowrite H1 "$Q" > "$T/out" 2>&1; rm -f "$S/nosudo"
check "27d a refused find is a FAIL, never 'no write'" grep -q 'RESULT H1 FAIL.*could not run' "$T/out"
chmod 644 "$Q/rw"; envsh nowrite H1 "$Q" > "$T/out" 2>&1
check "27e a tree with no group or world write passes" grep -q 'RESULT H1 PASS' "$T/out"
chmod 664 "$Q/rw"; envsh nowrite H1 "$Q" > "$T/out" 2>&1
check "27f a group-writable file fails" grep -q 'RESULT H1 FAIL writable' "$T/out"
check "27g steps 20 and 30 have no check that passes when its command fails" \
  sh -c "! grep -nE '&& result [A-Z0-9-]+ FAIL.*\|\| result [A-Z0-9-]+ PASS' '$K/20-install-hermes.sh' '$K/30-install-bm.sh' && ! grep -n 'find .* | head' '$K/20-install-hermes.sh'"
printf '%s\n' 'x[1] and x[1]' 'x1' > "$Q/scan.txt"
check "27h bytescan counts the word literally, never as a pattern" test "$(envsh bytescan 'x[1]' "$Q"):$(envsh bytescan 'a.c' "$Q")" = "2:0"
fresh records60; mkdir -p "${LG%/*}"; : > "$LG"
for r in lead analyst reviewer; do mkdir -p "$B/roles/$r/records/$r" "$B/kit/records/$r"; done
touch "$S/fail-ls"; k 60-load-records.sh --dry-run; r=$?; rm -f "$S/fail-ls"
check "27i a records folder that cannot be listed stops step 60; it is not taken as empty" sh -c "[ $r = 1 ] && grep -q 'cannot list' '$T/out'"
mkdir -p "$B/etc" "$B/bm/venv/bin"; echo '(version 1)(allow default)' > "$B/etc/nonet.sb"; printf '#!/bin/sh\nexit 0\n' > "$B/bm/venv/bin/bm"; chmod +x "$B/bm/venv/bin/bm"
k 60-load-records.sh; r=$?
check "27j a role left with no records is a FAIL, not an INFO" sh -c "[ $r = 1 ] && grep -q 'RESULT L1-loaded-lead FAIL' '$T/out'"
r=0; FA_TEST_ROOT=/opt/elsewhere/fa-selftest-x/t sh -c ". '$K/fa-env.sh'; echo reached" > "$T/out" 2>&1 || r=$?
check "27k a test root outside this selftest's temporary folder is refused" sh -c "[ $r = 1 ] && ! grep -q reached '$T/out'"
r=0; SUDO_USER=someone sh -c ". '$K/fa-env.sh'; echo reached" > "$T/out" 2>&1 || r=$?
check "27l a test root under a real sudo is refused" sh -c "[ $r = 1 ] && ! grep -q reached '$T/out'"
r=0; FA_TEST_ROOT=$T/../../x sh -c ". '$K/fa-env.sh'; echo reached" > "$T/out" 2>&1 || r=$?
check "27m a test root that climbs out with .. is refused" sh -c "[ $r = 1 ] && ! grep -q reached '$T/out'"
check "27n the proxy logs ALLOW when the tunnel opens, and relays both ways at once" \
  python3 -I - "$K/allowproxy.py" "$Q/proxy.log" <<'EOF'
import os, socket, subprocess, sys, threading, time
proxy, logf = sys.argv[1:3]
up = socket.socket(); up.bind(("127.0.0.1", 0)); up.listen(1); uport = up.getsockname()[1]
pp = socket.socket(); pp.bind(("127.0.0.1", 0)); pport = pp.getsockname()[1]; pp.close()
N = 8 << 20
def upstream():          # sends N bytes before it reads anything: a one-way relay at a time deadlocks here
    s, _ = up.accept(); s.sendall(b"d" * N); got = 0
    while got < N:
        d = s.recv(65536)
        if not d: break
        got += len(d)
    s.close()
threading.Thread(target=upstream, daemon=True).start()
p = subprocess.Popen([sys.executable, "-I", proxy, "--listen", "127.0.0.1:%d" % pport, "--allow", "127.0.0.1:%d" % uport, "--log", logf])
try:
    for _ in range(50):
        try: c = socket.create_connection(("127.0.0.1", pport), timeout=2); break
        except OSError: time.sleep(0.1)
    c.settimeout(20); c.sendall(b"CONNECT 127.0.0.1:%d HTTP/1.1\r\n\r\n" % uport)
    head = b""
    while b"\r\n\r\n" not in head: head += c.recv(1)
    assert b" 200 " in head, head
    time.sleep(0.5)
    assert any(l.split()[2:5] == ["ALLOW", "CONNECT", "127.0.0.1:%d" % uport] for l in open(logf)), "no ALLOW row while the tunnel is open"
    threading.Thread(target=lambda: c.sendall(b"u" * N), daemon=True).start()
    got = 0
    while got < N:
        d = c.recv(65536)
        if not d: break
        got += len(d)
    assert got == N, got
finally:
    p.kill()
EOF
check "27o bmconfig refuses a project path that climbs out of the root with .." \
  sh -c "! python3 -I '$K/bmconfig.py' x /r/records/../../etc /r/records > /dev/null 2>&1 && python3 -I '$K/bmconfig.py' x /r/records/x /r/records > /dev/null"
inputs_live; printf '%s\n' 'HOME=/a' 'NOEQUALS' > "$Q/bmenv"; printf '%s\n' 'x: 1' '@BMENV@' > "$Q/t.in"
r=0; python3 -I "$K/inputs.py" render "$OPS/inputs.env" "$Q/t.in" lead /b svc "$Q/bmenv" > "$T/out" 2>&1 || r=$?
check "27p a bm-env line without '=' is refused with a message, not a traceback" sh -c "[ $r = 1 ] && ! grep -q Traceback '$T/out' && grep -q 'line 2' '$T/out'"
printf '%s\n' 'HOME=/a"b\c' > "$Q/bmenv"
printf '%s\n' '      HOME: "/a\"b\\c"' > "$Q/want"; python3 -I "$K/inputs.py" render "$OPS/inputs.env" "$Q/t.in" lead /b svc "$Q/bmenv" > "$T/out" 2>&1
check "27q values reach the YAML escaped" grep -qxFf "$Q/want" "$T/out"
sed 's|^BASE_URL=.*|BASE_URL=https://provider.selftest.invalid/v1/../x|' "$OPS/inputs.env" > "$Q/dots.env"
check "27r a BASE_URL path with .. is refused" sh -c "! python3 -I '$K/inputs.py' check '$Q/dots.env' > /dev/null 2>&1"
r=0; python3 -I "$K/inputs.py" get "$OPS/inputs.env" > "$T/out" 2>&1 || r=$?
check "27s a missing argument is a usage message, not an IndexError" sh -c "[ $r != 0 ] && ! grep -q Traceback '$T/out'"
check "27t importing inputs.py runs nothing" python3 -I -c "import sys; sys.argv = ['x']; sys.path.insert(0, '$K'); import inputs"
mkdir -p "$Q/bundle"; for f in versions hashes results; do echo "x" > "$Q/bundle/$f.txt"; done
printf 'kit=13\n' > "$Q/bundle/versions.txt"; printf 'OVERALL PASS\n' > "$Q/bundle/results.txt"; printf '%064d  a.txt\n' 0 > "$Q/bundle/hashes.txt"
(cd "$Q/bundle" && shasum -a 256 ./*.txt | sed 's|  \./|  |' > SHA256SUMS); chmod 0400 "$Q/bundle"/*; chmod 0500 "$Q/bundle"; printf 'canary\tperiwinkle\n' > "$Q/deny"
d=$(python3 -I "$K/bundlecheck.py" "$Q/bundle" "$Q/deny" "" | sed -n 's/^DIGEST //p'); chmod 0700 "$Q/bundle"
check "27u the bundle check names the SHA256SUMS digest it verified, for the hand-off to recheck" test "$d" = "$(shasum -a 256 "$Q/bundle/SHA256SUMS" | cut -c1-64)"
# The hand-off recheck is exercised by 28b and 28c below, on a real bundle.
want='["mcp__finance_memory__bm_read"]'
printf '%s\n' "{\"path\":\"/v1/chat/completions\",\"tools\":$want}" "{\"path\":\"/v1/chat/completions?stream=1\",\"tools\":[\"terminal\"]}" > "$Q/standin.log"
echo '{"data":[{"name":"terminal","enabled":false}]}' > "$Q/toolsets.json"
check "27w a chat request with a query string is still checked" sh -c "python3 -I '$K/c6check.py' '$Q/standin.log' '$Q/toolsets.json' bm_read | grep -q 'RESULT C6-tools FAIL 1 of 2'"

# 27 (continued). A listing or a table that fails part way is never a count or an absence.
fresh listing; mkdir -p "$T/l"; touch "$T/l/a.md" "$T/l/b.md"
check "27x a count of two files is two" test "$(envsh fcount "$T/l" -name '*.md')" = 2
touch "$S/find-partial"; envsh fcount "$T/l" -name '*.md' > "$T/out" 2>&1; r=$?
check "27y a listing that prints a path and then fails is not a count (exit 1, nothing printed)" sh -c "[ $r = 1 ] && [ ! -s '$T/out' ]"
rm -f "$S/find-partial"; touch "$S/stat-partial"; envsh modes "$T/l" "$T/l/a.md" > "$T/out" 2>&1; r=$?
check "27z stat that prints one mode and then fails is not a list of modes" sh -c "[ $r = 1 ] && [ ! -s '$T/out' ]"
rm -f "$S/stat-partial"; printf '%s\n' '4101 9999 /x/hermes gateway run' > "$S/ps"; touch "$S/fail-ps"
envsh findproc 9999 "/x/hermes gateway run" > "$T/out" 2>&1; r=$?
check "27aa an unreadable process table is neither 'none' nor a match (exit 3)" sh -c "[ $r = 3 ] && [ ! -s '$T/out' ]"
rm -f "$S/fail-ps"
check "27ab no script counts or lists through a pipe that hides the status of find, stat, ps, grep or inputs.py" \
  sh -c "! grep -nE '\\\$\\(.*(find|stat|ps -|inputs\\.py hosts)[^|)]*\\|' '$K'/[0-9][0-9]-*.sh '$K/fa-env.sh' '$K/report.sh' | grep -v 'printf'"
# An existing 0.13.0 installation with records: verify-existing.sh reads, reports, and changes nothing.
fresh existing; _H=$B/hermes/v0.23.6/.venv/bin; mkdir -p "$_H" "$B/python" "$B/bm/venv/bin" "$B/bm/cache/hf" "$OPS/evidence"
printf '#!/bin/sh\ncase "$*" in *"import mcp"*) exit 0;; *) echo 3.14.2;; esac\n' > "$_H/python"; chmod 0555 "$_H/python"
echo x > "$_H/hermes"; chmod 0550 "$_H/hermes"; echo x > "$B/bm/venv/bin/bm"; chmod 0550 "$B/bm/venv/bin/bm"; echo m > "$B/bm/cache/hf/model"
for r in lead analyst reviewer; do mkdir -p "$B/roles/$r/records/$r"; echo "# INVENTED" > "$B/roles/$r/records/$r/one.md"; echo "# INVENTED" > "$B/roles/$r/records/$r/two.md"; done
chmod 0750 "$B"; echo "evidence" > "$OPS/evidence/steps.txt"
contenthash() { (cd "$T" && find . -mindepth 1 \( -path ./state -o -path ./out \) -prune -o -print | sort | while read -r f; do stat -f '%N %p %z %m' "$f"; [ -f "$f" ] && shasum "$f"; done) | shasum | cut -c1-16; }
h0=$(contenthash); k verify-existing.sh; r=$?; h1=$(contenthash)
check "27ac an existing installation with records: all three steps are TRUSTED and the script exits 0" \
  sh -c "[ $r = 0 ] && grep -q '^TRUSTED step-20-hermes' '$T/out' && grep -q '^TRUSTED step-30-basic-memory' '$T/out' && grep -q '^TRUSTED step-60-records' '$T/out' && grep -q '^OVERALL PASS' '$T/out'"
check "27ad the check changed no file: names, modes, sizes, times and contents are the same, and no evidence line was added" \
  sh -c "[ '$h0' = '$h1' ] && [ \"\$(cat '$OPS/evidence/steps.txt')\" = evidence ]"
check "27ae it ran nothing but reads: no install, no write, no hermes or bm run" \
  sh -c "! grep -E 'sudo (install|chown|chmod|mkdir|rm|mv|cp|tee)|sysadminctl|git ' '$S/log'"
chmod 0775 "$B/hermes/v0.23.6/.venv/bin/hermes"; h0=$(contenthash); k verify-existing.sh; r=$?; h1=$(contenthash)
check "27af a group-writable Hermes file: step 20 is NOT TRUSTED, 30 and 60 still TRUSTED, exit 1, nothing changed" \
  sh -c "[ $r = 1 ] && grep -q '^NOT TRUSTED step-20-hermes' '$T/out' && grep -q '^TRUSTED step-30-basic-memory' '$T/out' && grep -q '^TRUSTED step-60-records' '$T/out' && [ '$h0' = '$h1' ]"
chmod 0550 "$B/hermes/v0.23.6/.venv/bin/hermes"; touch "$S/find-partial"; k verify-existing.sh; r=$?; rm -f "$S/find-partial"
check "27ag a listing that fails part way: model files and records are not counted, steps 30 and 60 are NOT TRUSTED" \
  sh -c "[ $r = 1 ] && grep -q '^NOT TRUSTED step-30-basic-memory' '$T/out' && grep -q '^NOT TRUSTED step-60-records' '$T/out'"
rm -rf "$B/roles/lead/records/lead"; k verify-existing.sh; r=$?
check "27ah a role whose records are not there is NOT TRUSTED, never skipped" sh -c "[ $r = 1 ] && grep -q '^NOT TRUSTED step-60-records' '$T/out'"
fresh nothing; k verify-existing.sh; r=$?
check "27ai no installation at all: all three NOT TRUSTED, exit 1" \
  sh -c "[ $r = 1 ] && [ \$(grep -c '^NOT TRUSTED step-[a-z0-9-]*:' '$T/out') = 3 ]"
fresh records30; mkdir -p "$B/bm/cache"; touch "$B/bm/cache/f"; touch "$S/find-partial"
envsh verify_bm > "$T/out" 2>&1; rm -f "$S/find-partial"
check "27aj step 30's model-file check fails when the listing fails part way" grep -q 'RESULT B3-model-seeded FAIL' "$T/out"

# 27 (continued). The verifier counts nothing it has not first shown to be there, and no probe ends it early.
vfy() { k verify-existing.sh; r=$?; }
healthy() { fresh "$1"; _H=$B/hermes/v0.23.6/.venv/bin; mkdir -p "$_H" "$B/python" "$B/bm/venv/bin" "$B/bm/cache/hf" "$OPS/evidence"
  printf '#!/bin/sh\ncase "$*" in *"import mcp"*) exit 0;; *) echo 3.14.2;; esac\n' > "$_H/python"; chmod 0555 "$_H/python"
  echo x > "$_H/hermes"; chmod 0550 "$_H/hermes"; echo x > "$B/bm/venv/bin/bm"; chmod 0550 "$B/bm/venv/bin/bm"; echo m > "$B/bm/cache/hf/model"
  for r in lead analyst reviewer; do mkdir -p "$B/roles/$r/records/$r"; echo "# INVENTED" > "$B/roles/$r/records/$r/one.md"; done; chmod 0750 "$B"; }
healthy v1; rm "$B/hermes/v0.23.6/.venv/bin/hermes"; vfy
check "27ak step 20: a missing launcher is NOT TRUSTED (a refusal of a file that is not there proves nothing); steps 30 and 60 still reported" \
  sh -c "[ $r = 1 ] && grep -q '^NOT TRUSTED step-20-hermes' '$T/out' && grep -q '^TRUSTED step-30' '$T/out' && grep -q '^TRUSTED step-60' '$T/out'"
healthy v2; chmod 0440 "$B/hermes/v0.23.6/.venv/bin/hermes"; vfy
check "27al step 20: a launcher the role may not execute is NOT TRUSTED" sh -c "[ $r = 1 ] && grep -q '^NOT TRUSTED step-20-hermes' '$T/out'"
healthy v3; rm "$B/bm/venv/bin/bm"; vfy
check "27am step 30: a missing program is not installed, so NOT TRUSTED" sh -c "[ $r = 1 ] && grep -q '^NOT TRUSTED step-30' '$T/out' && grep -q '^TRUSTED step-20' '$T/out'"
healthy v3a; rm "$B/hermes/v0.23.6/.venv/bin/hermes"; mkdir -m 0550 "$B/hermes/v0.23.6/.venv/bin/hermes"; vfy
check "27am1 step 20: a folder in the launcher's place is NOT TRUSTED" sh -c "[ $r = 1 ] && grep -q '^NOT TRUSTED step-20' '$T/out' && grep -q '^TRUSTED step-30' '$T/out'"
healthy v3b; rm "$B/bm/venv/bin/bm"; mkdir -m 0550 "$B/bm/venv/bin/bm"; vfy
check "27am2 step 30: a folder in the program's place is NOT TRUSTED" sh -c "[ $r = 1 ] && grep -q '^NOT TRUSTED step-30' '$T/out' && grep -q '^TRUSTED step-20' '$T/out'"
healthy v4; for r in lead analyst reviewer; do rm "$B/roles/$r/records/$r/one.md"; mkdir "$B/roles/$r/records/$r/empty.md"; done; vfy
check "27an step 60: a folder named .md is not a record: NOT TRUSTED, and it is named" sh -c "[ $r = 1 ] && grep -q '^NOT TRUSTED step-60' '$T/out' && grep -q 'empty.md' '$T/out'"
healthy v5; for r in lead analyst reviewer; do rm "$B/roles/$r/records/$r/one.md"; : > "$B/roles/$r/records/$r/blank.md"; done; vfy
check "27ao step 60: an empty file named .md is not a record: NOT TRUSTED, and it is named" sh -c "[ $r = 1 ] && grep -q '^NOT TRUSTED step-60' '$T/out' && grep -q 'blank.md' '$T/out'"
healthy v6; for r in lead analyst reviewer; do mv "$B/roles/$r/records/$r/one.md" "$T/elsewhere-$r"; ln -s "$T/elsewhere-$r" "$B/roles/$r/records/$r/link.md"; done; vfy
check "27ap step 60: a link named .md is not a record: NOT TRUSTED, and it is named" sh -c "[ $r = 1 ] && grep -q '^NOT TRUSTED step-60' '$T/out' && grep -q 'link.md' '$T/out'"
healthy v7; for r in lead analyst reviewer; do : > "$B/roles/$r/records/$r/blank.md"; done; vfy
check "27aq step 60: one real record is enough, and the one that does not count is still named" sh -c "[ $r = 0 ] && grep -q '^TRUSTED step-60' '$T/out' && grep -q 'blank.md' '$T/out'"
healthy v8; touch "$S/nosudo"; vfy
check "27ar sudo refused everywhere: no early end, three verdicts, all NOT TRUSTED, exit 1" sh -c "[ $r = 1 ] && [ \$(grep -c '^NOT TRUSTED step-[a-z0-9-]*:' '$T/out') = 3 ] && sed -n '/^VERDICTS:/,\$p' '$T/out' | grep -c 'NOT TRUSTED step-' | grep -qx 3"
healthy v9; touch "$S/no-user-finance-agent"; vfy
check "27as the finance-agent account missing: steps 20 and 30 NOT TRUSTED, step 60 still checked, three verdicts, exit 1" \
  sh -c "[ $r = 1 ] && grep -q '^NOT TRUSTED step-20' '$T/out' && grep -q '^NOT TRUSTED step-30' '$T/out' && grep -q '^TRUSTED step-60' '$T/out' && sed -n '/^VERDICTS:/,\$p' '$T/out' | grep -c 'TRUSTED step-' | grep -qx 3 && grep -q 'RESULT H4-other-users' '$T/out'"
healthy v10; touch "$S/no-user-nobody"; vfy
check "27at the nobody account missing: the two checks that need it are NOT-CHECKED, the script still ends with three verdicts" \
  sh -c "[ $r = 1 ] && grep -q 'RESULT H4-other-users NOT-CHECKED' '$T/out' && grep -q 'RESULT B2-closed NOT-CHECKED' '$T/out' && grep -q '^TRUSTED step-60' '$T/out' && sed -n '/^VERDICTS:/,\$p' '$T/out' | grep -c 'TRUSTED step-' | grep -qx 3"
healthy v11; touch "$S/find-partial" "$S/stat-partial"; vfy; rm -f "$S/find-partial" "$S/stat-partial"
check "27au a listing that fails part way still ends with three verdicts" sh -c "[ $r = 1 ] && sed -n '/^VERDICTS:/,\$p' '$T/out' | grep -c 'TRUSTED step-' | grep -qx 3"
healthy v12; vfy
check "27av a healthy installation is TRUSTED in all three steps with the stricter checks" sh -c "[ $r = 0 ] && sed -n '/^VERDICTS:/,\$p' '$T/out' | grep -c '^TRUSTED step-' | grep -qx 3"
fresh records60b; mkdir -p "${LG%/*}"; : > "$LG"
for r in lead analyst reviewer; do mkdir -p "$B/roles/$r/records/$r" "$B/kit/records/$r"; echo "# INVENTED" > "$B/kit/records/$r/one.md"; done
mkdir -p "$B/etc" "$B/bm/venv/bin"; echo '(version 1)(allow default)' > "$B/etc/nonet.sb"; printf '#!/bin/sh\nexit 0\n' > "$B/bm/venv/bin/bm"; chmod +x "$B/bm/venv/bin/bm"
k 60-load-records.sh; r=$?
check "27aw step 60 itself: a healthy load of real records still passes (exit 0, one record per role)" sh -c "[ $r = 0 ] && grep -q 'RESULT L1-loaded-lead INFO 1 records' '$T/out'"

# 28. The hand-off checks the whole file set and every file before it shows or offers anything.
# A python3 stand-in runs the real one, then, after the scan of the offered folder, changes it as a state file says.
fresh handoff; k 10-create-user.sh; mkdir -p "$OPS/evidence" "$OPS/private"
RP=$(PATH=$ORIGPATH command -v python3)
printf '#!/bin/sh\n"%s" "$@"; rc=$?\nS=$FA_TEST_ROOT/state; O=$FA_TEST_ROOT/opt/bos/finance-ops/report-back\ncase "$*" in *bundlecheck.py*"$O "*)\n  [ -f "$S/tamper-extra" ] && { chmod u+w "$O"; echo "benign" > "$O/extra.txt"; chmod u-w "$O"; }\n  [ -f "$S/tamper-change" ] && { chmod u+w "$O/results.txt"; echo "INJECTED-ROW" >> "$O/results.txt"; chmod u-w "$O/results.txt"; }\n  [ -f "$S/tamper-link" ] && { chmod u+w "$O"; cp "$O/results.txt" "$FA_TEST_ROOT/same.txt"; rm -f "$O/results.txt"; ln -s "$FA_TEST_ROOT/same.txt" "$O/results.txt"; chmod u-w "$O"; }\n  [ -f "$S/tamper-writable" ] && chmod u+w "$O/results.txt"\n  rm -f "$S"/tamper-*;;\nesac\nexit $rc\n' "$RP" > "$T/stub/python3"; chmod +x "$T/stub/python3"
kk report.sh; r=$?
check "28a control: with nothing changed the bundle is offered" sh -c "[ $r = 0 ] && tail -1 '$T/out' | grep -q '^BUNDLE '"
touch "$S/tamper-extra"; kk report.sh; r=$?; rm -f "$S/tamper-extra"
check "28b an extra benign file after the scan: nothing is offered and the bundle is deleted" \
  sh -c "[ $r = 1 ] && ! grep -q '^BUNDLE ' '$T/out' && ! grep -q '^SCREENED' '$T/out' && [ ! -e '$OPS/report-back' ]"
touch "$S/tamper-change"; kk report.sh; r=$?; rm -f "$S/tamper-change"
check "28c a changed file after the scan: nothing of it is shown, nothing is offered, the bundle is deleted" \
  sh -c "[ $r = 1 ] && ! grep -q 'INJECTED-ROW' '$T/out' && ! grep -q '^BUNDLE ' '$T/out' && [ ! -e '$OPS/report-back' ]"
touch "$S/tamper-link"; kk report.sh; r=$?
check "28d integrity round: a file swapped for a link to the same bytes after the scan is refused at the hand-off" \
  sh -c "[ $r = 1 ] && ! grep -q '^BUNDLE ' '$T/out' && [ ! -e '$OPS/report-back' ]"
touch "$S/tamper-writable"; kk report.sh; r=$?
check "28e integrity round: a file made writable after the scan is refused at the hand-off" \
  sh -c "[ $r = 1 ] && ! grep -q '^BUNDLE ' '$T/out' && [ ! -e '$OPS/report-back' ]"

n=$((pass + fail))
if [ "$fail" = 0 ]; then echo "SELFTEST PASS $pass/$n"; else echo "SELFTEST FAIL $fail of $n failed"; exit 1; fi
