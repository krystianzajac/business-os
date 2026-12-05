#!/bin/sh
# 30-install-bm.sh: install basic-memory 1.0.0 pinned in its own virtualenv, seed the embedding model once,
# then close /opt/bos/finance-agent to everyone but fin-agents.
# usage: sh 30-install-bm.sh [--dry-run]     Run as the operator's admin account (sudo prompts).
# The model seed is the only basic-memory network use, here, by the admin, before the egress lock.
set -eu
K=$(cd "$(dirname "$0")" && pwd); . "$K/fa-env.sh"
need_admin
need_tools uv python3 shasum
ledger_need
pending dir "$B" && [ -d "$B/hermes" ] || stop "run step 20 first"
absent "$B/bm" || stop "$B/bm exists: left untouched"
V=$B/bm/venv
run mkdir -m 0755 "$B/bm" "$B/bm/cache"     # inside $B, which the ledger already records
export UV_CACHE_DIR="$OPS/uv-cache" UV_PYTHON_INSTALL_DIR="$B/bm/python" UV_NO_CONFIG=1
run uv venv --python 3.12 --managed-python "$V"
run uv pip install --python "$V/bin/python" -c "$K/bm-constraints.txt" "basic-memory==$BM_VERSION"
if [ "$DRY" = 0 ]; then
  uv pip freeze --python "$V/bin/python" > "$OPS/evidence/bm-freeze.txt"
  shasum -a 256 "$OPS/evidence/bm-freeze.txt" | tee "$OPS/evidence/bm-freeze.sha256"
  got=$("$V/bin/python" -c 'import basic_memory; print(basic_memory.__version__)')
  [ "$got" = "$BM_VERSION" ] || stop "basic-memory is $got"
fi

# Seed the embedding model once, with an invented note, in a throwaway project under $OPS.
S=$OPS/bm-seed
run mkdir -p "$S/config" "$S/records/seed" "$S/home" "$S/tmp"
run sh -c "printf '%s\n' '---' 'title: Seed note' '---' 'INVENTED TEST DATA. Seed note for the embedding model.' > '$S/records/seed/seed.md'"
run sh -c "python3 '$K/bmconfig.py' seed '$S/records/seed' '$S/records' > '$S/config/config.json'"
run env -i HOME="$S/home" PATH=/usr/bin:/bin TMPDIR="$S/tmp" BASIC_MEMORY_CONFIG_DIR="$S/config" \
  BASIC_MEMORY_AUTO_UPDATE=false BASIC_MEMORY_FORCE_LOCAL=true BASIC_MEMORY_LOGFIRE_ENABLED=false \
  BASIC_MEMORY_NO_PROMOS=1 DO_NOT_TRACK=1 HF_HUB_DISABLE_TELEMETRY=1 FASTMCP_CHECK_FOR_UPDATES=off \
  HF_HOME="$B/bm/cache/hf" FASTEMBED_CACHE_PATH="$B/bm/cache/fastembed" \
  "$V/bin/bm" reindex --full --project seed
run rm -rf "$S" "$OPS/uv-cache"

# Hand over: code read-only to root, model cache to the agent user, then close $B.
run $SUDO chown -R "root:$FG" "$V" "$B/bm/python"
run $SUDO chmod -R go-w,o-rwx "$V" "$B/bm/python"
run $SUDO chown -R "$FA:$FG" "$B/bm/cache"
run $SUDO chmod -R go-rwx "$B/bm/cache"
run $SUDO chown "root:$FG" "$B/bm"
run $SUDO chmod 0750 "$B/bm"
run $SUDO chown "root:$FG" "$B"
run $SUDO chmod 0750 "$B"
[ "$DRY" = 1 ] && exit 0

# Checks
$SUDO -u "$FA" test -w "$V/bin/bm" && result B1-agent-cannot-write FAIL || result B1-agent-cannot-write PASS "venv is root-owned, so auto-update cannot install either"
$SUDO -u nobody test -x "$B" && result B2-closed FAIL "$B open to other users" || result B2-closed PASS "$B 0750 root:$FG"
n=$($SUDO find "$B/bm/cache" -type f | wc -l | tr -d ' ')
[ "$n" -gt 0 ] && result B3-model-seeded PASS "$n cache files" || result B3-model-seeded FAIL "no model files"
{ echo "basic_memory=$BM_VERSION"; echo "freeze_sha256=$(cut -d' ' -f1 "$OPS/evidence/bm-freeze.sha256")"; } | tee "$OPS/evidence/bm.txt"
step_end
