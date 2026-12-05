#!/bin/sh
# 00-preflight.sh: read-only facts about the Studio. Changes nothing. Run as the operator's admin account.
# usage: sh 00-preflight.sh
K=$(cd "$(dirname "$0")" && pwd); . "$K/fa-env.sh"
need_admin
echo "macOS $(sw_vers -productVersion) build $(sw_vers -buildVersion), $(uname -m)"
[ "$(uname -m)" = arm64 ] && result P1-arch PASS || result P1-arch FAIL "not Apple silicon"
fdesetup status | grep -q 'FileVault is On' && result P2-filevault PASS || result P2-filevault FAIL "FileVault is not on"
al=$(defaults read /Library/Preferences/com.apple.loginwindow autoLoginUser 2> /dev/null)
[ -z "$al" ] && result P3-autologin PASS "off" || result P3-autologin FAIL "auto-login user is set"
echo "firewall: $(/usr/libexec/ApplicationFirewall/socketfilterfw --getglobalstate 2> /dev/null)"
free=$(df -g / | awk 'NR==2 { print $4 }')
[ "${free:-0}" -ge 20 ] && result P4-disk PASS "${free} GB free" || result P4-disk FAIL "${free} GB free, need 20"
id -Gn | tr ' ' '\n' | grep -qx admin && result P5-admin PASS "$(id -un) is an admin" || result P5-admin FAIL "not an admin account"
if ! m=$(dsfree Users "$FA" UniqueID); then result P6-names FAIL "user: $m"
elif ! m=$(dsfree Groups "$FG" PrimaryGroupID); then result P6-names FAIL "group: $m"
elif [ -e "$B" ] || [ -e "$OPS" ] || [ -L "$B" ] || [ -L "$OPS" ]; then result P6-names FAIL "$B or $OPS exists"
elif [ -e "$HOMES/$FA" ]; then result P6-names FAIL "$HOMES/$FA exists without an account"
else result P6-names PASS "user, group and folders are free"; fi
grep -q '^anchor "com.apple/\*"' /etc/pf.conf && result P7-pf-anchor PASS || result P7-pf-anchor FAIL "/etc/pf.conf has no com.apple anchor"
ssh=$(launchctl print-disabled system 2> /dev/null | grep '"com.openssh.sshd"')
if dscl . read /Groups/com.apple.access_ssh > /dev/null 2>&1; then result P8-ssh INFO "Remote Login limited to a group; $FA will not be in it"
else result P8-ssh INFO "Remote Login state: ${ssh:-unknown}. If enabled with no access group, every user may log in by SSH: ask the operator"; fi
miss=
for t in git uv curl dig python3 shasum openssl nc lsof /usr/bin/sandbox-exec /sbin/pfctl /sbin/ifconfig; do
  if command -v "$t" > /dev/null 2>&1; then echo "tool $t: present"; else echo "tool $t: MISSING"; miss="$miss $t"; fi
done
echo "versions: git $(git --version 2> /dev/null | awk '{print $3}'), uv $(uv --version 2> /dev/null | awk '{print $2}'), python3 $(python3 -c 'import sys; print(sys.version.split()[0])' 2> /dev/null), colima $(colima version 2> /dev/null | awk 'NR==1 {print $3}')"
[ -z "$miss" ] && result P9-tools PASS "every required tool present" || result P9-tools FAIL "missing:$miss. The operator decides how to install them"
[ -e "$LEDGER" ] && result P10-ledger FAIL "$LEDGER exists: an earlier run is recorded" || result P10-ledger PASS "no earlier run recorded"
step_end
