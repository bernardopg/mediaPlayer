#!/usr/bin/env bash
# scripts/check runs every step, compares a branch with origin/main, stops at the
# first failure and says what it skipped. The steps are stubs that log their call.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
fail() { echo "FAIL: $*" >&2; cat "$TMP/out" >&2; exit 1; }
REPO="$TMP/repo"
mkdir -p "$REPO/scripts" "$REPO/tests" "$TMP/bin"
cp "$ROOT/scripts/check" "$REPO/scripts/"

export LOG="$TMP/log"
for stub in scripts/verify.py scripts/check-changelog scripts/qml_smoke.py; do
    printf '#!/usr/bin/env python3\nimport os, sys\nprint("%s", *sys.argv[1:], file=open(os.environ["LOG"], "a"))\n' "$stub" > "$REPO/$stub"
done
for stub in scripts/check-dco tests/test-one.sh tests/test-two.sh; do
    # shellcheck disable=SC2016  # Expanded when the stub runs.
    printf '#!/usr/bin/env bash\necho "%s${*:+ $*}${GIT_DIR:+ in $GIT_DIR}" >> "$LOG"\n' "$stub" > "$REPO/$stub"
done
printf 'import os\nopen(os.environ["LOG"], "a").write("tests/test_unit.py\\n")\n' > "$REPO/tests/test_unit.py"
printf 'import unittest\nclass T(unittest.TestCase):\n    def test(self): pass\n' >> "$REPO/tests/test_unit.py"
chmod +x "$REPO"/scripts/* "$REPO"/tests/*.sh

git -C "$TMP" init -q repo
commit() { git -C "$REPO" -c user.name=Fixture -c user.email=fixture@example.invalid -c commit.gpgSign=false commit -q --allow-empty -m "$1"; }
commit base
BASE="$(git -C "$REPO" rev-parse HEAD)"

# Only these tools exist, so actionlint is missing until a stub adds it.
for tool in bash dirname env git python3 sh; do ln -s "$(command -v "$tool")" "$TMP/bin/$tool"; done
check() { : > "$LOG"; PATH="$TMP/bin" "$REPO/scripts/check" "$@" >"$TMP/out" 2>&1; }
ran() { grep -qxF -- "$1" "$LOG" || fail "did not run: $1"; }
skipped() { if grep -qF -- "$1" "$LOG"; then fail "ran: $1"; fi; }

check --core || fail 'refused a passing tree'
for step in scripts/verify.py scripts/check-changelog tests/test_unit.py tests/test-one.sh tests/test-two.sh; do ran "$step"; done
skipped --base
skipped scripts/check-dco
skipped scripts/qml_smoke.py
grep -q 'SKIPPED: actionlint' "$TMP/out" || fail 'did not say that actionlint is missing'
grep -q 'QML runtime deliberately skipped' "$TMP/out" || fail 'did not say that the QML test was skipped'

# shellcheck disable=SC2016
printf '#!/usr/bin/env bash\necho actionlint >> "$LOG"\n' > "$TMP/bin/actionlint"
chmod +x "$TMP/bin/actionlint"
git -C "$REPO" update-ref refs/remotes/origin/main "$BASE"
commit change
# Git exports GIT_DIR to a hook; the tests must not see it.
GIT_DIR="$REPO/.git" check || fail 'refused a passing branch'
ran "scripts/check-changelog --base $BASE"
ran "scripts/check-dco $BASE"
ran tests/test-one.sh
ran actionlint
ran scripts/qml_smoke.py

printf '#!/usr/bin/env bash\nexit 3\n' > "$REPO/tests/test-one.sh"
if check --core; then fail 'accepted a failing test'; fi
skipped tests/test-two.sh
echo 'OK: scripts/check runs every step and stops at the first failure'
