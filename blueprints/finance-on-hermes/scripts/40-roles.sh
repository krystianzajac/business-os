#!/bin/sh
# 40-roles.sh: create the three role folders, write and lock each role's Hermes and basic-memory config.
# usage: sh 40-roles.sh --inputs        first: records the inputs stage in the ledger, then copies the example
#                                       to /opt/bos/finance-ops/inputs.env for the operator to fill in
#        sh 40-roles.sh [--dry-run]     then: Run as the operator's admin account (sudo prompts).
# inputs.env is read as data and checked, never sourced.
# Every locked file is root:fin-agents 0440 with the system immutable flag, so finance-agent can read it and
# can neither change, move nor delete it. A dry run writes nothing, not even to the staging folder; checks
# that need sudo are run as finance-agent (read-only) and reported NOT CHECKED if sudo is not available.
set -eu
K=$(cd "$(dirname "$0")" && pwd); . "$K/fa-env.sh"
need_admin
need_tools python3 openssl shasum
[ "$DRY" = 1 ] || ledger_need
if [ "${1:-}" = --inputs ]; then   # the stage is recorded before any provider detail is on disk
  if [ "$DRY" = 1 ]; then echo "+ record 'stage inputs' in $LEDGER"; echo "+ install -m 0600 $K/inputs.env.example $OPS/inputs.env (if absent)"; exit 0; fi
  stage inputs
  [ -e "$OPS/inputs.env" ] || install -m 0600 "$K/inputs.env.example" "$OPS/inputs.env" || stop "cannot write $OPS/inputs.env"
  echo "inputs stage recorded. Fill in $OPS/inputs.env with the operator, then run: sh scripts/40-roles.sh"; exit 0
fi
# $B is closed to fin-agents after step 30, so the operator checks it as finance-agent, read-only.
privcheck "step 30 finished" $SUDO -u "$FA" test -x "$B/bm/venv/bin/bm" || stop "run step 30 first"
privcheck "$B/roles is free" absent "$B/roles" || stop "$B/roles exists: left untouched"
# Record the stage before any key or rendered config exists, so the report knows what it must screen for
# even if this step is interrupted part way.
[ "$DRY" = 1 ] || { stage inputs; stage roles; }
if [ "$DRY" = 1 ]; then inputs; else inputs --live; fi
# Subscription mode: the sign-in stage is recorded before the folder that will hold the grant exists.
[ "$DRY" = 1 ] || [ "$AUTH_MODE" != subscription ] || stage signin
ST=$OPS/stage

# Shared, read-only: the sandbox profile, the role environments and a copy of the kit for finance-agent.
# Everything here is inside $B, which the ledger already records.
run $SUDO install -d -o root -g "$FG" -m 0750 "$B/etc" "$B/kit" "$B/roles"
run $SUDO install -m 0440 -o root -g "$FG" "$K/nonet.sb" "$B/etc/nonet.sb"
run $SUDO cp -R "$K" "$B/kit/scripts"
run $SUDO cp -R "$K/../records" "$B/kit/records"
run $SUDO chown -R "root:$FG" "$B/kit"
run $SUDO chmod -R u=rwX,g=rX,o= "$B/kit"
if [ "$AUTH_MODE" = subscription ]; then
  # The Hermes root for the one shared sign-in: finance-agent's 0700 folder for auth.json (Hermes rewrites it at
  # every token refresh, so it cannot be locked), a locked config that refuses outside logins, and a locked
  # profiles folder with one root-owned link per role. Signing in is a later step (80-hermes.sh signin).
  run $SUDO install -d -o "$FA" -g "$FG" -m 0700 "$CODEX_ROOT"
  run $SUDO install -d -o root -g "$FG" -m 0750 "$CODEX_ROOT/profiles"
  for r in $ROLES; do run $SUDO ln -s "$B/roles/$r/hermes" "$CODEX_ROOT/profiles/$r"; done
  if [ "$DRY" = 0 ]; then
    printf '%s\n' "# Locked Hermes root config for the shared ChatGPT sign-in. Root-owned, 0440, immutable." "auth:" \
      "  adopt_external_logins: false" "  codex_login_flow: device_code" > "$ST/codex-config.yaml" || stop "cannot write $ST"
  fi
  run $SUDO install -m 0440 -o root -g "$FG" "$ST/codex-config.yaml" "$CODEX_ROOT/config.yaml"
  run $SUDO chflags schg "$CODEX_ROOT/config.yaml" "$CODEX_ROOT/profiles"
