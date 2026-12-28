# Governance

Media Player is a small community plugin for Dux Shell with one maintainer. This
document says who does what, how decisions are made and what happens if the
maintainer is gone.

## Decisions

The maintainer decides on scope, design, merges and releases.

- A proposal starts as an issue or a pull request. Anyone may comment.
- The decision and its reason are written there, so that they stay public.
- The rules in [CONTRIBUTING.md](CONTRIBUTING.md#rules) set the limits of the
  plugin: it uses the shell's media services, starts no processes, makes no network
  requests and does no work while idle.
- The rules that protect `main` and the release tags are in
  [docs/repository-rules.md](docs/repository-rules.md). They change through a pull
  request, like the code.

Everyone follows the [Code of Conduct](CODE_OF_CONDUCT.md).

## Roles

| Role | Who | What they do |
| --- | --- | --- |
| Maintainer | [@bernardopg](https://github.com/bernardopg) | Triages issues, reviews and merges pull requests, keeps CI working, publishes releases, handles vulnerability reports and enforces the Code of Conduct. |
| Contributor | Anyone who opens a pull request | Follows [CONTRIBUTING.md](CONTRIBUTING.md) and signs off every commit under the [DCO](CONTRIBUTING.md#developer-certificate-of-origin). |
| Reporter | Anyone | Reports bugs and ideas through the issue forms, and vulnerabilities [privately](.github/SECURITY.md#reporting-a-vulnerability). |

[@arrifat346afs](https://github.com/arrifat346afs) created the plugin and
transferred the repository to the current maintainer in October 2026.

Contributors are credited in the [README](README.md#-contributors). A credit is not
removed; see [Contributor credits](CONTRIBUTING.md#contributor-credits).

## Code review

Every change reaches `main` through a pull request. Before a merge it must:

- pass the [required checks](docs/repository-rules.md#required-checks);
- have all review conversations resolved;
- keep the rules in [CONTRIBUTING.md](CONTRIBUTING.md#rules);
- bring its docs, translations and a `CHANGELOG.md` bullet, plus a test when the
  change can be tested.

The maintainer reviews pull requests from contributors. The maintainer's own pull
requests have no second reviewer and rely on the required checks.

## Continuity

Only the maintainer can merge, publish and change the repository settings today.
Without the maintainer, this remains:

- The code, history and issues are public under the [MIT license](LICENSE), so
  anyone can fork the project and continue it.
- Checks and releases are automated and documented in
  [docs/development-gates.md](docs/development-gates.md) and
  [docs/release-checklist.md](docs/release-checklist.md). Only the key that signs the
  release tags is private, and a successor can add their own.
- The project already changed hands once, by a repository transfer and a change of
  its entry in the
  [plugin registry](https://github.com/duxlabs-dev/dux-plugin-registry). The same way
  is open again.

People who contribute regularly and want to help maintain the plugin can say so in
an issue.

## Changes to this document

Changes go through a pull request and are listed in `CHANGELOG.md`.
