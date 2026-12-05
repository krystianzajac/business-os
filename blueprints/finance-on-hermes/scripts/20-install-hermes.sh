#!/bin/sh
# 20-install-hermes.sh: install Hermes v0.23.6 from the pinned commit, for finance-agent only.
# usage: sh 20-install-hermes.sh [--dry-run]     Run as the operator's admin account (sudo prompts).
# Builds as the admin account (not root), then hands the result to root:fin-agents, read-only.
# --extra mcp is required: the handover's plain "uv sync --frozen --no-dev" leaves out the MCP SDK, and Hermes
# then skips every MCP server without an error (found in our local test on 4 December 2026).
# Do NOT run any hermes command here: the release check is off only once step 40 has written the config.
set -eu
K=$(cd "$(dirname "$0")" && pwd); . "$K/fa-env.sh"
need_admin
need_tools git uv shasum
[ -d "$OPS" ] || stop "$OPS missing: run step 10 first"
ledger_need
absent "$B" || stop "$B exists: left untouched. This step never adopts an existing folder"
H=$B/hermes/$HERMES_TAG

# mkdir refuses a folder that appeared since the check (recorded as not ours). Everything below $B is this
# run's, so the ledger records $B alone, with its inode, and rollback removes it whole after checking it.
mkowned "$B" 0755
run $SUDO chown "$ADMIN:staff" "$B"
run mkdir -m 0755 "$B/hermes" "$B/python"
export UV_CACHE_DIR="$OPS/uv-cache" UV_PYTHON_INSTALL_DIR="$B/python" UV_NO_CONFIG=1
run git clone --depth 1 --branch "$HERMES_TAG" https://github.com/NousResearch/hermes-agent "$H"
if [ "$DRY" = 0 ]; then
  got=$(git -C "$H" rev-parse HEAD)
  [ "$got" = "$HERMES_COMMIT" ] || stop "commit $got is not $HERMES_COMMIT"
  shasum -a 256 "$H/uv.lock" | tee "$OPS/evidence/hermes-uvlock.sha256"
fi
run env UV_PROJECT_ENVIRONMENT="$H/.venv" sh -c "cd '$H' && uv sync --frozen --no-dev --extra mcp --python 3.14 --managed-python"
run rm -rf "$OPS/uv-cache"
run $SUDO chown -R "root:$FG" "$B/hermes" "$B/python"
run $SUDO chmod -R go-w "$B/hermes" "$B/python"
run $SUDO chmod -R o-rwx "$B/hermes" "$B/python"
[ "$DRY" = 1 ] && exit 0

# Checks
w=$($SUDO find "$B/hermes" "$B/python" \( -perm -g+w -o -perm -o+w \) ! -type l | head -1)
[ -z "$w" ] && result H1-readonly PASS "no group or world write" || result H1-readonly FAIL "writable: $w"
v=$($SUDO -u "$FA" "$H/.venv/bin/python" -c 'import sys; print(sys.version.split()[0])')
case $v in 3.14.*) result H2-python PASS "$v";; *) result H2-python FAIL "$v";; esac
$SUDO -u "$FA" "$H/.venv/bin/python" -c 'import mcp' && result H5-mcp-sdk PASS "mcp extra installed" || result H5-mcp-sdk FAIL "without it Hermes silently skips every MCP server"
$SUDO -u "$FA" test -w "$H/.venv/bin/hermes" && result H3-agent-cannot-write FAIL || result H3-agent-cannot-write PASS
$SUDO -u nobody test -x "$H/.venv/bin/hermes" && result H4-other-users FAIL "another user can run it" || result H4-other-users PASS "only $FG members"
{ echo "hermes_tag=$HERMES_TAG"; echo "hermes_commit=$HERMES_COMMIT"; echo "python=$v"; } | tee "$OPS/evidence/hermes.txt"
step_end
