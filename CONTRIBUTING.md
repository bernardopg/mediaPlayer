# Contributing

Bug reports, translations and fixes are welcome.

Everyone who takes part follows the [Code of Conduct](CODE_OF_CONDUCT.md). Roles
and decisions are described in [GOVERNANCE.md](GOVERNANCE.md). Report
vulnerabilities privately, as described in [SECURITY.md](.github/SECURITY.md),
never in a public issue.

## Setup

Clone the repository into your plugins folder:

```sh
git clone https://github.com/bernardopg/mediaPlayer ~/.config/dms/plugins/mediaPlayer
```

Dux Shell 2.0 and newer reads plugins from that folder. See
[Installation](docs/installation.md#plugin-directory) for older paths. Then add
the widget under **Settings → Desktop widgets**.

After editing QML, reload the plugin without restarting the shell:

```sh
dms ipc call plugins reload mediaPlayer
```

If you rename or add a QML file, run `dms ipc call plugin-scan rescan mediaPlayer`
first. The running shell caches the type list of the plugin folder, so a
renamed component may still need a shell restart (`dms restart`).

How the parts fit together is described in [Architecture](docs/architecture.md).

## Checks

```sh
scripts/check --core   # everything that needs no desktop session
scripts/check          # also the QML smoke test against the installed Dux Shell
```

The smoke test needs a Wayland session, `quickshell` (or a `dms` with Quickshell
built in), `dbus-run-session` and PyGObject. It never touches the running shell:
it uses a private D-Bus session and a temporary `HOME`. Set `DMS_QML_ROOT` if the
Dux Shell QML tree is not found. Run it for any QML change and say so in the pull
request. `--core` alone does not validate QML at runtime.

[Development gates](docs/development-gates.md) lists each check, its CI job and
the optional pre-push hook.

## Rules

- **Use the shell's services.** Media state comes from `MprisController`, art
  from `TrackArtService`, position from `DSeekbar`. Do not add `Process`,
  network calls or files outside the plugin folder.
- **No idle work.** No repeating timers that always run, no per-frame
  repainting. Animations pause when nothing plays, when the widget is hidden
  and when *Reduce motion* is on.
- **DMS 2.0 widgets only.** Use the `D*` components (`DIcon`, `DIconButton`,
  `DSeekbar`...), never the deprecated `Dank*` shims, and Theme tokens for
  colors, spacing and sizes.
- **Translatable text.** Wrap every user-facing string in
  `I18n.trFor("mediaPlayer", "...")` with the id and the text written literally,
  and add the term to every file in `translations/`. Keep English terms stable.
- **Keep the id.** `mediaPlayer` must not change; existing widgets depend on it.
- **Keep the docs true.** A change of behavior also changes the README, its
  [Portuguese version](docs/README.pt-BR.md) and the guide it affects.

`scripts/verify.py` enforces most of these.

### Adding a translation

Copy `translations/pt.json` to `translations/<locale>.json`, for example `es.json`
or `zh_CN.json`. Keep the keys and translate the values. `scripts/verify.py`
fails on a missing, stale or empty term.

## Changelog

Every pull request adds a bullet under `## [Unreleased]` in `CHANGELOG.md`, also
when it only changes docs or tooling. Describe the change as its reader will
notice it. The **Changelog integrity** check compares the section with the base
branch and refuses empty headings and placeholders. Pull requests from
Dependabot that only update pinned dependencies are exempt.

```sh
scripts/check-changelog --base origin/main
```

## Commits and pull requests

- Commits follow [Conventional Commits](https://www.conventionalcommits.org/)
  (`fix: keep the seekbar visible after a player switch`).
- Sign off every commit with `git commit -s`. See
  [Developer Certificate of Origin](#developer-certificate-of-origin).
- Keep one topic per pull request. Fill in the template: what changes for the
  user, which checks you ran, and screenshots for a visual change.

## Review process

1. CI runs on the pull request. All required checks must pass. They are listed in
   [Repository rules](docs/repository-rules.md#required-checks).
2. The maintainer reviews it. What the review looks at is in
   [GOVERNANCE.md](GOVERNANCE.md#code-review).
3. Resolve every review conversation and keep the branch up to date with `main`.
4. The maintainer merges. The change ships in the next release.

## Developer Certificate of Origin

Every commit in a pull request must be signed off under the
[Developer Certificate of Origin 1.1](https://developercertificate.org/). By
signing off you certify that you wrote the change, or otherwise have the right
to submit it under the project's MIT license:

```text
Developer Certificate of Origin
Version 1.1

Copyright (C) 2004, 2006 The Linux Foundation and its contributors.

Everyone is permitted to copy and distribute verbatim copies of this
license document, but changing it is not allowed.


Developer's Certificate of Origin 1.1

By making a contribution to this project, I certify that:

(a) The contribution was created in whole or in part by me and I
    have the right to submit it under the open source license
    indicated in the file; or

(b) The contribution is based upon previous work that, to the best
    of my knowledge, is covered under an appropriate open source
    license and I have the right under that license to submit that
    work with modifications, whether created in whole or in part
    by me, under the same open source license (unless I am
    permitted to submit under a different license), as indicated
    in the file; or

(c) The contribution was provided directly to me by some other
    person who certified (a), (b) or (c) and I have not modified
    it.

(d) I understand and agree that this project and the contribution
    are public and that a record of the contribution (including all
    personal information I submit with it, including my sign-off) is
    maintained indefinitely and may be redistributed consistent with
    this project or the open source license(s) involved.
```

Sign off with `git commit -s`, which adds a trailer with your name and the
commit author email:

```text
Signed-off-by: Your Name <you@example.com>
```

The **DCO sign-off** check (`scripts/check-dco`) fails a pull request when a
non-merge commit lacks a `Signed-off-by` trailer for its author's email. To fix
existing commits, run `git rebase --signoff origin/main` and force-push your
branch. Commits from GitHub App bots such as Dependabot are exempt.

## Contributor credits

The avatar grid in both READMEs is generated and only grows. After a first
contribution is merged, the **Contributors** workflow shows the update that is
missing. Run `scripts/render-contributors` on a branch, add a changelog line and
open a pull request.

## Releases

Only the maintainer publishes releases. A release bumps `version` in
`plugin.json`, turns `[Unreleased]` into the new version and tags the merged
commit. The steps are in the [release checklist](docs/release-checklist.md).
