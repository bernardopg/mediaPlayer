#!/usr/bin/env bash
# Every tracked or new script parses, is executable and passes shellcheck.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

status=0
scripts=()
while IFS= read -r -d '' file; do
    [ -f "$file" ] || continue
    IFS= read -r shebang < "$file" || true
    case "$shebang" in '#!'*) ;; *) continue ;; esac
    if [ ! -x "$file" ]; then
        echo "::error::Not executable: $file" >&2
        status=1
    fi
    case "$shebang" in *bash | */sh) ;; *) continue ;; esac
    bash -n "$file" || status=1
    scripts+=("$file")
done < <(git ls-files -z --cached --others --exclude-standard -- scripts tests .githooks .clusterfuzzlite)
[ "${#scripts[@]}" -gt 0 ] || { echo "FAIL: no shell scripts found" >&2; exit 1; }

if command -v shellcheck >/dev/null; then
    shellcheck -S warning "${scripts[@]}" || status=1
else
    echo "shellcheck not found" >&2
    [ -z "${CI:-}" ] || exit 1
    echo "SKIPPED: shellcheck"
fi
[ "$status" -eq 0 ] || exit "$status"
echo "OK: ${#scripts[@]} shell scripts"
