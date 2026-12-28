# Development gates

Every check that CI runs is a script in this repository, so it can also run on
your machine.

## Run the checks

```sh
scripts/check --core   # everything that needs no desktop session
scripts/check          # the same, then the QML smoke test
```

| Step | Needs | `--core` |
| --- | --- | --- |
| `scripts/verify.py` | Python 3.10 or newer | Yes |
| `scripts/check-changelog` | Python 3 | Yes |
| `scripts/check-changelog --base` and `scripts/check-dco`, on a branch | `origin/main` fetched | Yes |
| Python tests in `tests/test_*.py` | Python 3 | Yes |
| Shell tests in `tests/test-*.sh` | bash, Node.js 22.15 or newer | Yes |
| `actionlint` | `actionlint`, skipped without it | Yes |
| `scripts/qml_smoke.py` | See [QML smoke test](#qml-smoke-test) | No |

`tests/test-qml-lint.sh` needs `qmllint` from Qt 6 and `tests/test-shell-scripts.sh`
needs `shellcheck`. On your machine each one prints `SKIPPED` when its tool is
missing. In CI a missing tool is a failure.

## What each check covers

| File | What it checks |
| --- | --- |
| `scripts/verify.py` | Manifest fields, permissions and version; forbidden code (`Dank*` components, `Process`, `curl`, `/tmp/`, `I18n.tr`, a fixed install path); timers that never stop; settings keys saved and read on both sides; translation keys and placeholders. |
| `tests/test_verify.py` | That `verify.py` refuses what it should. |
| `tests/test_repository.py` | Actions pinned by commit, required checks that match the CI jobs, and every test file run by CI. |
| `tests/media_format.test.mjs` | The helpers in `MediaFormat.js`. `tests/test-media-format.sh` runs it and requires 100% coverage of that file. |
| `tests/test-qml-lint.sh` | QML syntax, duplicate ids and duplicate bindings. It does not resolve Dux Shell types. |
| `tests/test-shell-scripts.sh` | Syntax, executable bit and `shellcheck` for every script. |
| `tests/test-changelog.sh`, `tests/test-dco.sh` | The two scripts that guard pull requests. |
| `tests/test-package-release.sh` | That a release archive is complete and free of development files. |

## QML smoke test

`scripts/qml_smoke.py` runs the real widget with the real Dux Shell modules and a
fake media player. It starts a private D-Bus session with `tests/fake_mpris.py`
and an isolated Quickshell with a temporary `HOME`, so it does not touch the
running shell. It then:

- loads the settings page and shows a playing track with its length;
- checks that the album art and the waves move while playing, and stop with
  *Reduce motion* and with animations turned off;
- clicks next, pause and previous, and checks that the player received them;
- changes the settings and checks that the widget applies them;
- stops the player and checks hiding and the empty state.

Any QML error in the log fails the test. A small window appears for a few seconds.
Images are saved to `test-results/`, which git ignores.

Requirements:

- a Wayland session with layer-shell support;
- `quickshell`, or a `dms` that has the `qs` command;
- `dbus-run-session` and PyGObject;
- the Dux Shell QML tree. The script looks in the running shell's folder,
  `~/.config/quickshell/dms` and `/usr/share/quickshell/dms`. Set `DMS_QML_ROOT` for
  another place.

`scripts/ci-smoke` runs the same test in a headless `sway`, without a desktop
session. It needs `sway`, Mesa's software renderer and `DMS_QML_ROOT` set to the
`quickshell/` folder of a Dux Shell checkout.

## CI

`.github/workflows/ci.yml` runs on every pull request, on every push to `main` and
as part of a release.

| Check | Runs |
| --- | --- |
| Changelog integrity | `scripts/check-changelog`, `tests/test-changelog.sh` |
| DCO sign-off | `scripts/check-dco`, `tests/test-dco.sh` |
| Metadata | `scripts/verify.py`, `tests/test_repository.py` |
| Workflow lint | `actionlint` |
| Release packaging | `scripts/package-release`, `tests/test-package-release.sh` |
| Shell scripts | `tests/test-shell-scripts.sh` |
| Unit tests | `tests/test-media-format.sh`, `tests/test_verify.py` |
| QML lint | `tests/test-qml-lint.sh` |
| QML runtime (minimum) | `scripts/ci-smoke` with Dux Shell v2.0.0 |
| QML runtime (current) | `scripts/ci-smoke` with Dux Shell v2.2.1 |

Both runtime checks run on Arch Linux with Dux Shell sources pinned to a commit.

`.github/workflows/security.yml` runs on every pull request, on every push to
`main` and weekly.

| Check | Runs |
| --- | --- |
| Secret scan | gitleaks and TruffleHog over the full history |
| Workflow security audit | zizmor, failing on medium or higher findings |

All twelve are required to merge. See
[Repository rules](./repository-rules.md#required-checks).

Three more run without blocking a merge: CodeQL through GitHub's default setup
(workflows, JavaScript and Python), `scorecard.yml` for the OpenSSF Scorecard, and
`labeler.yml`, which labels pull requests by path.

To repeat the security checks locally:

```sh
gitleaks git --no-banner --redact .
GH_TOKEN="$(gh auth token)" zizmor --min-severity=medium .github/workflows
```

## Pre-push hook

The hook is optional. Turn it on once per clone:

```sh
git config --local core.hooksPath .githooks
```

It runs `scripts/check --core` and, when `gitleaks` is installed, scans the commits
being pushed. If you already use `core.hooksPath`, call `.githooks/pre-push` from
your own hook instead.

## Screenshot

`scripts/screenshot.py` renders `assets/screenshot.png` from whatever is playing at
that moment. It uses the real session bus, so start some music first.