fi

for r in $ROLES; do
  R=$B/roles/$r
  run $SUDO install -d -o root -g "$FG" -m 0750 "$R"
  run $SUDO install -d -o "$FA" -g "$FG" -m 0700 "$R/hermes" "$R/bm" "$R/bm/home" "$R/bm/tmp" "$R/records" "$R/records/$r"
  run install -d -m 0700 "$ST/$r"
  if [ "$DRY" = 1 ]; then
    echo "+ write $ST/$r/bm-env, config.yaml (from the template), config.json, SOUL.md and .env (a new random API key)"
    python3 -I "$K/inputs.py" check "$INPUTS_FILE" > /dev/null && echo "  inputs check: the template can be filled"
  else
    bmenv "$r" > "$ST/$r/bm-env"
    python3 -I "$K/inputs.py" render "$INPUTS_FILE" "$K/templates/hermes-config.yaml.in" "$r" "$B" \
      "$KEYCHAIN_SERVICE" "$ST/$r/bm-env" > "$ST/$r/config.yaml"
    python3 -I "$K/bmconfig.py" "$r" "$R/records/$r" "$R/records" > "$ST/$r/config.json"
    # The role's API server key: random, local only, readable by finance-agent, never printed.
    ( umask 077; {
      echo API_SERVER_ENABLED=true; echo API_SERVER_HOST=127.0.0.1; echo "API_SERVER_PORT=$(port "$r")"
      echo "API_SERVER_KEY=$(openssl rand -hex 24)"
      echo "HTTPS_PROXY=http://$PROXY"; echo "HTTP_PROXY=http://$PROXY"; echo "NO_PROXY=127.0.0.1,localhost"
    } > "$ST/$r/.env" )
    printf 'You are the Finance %s in a test of the pilot business set-up. Every record is invented.\nYou can only read memory. You never pay, send, sign, file or change anything.\n' "$r" > "$ST/$r/SOUL.md"
  fi
  for f in config.yaml .env SOUL.md; do run $SUDO install -m 0440 -o root -g "$FG" "$ST/$r/$f" "$R/hermes/$f"; done
  run $SUDO install -m 0440 -o root -g "$FG" "$ST/$r/config.json" "$R/bm/config.json"
  run $SUDO install -m 0440 -o root -g "$FG" "$ST/$r/bm-env" "$B/etc/bm-env-$r"
  for d in plugins skills hooks scripts cron profiles skins; do run $SUDO install -d -o root -g "$FG" -m 0550 "$R/hermes/$d"; done
  run rm -rf "$ST/$r"
  run $SUDO chflags schg "$R/hermes/config.yaml" "$R/hermes/.env" "$R/hermes/SOUL.md" "$R/bm/config.json" \
    "$R/hermes/plugins" "$R/hermes/skills" "$R/hermes/hooks" "$R/hermes/scripts" "$R/hermes/cron" \
    "$R/hermes/profiles" "$R/hermes/skins"
  # shellcheck disable=SC2024  # the admin writes its own evidence file
  [ "$DRY" = 1 ] || $SUDO shasum -a 256 "$R/hermes/config.yaml" "$R/hermes/.env" "$R/hermes/SOUL.md" "$R/bm/config.json" \
    > "$OPS/evidence/locked-$r.sha256"
done
[ "$DRY" = 1 ] && exit 0

# Checks
for r in $ROLES; do
  R=$B/roles/$r
  _l=$($SUDO ls -lO "$R/hermes/config.yaml" "$R/bm/config.json") || _l=
  fl=$(printf '%s\n' "$_l" | grep -c schg || true)
  [ "$fl" = 2 ] && result R1-locked-$r PASS "immutable, root:$FG 0440" || result R1-locked-$r FAIL "flags missing"
  m=$(modes "$R/records/$r" "$R/bm" "$R/hermes") || m="unreadable"
  [ "$m" = "700 " ] && result R2-modes-$r PASS "0700" || result R2-modes-$r FAIL "modes $m"
done
step_end
