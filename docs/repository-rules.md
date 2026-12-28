# Repository rules

The GitHub rules of this repository are versioned in `.github/repository-rules/`:

| File | What it is |
| --- | --- |
| `main.json` | Ruleset for the `main` branch |
| `release-tags.json` | Ruleset for `v*` tags |
| `labeler-pull-request-target.json` | Actions event policy for `labeler.yml` |

The files do not apply themselves. A repository admin applies them, and should
compare them with the live rules after any change.

## Main branch

- Every change goes through a pull request. Nobody can bypass this, the
  maintainer included.
- Force pushes and deletion are blocked.
- The branch must be up to date with `main` and pass every
  [required check](#required-checks).
- All review conversations must be resolved.
- No approving review is required. The project has one maintainer, who could not
  approve their own pull requests. The number should become one when a second
  reviewer is available.

## Required checks

| Check | Workflow |
| --- | --- |
| Changelog integrity | `ci.yml` |
| DCO sign-off | `ci.yml` |
| Metadata | `ci.yml` |
| Workflow lint | `ci.yml` |
| Release packaging | `ci.yml` |
| Shell scripts | `ci.yml` |
| Unit tests | `ci.yml` |
| Statement coverage | `ci.yml` |
| QML lint | `ci.yml` |
| QML runtime (minimum) | `ci.yml` |
| QML runtime (current) | `ci.yml` |
| Secret scan | `security.yml` |
| Fuzz parsers and helpers | `security.yml` |
| Workflow security audit | `security.yml` |

Only results from GitHub Actions count (integration ID 15368). What each one does
is in [Development gates](./development-gates.md#ci). `tests/test_repository.py`
fails when this list in `main.json` and the workflow jobs differ.

## Changelog contract

`scripts/check-changelog` guards `CHANGELOG.md` in pull requests, in packaging and
in releases.

- **Pull request without a version change:** adds at least one new bullet under
  `## [Unreleased]`. Moving or removing old bullets is not enough. This includes
  pull requests that only change docs or tooling.
- **Pull request with a version change:** `plugin.json` moves to a higher version,
  and that version has its own section with real content.
- **Release:** the tag matches `plugin.json`, and the version's section becomes the
  release notes.
- **Exempt:** Dependabot pull requests that only change workflow files, the locked
  fuzzers in `tests/fuzz/` or `.clusterfuzzlite/Dockerfile`.

## Release tags

A `v*` tag cannot be moved or deleted. A mistake in a release is fixed with a new
version. The release workflow, not the ruleset, checks that the tag is signed, is
on `main` and matches `plugin.json`. See the
[release checklist](./release-checklist.md).

## Labeler policy

`labeler.yml` uses the `pull_request_target` event, because the token of a pull
request from a fork cannot write labels. GitHub blocks that event in public
repositories unless a policy allows it
([GitHub docs](https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target)).
The policy allows it for this one workflow. The workflow reads its rules from the
base branch and never runs code from the pull request.

## Apply and audit

For a new setup, with an admin login:

```sh
REPO=bernardopg/mediaPlayer
gh api --method POST "repos/$REPO/rulesets" --input .github/repository-rules/main.json
gh api --method POST "repos/$REPO/rulesets" --input .github/repository-rules/release-tags.json
gh api --method POST -H 'X-GitHub-Api-Version: 2026-03-10' \
  "repos/$REPO/actions/policies" --input .github/repository-rules/labeler-pull-request-target.json
```

To compare the live rules with the files:

```sh
gh api "repos/$REPO/rulesets"
gh api "repos/$REPO/rulesets/RULESET_ID"
gh api -H 'X-GitHub-Api-Version: 2026-03-10' "repos/$REPO/actions/policies"
```

Do not disable a check to get a pull request merged. Fix the branch and let the
check run again.
