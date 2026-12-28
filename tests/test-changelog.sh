#!/usr/bin/env bash
# Exercise the executable changelog contract in an isolated Git repository.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
printf '{"version":"1.0.0"}\n' > "$TMP/plugin.json"
printf '# Changes\n\n## [Unreleased]\n\n## 1.0.0 - 2026-09-30\n\n- Initial working release.\n' > "$TMP/CHANGELOG.md"
git -C "$TMP" init -q
git -C "$TMP" add plugin.json CHANGELOG.md
commit() { git -C "$TMP" -c user.name=Fixture -c user.email=fixture@example.invalid -c commit.gpgSign=false commit -qm "$1"; }
commit baseline
check() { "$ROOT/scripts/check-changelog" --root "$TMP" "$@"; }
reject() {
    local label="$1"; shift
    if check "$@" >"$TMP/output" 2>&1; then
        echo "FAIL: accepted $label" >&2; exit 1
    fi
}
check >/dev/null
reject 'PR with unchanged notes' --base HEAD
for content in '' '### Fixed' '<!-- - Invisible change. -->' '- TBD' '- ' $'```\n- Not a release note.\n```'; do
    printf '## [Unreleased]\n\n## 1.0.0\n\n%s\n' "$content" > "$TMP/CHANGELOG.md"
    reject 'empty/comment/placeholder-only release'
done
# Nothing after an unclosed comment or fence is visible on GitHub.
for content in '<!--\n- Invisible change.' '```sh\n- Not a release note.'; do
    printf "## [Unreleased]\n\n## 1.0.0\n\n$content\n" > "$TMP/CHANGELOG.md"
    reject 'unclosed comment or fence'
done
# A marker inside a note or a fence is only text and hides nothing after it.
for content in '- Strip \`<!--\` from notes.' '```\n<!--\n```\n- Visible change.' '- Visible <!-- aside --> change.'; do
    printf '## [Unreleased]\n\n## 1.0.0\n\n%b\n' "$content" > "$TMP/CHANGELOG.md"
    check >/dev/null
done
# Refused at once, not after minutes: unclosed markers used to take quadratic time.
python3 -c 'print("## [Unreleased]\n## 1.0.0\n" + "<!--" * 100000)' > "$TMP/CHANGELOG.md"
timeout 20 "$ROOT/scripts/check-changelog" --root "$TMP" >"$TMP/output" 2>&1 && { echo 'FAIL: accepted unclosed markers' >&2; exit 1; }
grep -q 'no substantive change bullets' "$TMP/output"
git -C "$TMP" checkout -q -- CHANGELOG.md
printf '[]\n' > "$TMP/plugin.json"
reject 'a manifest that is not an object'
grep -q 'must be major.minor.patch' "$TMP/output"
python3 -c 'print("[" * 200000)' > "$TMP/plugin.json"
reject 'a manifest nested too deeply'
grep -q '^Changelog validation failed: ' "$TMP/output"
git -C "$TMP" checkout -q -- plugin.json
printf '## 1.0.0\n- One change.\n## [1.0.0]\n- Another change.\n' > "$TMP/CHANGELOG.md"
reject 'duplicate version sections'
printf '## [Unreleased]\n- Fix the seekbar gesture.\n## [1.0.0] - 2026-09-30\n- Initial working release.\n' > "$TMP/CHANGELOG.md"
check --base HEAD >/dev/null
printf '## [Unreleased]\n\n## 1.1.0 - 2026-09-30\n- See [setup](./docs/setup.md) and [usage](docs/usage.md).\n- Keep [external](https://example.invalid/x) and [anchor](#section).\n\n| ![Low card](./assets/strip.png) | ![Remote](https://example.invalid/y.png) |\n\n## 1.0.0\n- Initial working release.\n' > "$TMP/CHANGELOG.md"
printf '{"version":"1.1.0"}\n' > "$TMP/plugin.json"
check --base HEAD >/dev/null
check --notes --repository example/plugin --tag v1.1.0 > "$TMP/notes"
python3 - "$TMP/notes" <<'PY'
from pathlib import Path
import sys
notes = Path(sys.argv[1]).read_text()
# Emitted Markdown is the release-body protocol, not implementation source.
assert 'https://github.com/example/plugin/blob/v1.1.0/docs/setup.md' in notes
assert 'https://github.com/example/plugin/blob/v1.1.0/docs/usage.md' in notes
# An image must point at the file, not at the page that shows it.
assert '![Low card](https://github.com/example/plugin/raw/v1.1.0/assets/strip.png)' in notes
assert '![Remote](https://example.invalid/y.png)' in notes
assert 'https://example.invalid/x' in notes and '](#section)' in notes
assert 'Initial working release.' not in notes
PY
check --notes --repository org-name/repo.name_1 >/dev/null
for repo in org /repo org/ org/repo/extra org/.. './repo' 'org/repo?' "$(printf '%010000d' 0 | tr 0 -)/bad!"; do
    reject 'invalid repository' --notes --repository "$repo"
