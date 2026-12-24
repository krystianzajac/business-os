#!/bin/sh
# verify-existing.sh: run the repaired checks of steps 20, 30 and 60 on an installation that already exists.
# usage: sh verify-existing.sh        Run as the operator's admin account (sudo prompts).
# It only reads. It installs nothing, creates, changes or removes no file, writes no evidence file and does not
# run Hermes or basic-memory. It prints, for each of the three steps, whether its checks pass now, and exits 0
# only if all three do. A step it cannot check is reported as not trusted, never as trusted.
# What it does not cover: that the records are indexed (that needs basic-memory to run), and every other step.
set -eu
K=$(cd "$(dirname "$0")" && pwd); . "$K/fa-env.sh"
need_admin
need_tools find stat
RR=                                  # never write to the evidence folder
echo "Read-only check of an existing installation: nothing is installed, created, changed or removed."
all=0; SUMMARY=
# A probe that cannot run (a refused sudo, a missing account) is a check that "could not be checked": it never ends
# the script, its step is NOT TRUSTED, and the other steps are still checked and reported.
section() { # section <label> <what must exist> <function...>: run the checks, then name the verdict
  _lb=$1; _ex=$2; shift 2
  FAILED=0
  if $SUDO test -e "$_ex" 2> /dev/null; then "$@" || result "$_lb-checks" NOT-CHECKED "could not be checked: its checks ended early"
  else result "$_lb-installed" NOT-CHECKED "$_ex is not there, or could not be read: nothing to verify"; fi
  if [ "$FAILED" = 0 ]; then echo "TRUSTED $_lb: every check passed just now"; SUMMARY="$SUMMARY
TRUSTED $_lb"
  else echo "NOT TRUSTED $_lb: read the RESULT lines above"; all=1; SUMMARY="$SUMMARY
NOT TRUSTED $_lb"; fi; }
roles_records() { for r in $ROLES; do records_check "$r" "present (the index is not read by this check)"; done; }
section "step-20-hermes" "$B/hermes/$HERMES_TAG" verify_hermes
section "step-30-basic-memory" "$B/bm/venv/bin/bm" verify_bm
section "step-60-records" "$B/roles/lead/records/lead" roles_records
echo "VERDICTS:$SUMMARY"
if [ "$all" = 0 ]; then echo "OVERALL PASS: steps 20, 30 and 60 can be trusted on this installation"; exit 0
else echo "OVERALL FAIL: do not rely on the step named NOT TRUSTED; your owner decides what to repair"; exit 1; fi
