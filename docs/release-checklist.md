# Release checklist

Only the maintainer publishes releases. A release is a signed tag on `main`. The
workflow `release.yml` does the rest.

## 1. Prepare

- Choose the version: patch for fixes, minor for features, major when users must
  act or the required Dux Shell version changes.
- Check that the tag does not exist yet: `git ls-remote --tags origin`.
- On a branch, set `version` in `plugin.json`. The version lives nowhere else.
- In `CHANGELOG.md`, rename `## [Unreleased]` to `## [X.Y.Z] - YYYY-MM-DD` and add
  an empty `## [Unreleased]` above it.
- Run `scripts/check-builder-age --update`, which pins the newest fuzzing image that
  is a week old. Dependabot does not update it.
- If a file changed other than `MediaPlayerWidget.qml` and `MediaPlayerSettings.qml`,
  see [Updates without a restart](./architecture.md#updates-without-a-restart).
- If the look changed, run `scripts/screenshot.py` and look at every image.
- Read the release notes as they will be published:

```sh
scripts/check-changelog --notes --repository bernardopg/mediaPlayer
```

## 2. Check

```sh
scripts/check
```

Commit, then build the archives. They are made from the last commit, not from
uncommitted files:

```sh
scripts/package-release
```

The files land in `dist/`, which git ignores. Do not upload them by hand.

Try the version on a live shell with a real player: play, pause, skip, seek, change
each setting, and let the widget hide.

## 3. Merge

- Open a pull request and wait for all
  [required checks](./repository-rules.md#required-checks).
- Merge it, then wait for CI on `main`.

## 4. Tag

```sh
git fetch origin main
VERSION="$(git show origin/main:plugin.json | jq -r .version)"
git tag -s "v$VERSION" origin/main -m "v$VERSION"
git verify-tag "v$VERSION"
git push origin "v$VERSION"
```

A pushed tag cannot be moved or deleted. `release.yml` then:

1. checks that the tag matches `plugin.json`, is on `main` and is signed by a key
   in `.github/release-signing-keys.asc`;
2. runs the full CI again;
3. builds the archives and signs their build provenance;
4. publishes the release with the notes from `CHANGELOG.md`.

To add or replace a signing key, change that file in a pull request before tagging.

## 5. Verify

The release must have four files: `mediaPlayer-vX.Y.Z.zip`, `.tar.gz`, `.sha256` and
`.intoto.jsonl`. Download and verify them as described in
[Verifying a release](../.github/SECURITY.md#verifying-a-release).

Check that the version reaches users with `dms plugins update mediaPlayer`. The
registry installs from `main`. Its entry only needs a pull request in
[dux-plugin-registry](https://github.com/duxlabs-dev/dux-plugin-registry) when the
description, the requirements or the repository address change.

If something is wrong, publish a new patch version.
