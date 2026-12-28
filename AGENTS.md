# Repository Guidelines

## Scope and layout

Media Player is a desktop widget plugin for Dux Shell (DMS) 2.0, plugin id
`mediaPlayer`.

```text
plugin.json                Manifest; the only place that holds the version
MediaPlayerWidget.qml      The widget
MediaPlayerSettings.qml    Its settings page
MediaFormat.js             Pure helpers: time format, percent settings, wave geometry
parts/                     Background styles, window cover and the helpers in Scene.js
translations/*.json        One catalog per locale, all with the same keys
scripts/check              Runs every check; --core skips the QML smoke test
scripts/verify.py          Manifest, sources, settings keys and translations
scripts/check-changelog    Changelog rules and release notes
scripts/check-dco          Signed-off-by on every commit
scripts/package-release    Release archives from HEAD, into dist/
scripts/qml_smoke.py       Runs the widget with the real DMS modules
scripts/coverage           Statement coverage of scripts/; needs kcov and coverage.py
scripts/coverage-report    Its rules: minimum, unlisted scripts and README badge
scripts/render-contributors  Contributor grid in both READMEs; needs gh
scripts/check-builder-age  Refuses a fuzzing image younger than a week; --update pins an older one
scripts/ci-smoke           The same in a headless sway, for CI
scripts/screenshot.py      Renders the images in assets/
tests/fake_mpris.py        The fake player of the smoke test and the images
tests/demo/                Artwork of the demo track in the images
tests/coverage-exclude.txt What coverage leaves out, with reasons
tests/fuzz/                Fuzz harnesses; tests/fuzz/run starts them all
tests/test-*.sh            Shell tests, each one also run by ci.yml
tests/test_*.py            Python tests, each one also run by ci.yml
tests/media_format.test.mjs  Unit tests for MediaFormat.js and parts/Scene.js
docs/                      User and maintainer guides; README.pt-BR.md mirrors README.md
.github/repository-rules/  Versioned GitHub rulesets
.tasks/                    Open work, one entry per task
```

How the parts work together is in [docs/architecture.md](docs/architecture.md).

## Development and verification

```sh
scripts/check --core                              # portable checks
scripts/check                                     # also the QML smoke test
scripts/check-changelog --base origin/main        # changelog rule for a pull request
scripts/check-dco origin/main                     # sign-off rule for a pull request
dms ipc call plugins reload mediaPlayer           # reload in a running shell
dms ipc call plugin-scan rescan mediaPlayer       # after adding or renaming a file
```

The full run needs Wayland, DMS 2.0 and `quickshell` or a `dms` with the `qs`
command. Never report `--core` as a QML validation. Renamed files may also need a
shell restart, which is the user's call. Each check and its CI job are listed in
[docs/development-gates.md](docs/development-gates.md).

## Style and safety

Four-space indentation, DMS `D*` components and Theme tokens. Read media state
from `MprisController`, `TrackArtService` and `DSeekbar`; do not spawn
processes, download files or write outside the plugin folder. No repeating
timers that always run and no per-frame repainting; gate animations on
playback, visibility, windows on top and `SettingsData.reduceMotion`. A running shell
does not see a file added to or changed in an existing folder, except the widget and
the settings page ([why](docs/architecture.md#updates-without-a-restart)). Every user-facing string
goes through `I18n.trFor("mediaPlayer", ...)` with a literal id and text, and
every catalog in `translations/` carries the same keys.

A setting has the same key and the same default in the widget and in the settings
page. A change of either also updates `README.md`, `docs/README.pt-BR.md` and
`docs/configuration.md`.

## Contributions

Conventional Commits, each one signed off with `git commit -s`. `main` is
protected: every change goes through a pull request with green required checks
([docs/repository-rules.md](docs/repository-rules.md)). Pull requests describe the
user-visible change, add a bullet under `## [Unreleased]` in `CHANGELOG.md`, update
docs and translations, and list the checks actually run. A new test file must also
run in `ci.yml`. Do not change the plugin id, publish releases, move a tag, or
restart the user's shell as part of routine checks. Releases follow
[docs/release-checklist.md](docs/release-checklist.md).
