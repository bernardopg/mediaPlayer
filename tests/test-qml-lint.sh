#!/usr/bin/env bash
# Syntax gate for the QML files, with Qt 6 qmllint: the Qt 5 one rejects
# `pragma ComponentBehavior: Bound`. Only categories that need no type
# information are on, because the qs.* modules exist only inside the shell.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

qmllint=""
for candidate in "${QMLLINT:-}" /usr/lib/qt6/bin/qmllint qmllint6 qmllint; do
    [ -n "$candidate" ] && command -v "$candidate" >/dev/null || continue
    case "$("$candidate" --version 2>/dev/null)" in
        "qmllint "[6-9].*) qmllint="$candidate"; break ;;
    esac
done
if [ -z "$qmllint" ]; then
    echo "Qt 6 qmllint not found (Arch: qt6-declarative; or set QMLLINT)" >&2
    [ -z "${CI:-}" ] || exit 1
    echo "SKIPPED: QML lint"
    exit 0
fi

lint() {
    "$qmllint" --ignore-settings --only-explicit-categories --max-warnings 0 \
        --syntax error --syntax.duplicate-ids error --syntax.id-quotation error \
        --duplicate-property-binding error "$@"
}

mapfile -d '' -t files < <(find . -path './.?*' -prune -o -name '*.qml' -print0 | sort -z)
[ "${#files[@]}" -gt 0 ] || { echo "FAIL: no QML files" >&2; exit 1; }
lint "${files[@]}"

# The gate must still refuse malformed files, and accept unknown qs.* imports.
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
fixture() { printf 'pragma ComponentBehavior: Bound\nimport QtQuick\nimport qs.Common\n%s\n' "$1" > "$TMP/Fixture.qml"; }
fixture 'Item { width: Theme.spacingM }'
lint "$TMP/Fixture.qml" || { echo "FAIL: rejected a valid file" >&2; exit 1; }
for bad in \
    'Item { width: 1' \
    'Item { property int x: = 3 }' \
    'Item { function f() { let a = ; } }' \
    'Item { Item { id: a } Item { id: a } }' \
    'Item { width: 1; width: 2 }'; do
    fixture "$bad"
    if lint "$TMP/Fixture.qml" >/dev/null 2>&1; then
        echo "FAIL: accepted malformed QML: $bad" >&2
        exit 1
    fi
done
echo "OK: ${#files[@]} QML files parse with $("$qmllint" --version)"
