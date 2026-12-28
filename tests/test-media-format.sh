#!/usr/bin/env bash
# Run the MediaFormat.js unit tests and require full coverage of the library.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
OUT="$(mktemp)"
trap 'rm -f "$OUT"' EXIT

run() {
    node --test --test-reporter=spec --experimental-test-coverage \
        --test-coverage-include=MediaFormat.js \
        --test-coverage-lines=100 --test-coverage-branches=100 --test-coverage-functions=100 \
        "$@" tests/media_format.test.mjs >"$OUT" 2>&1
}

if ! run; then
    cat "$OUT"
    echo "FAIL: unit tests or MediaFormat.js coverage below 100% (needs Node.js 22.15 or newer)" >&2
    exit 1
fi
cat "$OUT"
# Node reports 100% when it measured no file at all, so ask for the file's row.
grep -E 'MediaFormat\.js +\|' "$OUT" >/dev/null || {
    echo "FAIL: the coverage report does not include MediaFormat.js" >&2
    exit 1
}
# The threshold is real only if skipping some tests breaks it.
if run --test-name-pattern=formatTime; then
    echo "FAIL: coverage threshold accepted a partial test run" >&2
    exit 1
fi
echo "OK: MediaFormat.js unit tests, 100% covered"
