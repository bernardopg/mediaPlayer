#!/usr/bin/env bash
# Run the unit tests of the JavaScript libraries and require full coverage of both.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
OUT="$(mktemp)"
trap 'rm -f "$OUT"' EXIT

run() {
    node --test --test-reporter=spec --experimental-test-coverage \
        --test-coverage-include=MediaFormat.js --test-coverage-include=parts/Scene.js \
        --test-coverage-lines=100 --test-coverage-branches=100 --test-coverage-functions=100 \
        "$@" tests/media_format.test.mjs >"$OUT" 2>&1
}

if ! run; then
    cat "$OUT"
    echo "FAIL: unit tests or JavaScript coverage below 100% (needs Node.js 22.15 or newer)" >&2
    exit 1
fi
cat "$OUT"
# Node reports 100% when it measured no file at all, so ask for each file's row.
for file in MediaFormat Scene; do
    grep -E "$file\.js +\|" "$OUT" >/dev/null || {
        echo "FAIL: the coverage report does not include $file.js" >&2
        exit 1
    }
done
# The threshold is real only if skipping some tests breaks it.
if run --test-name-pattern=formatTime; then
    echo "FAIL: coverage threshold accepted a partial test run" >&2
    exit 1
fi
echo "OK: MediaFormat.js and parts/Scene.js unit tests, 100% covered"
