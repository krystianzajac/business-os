#!/bin/sh
# 10-create-user.sh: claim a fresh ledger, then create /opt/bos/finance-ops, the standard user finance-agent
# and the group fin-agents.
# usage: sh 10-create-user.sh [--dry-run]     Run in the operator's own Terminal: sudo and the new
# user's password are typed there, never in chat. sysadminctl prompts for the password.
# An existing user, group, home folder or kit folder stops the step before it changes anything, and the
# existing object is left untouched. Each change is written to the ledger before it is made.
set -eu
K=$(cd "$(dirname "$0")" && pwd); . "$K/fa-env.sh"
need_admin
need_tools sysadminctl dscl dseditgroup createhomedir
# Only a successful lookup that finds nothing counts as free; a lookup error stops the step.
m=$(dsfree Users "$FA" UniqueID) || stop "user $FA: $m. Nothing was changed; never reuse an existing account"
m=$(dsfree Groups "$FG" PrimaryGroupID) || stop "group $FG: $m. Nothing was changed"
absent "$HOMES/$FA" || stop "$HOMES/$FA exists without an account: left untouched"
absent "$OPS" || stop "$OPS exists: left untouched"
absent "$B" || stop "$B exists: left untouched"
ledger_open

# mkdir, not install -d: mkdir refuses a folder that appeared since the check, so nothing is adopted; a
# failed creation is recorded as not ours. Each folder's inode is recorded, so rollback can check identity.
if absent "$BOS"; then mkowned "$BOS" 0755; run $SUDO chown root:wheel "$BOS"; fi
mkowned "$OPS" 0700
run $SUDO chown "$ADMIN:staff" "$OPS"
run mkdir -m 0700 "$OPS/evidence" "$OPS/private" "$OPS/stage" "$OPS/egress"
# shellcheck disable=SC2034  # used by result() in fa-env.sh
[ "$DRY" = 1 ] || RR=$OPS/evidence/steps.txt

# Standard user: no -admin flag. Without -adminUser it gets no secure token, so it cannot unlock FileVault.
intent user "$FA"
run $SUDO sysadminctl -addUser "$FA" -fullName "Finance Agent" -password -
[ "$DRY" = 1 ] || readback user "$FA" uid= dsid Users "$FA" UniqueID   # sysadminctl can exit 0 without creating it
[ "$DRY" = 1 ] || [ -d "$HOMES/$FA" ] || run $SUDO createhomedir -c -u "$FA"
intent group "$FG"
run $SUDO dseditgroup -o create -r "Finance agent" "$FG"
[ "$DRY" = 1 ] || readback group "$FG" gid= dsid Groups "$FG" PrimaryGroupID
run $SUDO dseditgroup -o edit -a "$FA" -t user "$FG"
[ "$DRY" = 1 ] && exit 0

# Checks
g=$(id -Gn "$FA" 2> /dev/null) || g=     # a failed lookup is NOT-CHECKED, never PASS
case " $g " in "  ") result U1-standard NOT-CHECKED "the group list could not be read";;
  *" admin "*) result U1-standard FAIL "$FA is in admin";; *) result U1-standard PASS "not in admin: $g";; esac
tok=$($SUDO sysadminctl -secureTokenStatus "$FA" 2>&1 || true)
case $tok in *DISABLED*) result U2-filevault PASS "no secure token: cannot unlock FileVault";;
  *) result U2-filevault FAIL "secure token: $tok. Ask the operator before going on";; esac
al=$(defaults read /Library/Preferences/com.apple.loginwindow autoLoginUser 2> /dev/null || true)
[ -z "$al" ] && result U3-autologin PASS "off" || result U3-autologin FAIL "auto-login is set to $al"
if dscl . read /Groups/com.apple.access_ssh > /dev/null 2>&1 && dseditgroup -o checkmember -m "$FA" com.apple.access_ssh > /dev/null 2>&1
then result U4-ssh FAIL "$FA may use Remote Login"; else result U4-ssh INFO "see P8 from preflight"; fi
dseditgroup -o checkmember -m "$FA" "$FG" > /dev/null 2>&1 && result U5-group PASS "$FA in $FG" || result U5-group FAIL "$FA not in $FG"
echo "uid=$(id -u "$FA") home=$HOMES/$FA groups=$g" > "$OPS/evidence/user.txt"; cat "$OPS/evidence/user.txt"
step_end
