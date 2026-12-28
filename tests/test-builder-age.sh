#!/usr/bin/env bash
# Exercise the builder quarantine with a local repository and an offline registry.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$TMP/bin" "$TMP/repo/.clusterfuzzlite"
printf '#!/bin/sh\nprintf "%%s\\n" "$REGISTRY"\n' > "$TMP/bin/curl"
chmod +x "$TMP/bin/curl"
export PATH="$TMP/bin:$PATH" REGISTRY=
cd "$TMP/repo"
git init -q
file=.clusterfuzzlite/Dockerfile
image=gcr.io/oss-fuzz-base/base-builder-python
old="sha256:$(printf '%064d' 1)"
new="sha256:$(printf '%064d' 2)"
commit() {
    git add "$file"
    git -c user.name=Fixture -c user.email=fixture@example.invalid -c commit.gpgSign=false commit -qm fixture --allow-empty
    git rev-parse HEAD
}
uploaded() {
    REGISTRY="$(jq -nc --arg key "$1" --argjson days "$2" \
        '{manifest: {($key): {timeUploadedMs: ((now - $days * 86400) * 1000 | floor | tostring)}}}')"
}
gate() { "$ROOT/scripts/check-builder-age" "$@"; }
reject() {
    local label="$1" reason="$2"; shift 2
    if gate "$@" >"$TMP/output" 2>&1; then
        echo "FAIL: accepted $label" >&2; exit 1
    fi
    grep -qF -- "$reason" "$TMP/output" || { echo "FAIL: $label refused for another reason:" >&2; cat "$TMP/output" >&2; exit 1; }
}

git -c user.name=Fixture -c user.email=fixture@example.invalid -c commit.gpgSign=false commit -qm empty --allow-empty
empty="$(git rev-parse HEAD)"
printf 'FROM %s@%s\n' "$image" "$old" > "$file"
first="$(commit)"
uploaded "$old" 8
gate "$empty" >/dev/null
uploaded "$old" 6
reject 'a new Dockerfile with a young builder' 'at least seven days old' "$empty"

printf 'FROM %s@%s\n' "$image" "$new" > "$file"
second="$(commit)"
uploaded "$new" 6
reject 'a six-day-old builder' 'at least seven days old' "$first"
uploaded "$old" 30
reject 'a builder the registry does not list' 'null' "$first"
REGISTRY='{}'
reject 'missing registry data' 'null' "$first"
uploaded "$new" 8
gate "$first" >/dev/null

# Without a new pin the registry is not asked.
REGISTRY='unreachable'
gate "$second" >/dev/null
printf 'RUN true\n' >> "$file"
third="$(commit)"
gate "$second" >/dev/null

uploaded "$new" 30
for from in "$image:latest" "$image" "example.invalid/base-builder-python@$new" "$image@$new AS build"; do
    printf 'FROM %s\n' "$from" > "$file"
    commit >/dev/null
    reject "FROM $from" 'Expected one digest-pinned' "$third"
done
printf 'FROM %s@%s\nFROM %s@%s\n' "$image" "$new" "$image" "$old" > "$file"
commit >/dev/null
reject 'a second FROM' 'Expected one digest-pinned' "$third"
reject 'a branch name as the base' 'full commit SHA' main

# --update pins the newest image that is old enough, whatever the registry's order.
aged="sha256:$(printf '%064d' 3)"
REGISTRY="$(jq -nc --arg old "$old" --arg new "$new" --arg aged "$aged" '
    def at(days): {timeUploadedMs: ((now - days * 86400) * 1000 | floor | tostring)};
    {manifest: {($old): at(30), ($aged): at(8), ($new): at(1), broken: {timeUploadedMs: "0"}}}')"
printf '# Builder\nFROM %s@%s\nRUN true\n' "$image" "$old" > "$file"
gate --update >/dev/null
printf '# Builder\nFROM %s@%s\nRUN true\n' "$image" "$aged" | diff -u - "$file"
gate --update >/dev/null
uploaded "$new" 6
reject 'an update without an aged builder' 'No builder in the registry' --update
REGISTRY='unreachable'
reject 'an update without the registry' 'No builder in the registry' --update
uploaded "$new" 8
printf 'FROM %s:latest\n' "$image" > "$file"
reject 'an update of a builder without a digest' 'Expected a digest-pinned' --update
echo 'OK: builder quarantine'
