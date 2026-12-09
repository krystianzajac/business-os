#!/bin/sh
# shellcheck disable=SC2046  # word splitting of $(bmenv ...) is intended: KEY=VALUE pairs, no spaces
# 60-load-records.sh: copy the invented records into each role's project and index them, offline.
# usage: sh 60-load-records.sh [--dry-run]     Run as the operator's admin account (sudo prompts).
# The operator is the only writer: records are copied as finance-agent; agents only read through MCP.
set -eu
K=$(cd "$(dirname "$0")" && pwd); . "$K/fa-env.sh"
need_admin
ledger_need
$SUDO test -d "$B/roles/lead/records/lead" || stop "run step 40 first"
for r in $ROLES; do
  R=$B/roles/$r
  _l=$($SUDO ls -A "$R/records/$r") || stop "cannot list $R/records/$r: a listing that fails is never taken as empty"
  [ -z "$_l" ] || stop "$R/records/$r is not empty"
  run $SUDO -u "$FA" sh -c "umask 077; cp -R '$B/kit/records/$r/.' '$R/records/$r/'"
  run $SUDO -u "$FA" env -i $(bmenv "$r") /usr/bin/sandbox-exec -f "$B/etc/nonet.sb" \
    "$B/bm/venv/bin/bm" reindex --full --project "$r"
  [ "$DRY" = 1 ] && continue
  n=$($SUDO find "$R/records/$r" -name '*.md' | wc -l | tr -d ' ')
  if [ "$n" -gt 0 ]; then result L1-loaded-$r INFO "$n records, indexed with no network"
  else result L1-loaded-$r FAIL "no records in $R/records/$r after the copy"; fi
done
step_end
