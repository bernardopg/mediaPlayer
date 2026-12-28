#!/usr/bin/env bash
# scripts/coverage measures a small repository with the real kcov and coverage.py,
# and fails for a suite that fails, a script that nothing runs and a missing tool.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
if ! command -v kcov >/dev/null || ! python3 -c 'import coverage' 2>/dev/null; then
    [ -z "${CI:-}" ] || { echo 'FAIL: kcov and coverage.py are required' >&2; exit 1; }
    echo 'SKIPPED: kcov or coverage.py not found'
    exit 0
fi
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
fail() { echo "FAIL: $*" >&2; cat "$TMP/out" >&2; exit 1; }
REPO="$TMP/repo"
mkdir -p "$REPO/scripts" "$REPO/tests" "$REPO/docs" "$TMP/no-kcov" "$TMP/no-coverage"
cp "$ROOT/scripts/coverage" "$REPO/scripts/"
ln -s "$ROOT/scripts/coverage-report" "$REPO/scripts/"
printf 'scripts/coverage fixture\nscripts/coverage-report fixture\ntests/test-excluded.sh fixture\n' > "$REPO/tests/coverage-exclude.txt"
printf '{"coverage": 100}\n' > "$REPO/docs/badges.json"
printf '#!/bin/sh\n[ "$1" = hello ] || {\n    exit 1\n}\necho "$1"\n' > "$REPO/scripts/greet"
printf '#!/usr/bin/env python3\nimport sys\nif sys.argv[1:]:\n    print("arguments")\nprint("done")\n' > "$REPO/scripts/tool"
printf '#!/usr/bin/env bash\nscripts/greet hello\n! scripts/greet\nscripts/tool\n' > "$REPO/tests/test-shell.sh"
printf '#!/usr/bin/env bash\nexit 1\n' > "$REPO/tests/test-excluded.sh"
cat > "$REPO/tests/test_tool.py" <<'PY'
import subprocess
import unittest


class ToolTest(unittest.TestCase):
    def test_arguments(self):
        self.assertIn("arguments", subprocess.check_output(["scripts/tool", "x"], text=True))
PY
chmod +x "$REPO"/scripts/* "$REPO"/tests/*.sh
measure() { "$REPO/scripts/coverage" >"$TMP/out" 2>&1; }

# Each suite runs one side of scripts/tool, so both results must be combined.
measure || fail 'refused a repository with full coverage'
# shellcheck disable=SC2016
for row in '| `scripts/greet` | 100.00% | 3/3 |  |' '| `scripts/tool` | 100.00% | 4/4 |  |'; do
    grep -qxF "$row" "$TMP/out" || fail "missing row: $row"
done

rm "$REPO/tests/test_tool.py"
printf '#!/usr/bin/env bash\necho new\n' > "$REPO/scripts/new"
if measure; then fail 'accepted untested code'; fi
for problem in 'scripts/new: no test runs it' 'is below the 97% minimum' 'docs/badges.json says 100%'; do
    grep -qF "$problem" "$TMP/out" || fail "expected: $problem"
done

printf '#!/usr/bin/env bash\necho broken\nexit 3\n' > "$REPO/tests/test-shell.sh"
if measure; then fail 'accepted a failing suite'; fi
grep -qF 'FAIL (exit 3): tests/test-shell.sh' "$TMP/out" || fail 'did not name the failing suite'
grep -qx broken "$TMP/out" || fail 'did not show the log of the failing suite'

for tool in bash dirname env python3; do ln -s "$(command -v "$tool")" "$TMP/no-kcov/$tool"; done
if PATH="$TMP/no-kcov" measure; then fail 'ran without kcov'; fi
grep -qx 'kcov is required' "$TMP/out" || fail 'did not ask for kcov'
echo 'raise ImportError' > "$TMP/no-coverage/coverage.py"
if PYTHONPATH="$TMP/no-coverage" measure; then fail 'ran without coverage.py'; fi
grep -qx 'coverage.py is required' "$TMP/out" || fail 'did not ask for coverage.py'
echo 'OK: scripts/coverage measures shell and Python scripts and refuses what is not covered'
