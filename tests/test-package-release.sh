#!/usr/bin/env bash
# scripts/package-release builds an installable archive and refuses one that
# would not install. Each case runs in a throwaway repository made from the
# working tree, so it also covers changes that are not committed yet.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
fail() { echo "FAIL: $*" >&2; exit 1; }
VERSION="$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["version"])' "$ROOT/plugin.json")"
NAME="mediaPlayer-v$VERSION"

# commit REPO [OPTION]: commit the index; -a adds changed files.
commit() { git -C "$1" -c user.name=Fixture -c user.email=fixture@example.invalid -c commit.gpgSign=false commit -qm fixture "${@:2}"; }
# fixture NAME: a repository holding the tracked and new files of this one.
fixture() {
    local repo="$TMP/$1" file
    git init -q "$repo"
    while IFS= read -r -d '' file; do
        [ -f "$ROOT/$file" ] || continue
        mkdir -p "$repo/$(dirname "$file")"
        cp -p "$ROOT/$file" "$repo/$file"
        printf '%s\0' "$file"
    done < <(git -C "$ROOT" ls-files -z --cached --others --exclude-standard) > "$TMP/files"
    git -C "$repo" add --pathspec-from-file="$TMP/files" --pathspec-file-nul
    commit "$repo"
    printf '%s' "$repo"
}
# refuse REPO MESSAGE [TAG]: packaging fails and says why.
refuse() {
    if "$1/scripts/package-release" "${3:-v$VERSION}" "$TMP/dist" >"$TMP/out" 2>&1; then
        fail "packaged despite: $2"
    fi
    grep -qF -- "$2" "$TMP/out" || fail "expected '$2', got: $(tail -n 3 "$TMP/out")"
}

repo="$(fixture complete)"
"$repo/scripts/package-release" >"$TMP/out" 2>&1 || fail "refused a complete tree: $(cat "$TMP/out")"
(cd "$repo/dist" && sha256sum --check --strict --quiet "$NAME.sha256")
[ -z "$(git -C "$repo" status --porcelain)" ] || fail "packaging left files that git does not ignore"
refuse "$repo" "does not match plugin.json version v$VERSION" v0.0.1

for file in MediaFormat.js MediaPlayerSettings.qml translations/pt.json LICENSE; do
    repo="$(fixture "missing-${file//\//-}")"
    git -C "$repo" rm -q --cached "$file"
    commit "$repo"
    refuse "$repo" "Release archive is missing $file"
done

repo="$(fixture development-files)"
sed -i 's/^FILES=.*/FILES=(.)/' "$repo/scripts/package-release"
commit "$repo" -a
refuse "$repo" 'Release archive contains .gitattributes'

repo="$(fixture uncommitted-version)"
sed -i "s/\"version\": \"$VERSION\"/\"version\": \"99.0.0\"/" "$repo/plugin.json"
printf '# Changelog\n\n## [99.0.0]\n\n- Fixture release.\n' > "$repo/CHANGELOG.md"
refuse "$repo" "Archived plugin.json version is $VERSION but the working tree says 99.0.0" v99.0.0

# An entry outside the release directory would unpack next to the plugin.
# git archive never writes one, so a git shim adds it to both archives.
repo="$(fixture stray-entry)"
mkdir -p "$TMP/shim"
REAL_GIT="$(command -v git)"
cat > "$TMP/shim/git" <<SH
#!/usr/bin/env bash
case " \$* " in
    *" archive "*"--format=zip"*)
        "$REAL_GIT" "\$@" || exit
        out=""; prev=""; for a in "\$@"; do [ "\$prev" != -o ] || out="\$a"; prev="\$a"; done
        python3 -c 'import sys, zipfile; zipfile.ZipFile(sys.argv[1], "a").writestr("stray.txt", "outside")' "\$out"
        ;;
    *" archive "*"--format=tar"*)
        work="\$(mktemp -d)"
        "$REAL_GIT" "\$@" > "\$work/a.tar" || exit
        printf 'outside' > "\$work/stray.txt"
        tar -rf "\$work/a.tar" -C "\$work" stray.txt
        cat "\$work/a.tar"; rm -rf "\$work"
        ;;
    *) exec "$REAL_GIT" "\$@" ;;
esac
SH
chmod +x "$TMP/shim/git"
PATH="$TMP/shim:$PATH" refuse "$repo" "Release archive contains an entry outside $NAME/"

echo 'OK: package-release builds complete archives and refuses incomplete ones'