done
reject 'tag/manifest mismatch' --tag v1.0.0
printf '{"version":"0.9.0"}\n' > "$TMP/plugin.json"
printf '## [Unreleased]\n## 0.9.0\n- Downgrade release.\n' > "$TMP/CHANGELOG.md"
reject 'version rollback' --base HEAD
printf '{"version":"1.0"}\n' > "$TMP/plugin.json"
reject 'a version without a patch number'
git -C "$TMP" checkout -q -- plugin.json
printf '## 1.0.0' > "$TMP/CHANGELOG.md"
reject 'a version heading that ends the file'

# This base has no Unreleased section and already lists 1.1.0.
printf '## 1.1.0\n- Early notes.\n## 1.0.0\n- Initial working release.\n' > "$TMP/CHANGELOG.md"
git -C "$TMP" add CHANGELOG.md
commit 'unusual base'
sed -i '1i ## [Unreleased]\n- Fix the seekbar gesture.' "$TMP/CHANGELOG.md"
check --base HEAD >/dev/null
printf '{"version":"1.1.0"}\n' > "$TMP/plugin.json"
reject 'a version that the base already lists' --base HEAD
git -C "$TMP" checkout -q -- plugin.json CHANGELOG.md

# Dependabot cannot write a note: its dependency bumps pass, and nothing else does.
BASE="$(git -C "$TMP" rev-parse HEAD)"
bot='dependabot[bot]'
reject 'an empty bot PR' --base "$BASE" --author "$bot"
mkdir -p "$TMP/.github/workflows"
printf 'name: CI\n' > "$TMP/.github/workflows/ci.yml"
git -C "$TMP" add .github/workflows/ci.yml
commit 'ci(deps): bump an action'
check --base "$BASE" --author "$bot" >/dev/null
reject 'a workflow change by a person' --base "$BASE" --author someone
reject 'a workflow change by an unknown author' --base "$BASE"
reject 'a lookalike login' --base "$BASE" --author 'dependabot'
# Each case is one bot commit on top of the base that touches a single file.
bump() {
    git -C "$TMP" checkout -q --detach "$BASE"
    mkdir -p "$TMP/$(dirname "$1")"
    printf 'changed\n' > "$TMP/$1"
    git -C "$TMP" add -- "$1"
    commit "ci(deps): touch $1"
}
for path in .github/workflows/ci.yaml .clusterfuzzlite/Dockerfile \
    tests/fuzz/requirements.txt tests/fuzz/package.json tests/fuzz/package-lock.json; do
    bump "$path"
    check --base "$BASE" --author "$bot" >/dev/null
    reject "$path by a person" --base "$BASE" --author someone
done
for path in Extra.qml .github/dependabot.yml .github/workflows/nested/ci.yml .clusterfuzzlite/build.sh \
    .clusterfuzzlite/Dockerfile.bak tests/fuzz/fuzz_verify.py tests/fuzz/common.py tests/requirements.txt \
    tests/fuzz/nested/package.json package.json x/tests/fuzz/requirements.txt; do
    bump "$path"
    reject "a bot PR that changes $path" --base "$BASE" --author "$bot"
done
# One other file is enough to need a note.
bump tests/fuzz/requirements.txt
printf 'Item {}\n' > "$TMP/Extra.qml"
git -C "$TMP" add Extra.qml
commit 'feat: more than a bump'
reject 'a bot PR that also changes the plugin' --base "$BASE" --author "$bot"
printf 'OK: release/PR changelog rejection, exact extraction, version advance and immutable links\n'
