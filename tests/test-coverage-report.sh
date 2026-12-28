#!/usr/bin/env bash
# scripts/coverage-report counts shell statements, not lines, and refuses low
# coverage, a script that nothing runs, an entry without its file and a stale badge.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
fail() { echo "FAIL: $*" >&2; cat "$TMP/out" >&2; exit 1; }
mkdir -p "$TMP/scripts/__pycache__" "$TMP/tests" "$TMP/docs" "$TMP/coverage/merged/kcov-merged"
touch "$TMP/scripts/__pycache__/ignored.pyc"
# A link: the report works on the tree it is called in.
ln -s "$ROOT/scripts/coverage-report" "$TMP/scripts/"
printf '# Comment\n\nscripts/coverage-report under test here\n' > "$TMP/tests/coverage-exclude.txt"
report() { "$TMP/scripts/coverage-report" "$@" >"$TMP/out" 2>&1; }
refuse() {
    if report; then fail "accepted: $1"; fi
    grep -qF -- "$1" "$TMP/out" || fail "expected: $1"
}
# measure SHELL_LINES PYTHON_FILES: what kcov and coverage.py found.
measure() {
    printf '{"coverage": {"scripts/sample": {%s}}}' "$1" > "$TMP/coverage/merged/kcov-merged/codecov.json"
    printf '{"files": {%s}}' "$2" > "$TMP/coverage/python.json"
}

cat > "$TMP/scripts/sample" <<'SAMPLE'
a=1
cat <<EOF
body $a
EOF
awk '
  { print }
' file
c=3 \
  d
echo "it's #not a \"comment\""
cat <<-'TABBED'
	inside
	TABBED
e=4 # a 'comment'
q="$(printf '%s' "$(echo "\"")
  WHERE a = 'b'
")"
echo "$q"
arr=(-H "a (b)"
  -H c)
case "$q" in
  a) ;;
  *) if true; then
      echo b
    fi ;;
esac
{
  echo c
} >"$TMP/out"
SAMPLE
# kcov lists every line. The statements start on lines 1, 2, 5, 8, 10, 11, 14, 15,
# 18, 19, 21, 23, 24 and 28; the string of line 5 has its hit on its last line.
RUN='"1":1,"2":"1/1","3":0,"4":0,"5":0,"6":0,"7":1,"8":1,"9":0,"10":1,"11":1,"12":0,"13":0,"14":1,"15":1,"16":0,"17":0,"18":1,"19":1,"20":0,"21":1,"22":0,"23":1,"24":1,"25":0,"28":1,"29":0'
measure "$RUN" ''
printf '{"coverage": 100}' > "$TMP/docs/badges.json"
report || fail 'refused full coverage'
# shellcheck disable=SC2016
grep -qxF '| `scripts/sample` | 100.00% | 14/14 |  |' "$TMP/out" || fail 'wrong statement count'
# shellcheck disable=SC2016
grep -qxF '| `scripts/coverage-report` | under test here |' "$TMP/out" || fail 'the reason is not shown'
cmp -s "$TMP/out" "$TMP/coverage/summary.md" || fail 'summary.md differs from the output'

# Two statements did not run: 85.71%, stated as 85.
LESS="$(sed 's/"2":"1\/1"/"2":"0\/1"/; s/"11":1/"11":0/' <<<"$RUN")"
measure "$LESS" ''
refuse 'coverage 85.71% is below the 97% minimum'
refuse '| 85.71% | 12/14 | 2, 11 |'
refuse 'docs/badges.json says 100%, measured 85%'
if report --write-badge; then fail 'writing the badge hid the low coverage'; fi
[ "$(cat "$TMP/docs/badges.json")" = $'{\n  "coverage": 85\n}' ] || fail 'wrong badge'

# A Python script brings its own statements.
printf '#!/usr/bin/env python3\n' > "$TMP/scripts/tool"
refuse 'scripts/tool: no test runs it'
measure "$RUN" '"scripts/tool": {"executed_lines": [2, 3, 4], "missing_lines": [5]}'
refuse '| 75.00% | 3/4 | 5 |'

# A script that nothing runs is refused, whatever the total says.
printf '#!/usr/bin/env bash\necho new\n' > "$TMP/scripts/new"
refuse 'scripts/new: no test runs it'
rm "$TMP/scripts/new"
echo 'scripts/new was removed' >> "$TMP/tests/coverage-exclude.txt"
refuse 'tests/coverage-exclude.txt: scripts/new does not exist'
echo 'OK: coverage-report counts statements and enforces the minimum, the list and the badge'
