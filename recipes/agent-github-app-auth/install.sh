#!/usr/bin/env bash
# Install tested copies (not symlinks) of the broker and watcher into $APPGH_HOME/bin.
# Live tools must never point at a working tree that is being edited.
# The offline test suite lives in the repository's tests folder and always runs first: install from a full copy of the repository.
set -euo pipefail
SRC="$(cd "$(dirname "$0")" && pwd)"
DEST="${APPGH_HOME:-$HOME/.agent-github-app}/bin"
SUITE="$SRC/../../tests/fixtures/agent-github-app-auth/run_tests.sh"
[ -x "$SUITE" ] || { echo "test suite not found at $SUITE; install from a full copy of the repository" >&2; exit 1; }
log="$(mktemp "${TMPDIR:-/tmp}/app-gh-install-tests.XXXXXX")"
if ! "$SUITE" > "$log" 2>&1; then
  # Show why: missing prerequisites, failing checks and the summary line.
  grep -E '^  FAIL|^       |^missing prerequisite|^passed:' "$log" >&2 || tail -20 "$log" >&2
  rm -f "$log"; echo "tests failed; not installing (full run: $SUITE)" >&2; exit 1
fi
echo "tests: $(grep '^passed:' "$log")"; rm -f "$log"
mkdir -p "$DEST"
for f in app-gh app-watch app-doorbell; do
  install -m 0755 "$SRC/bin/$f" "$DEST/.$f.new" && mv "$DEST/.$f.new" "$DEST/$f"
done
( cd "$SRC" && shasum -a 256 bin/app-gh bin/app-watch bin/app-doorbell ) > "$DEST/INSTALLED.sha256"
echo "installed to $DEST: $(cut -c1-12 "$DEST/INSTALLED.sha256" | tr '\n' ' ')"
