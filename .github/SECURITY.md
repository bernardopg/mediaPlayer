# Security policy

## Supported versions

| Version | Supported |
| --- | --- |
| Latest version | Yes |
| `main` | Yes |
| Older versions, including 1.x | No |

## Reporting a vulnerability

Do not report vulnerabilities in public issues or pull requests.

Use GitHub's
[private vulnerability reporting](https://github.com/bernardopg/mediaPlayer/security/advisories/new)
(**Security → Report a vulnerability**). If that does not work, contact
[@bernardopg](https://github.com/bernardopg) and ask for a private channel, without
any details of the problem.

Please include:

- the plugin version or commit, and the output of `dms version`;
- the steps to reproduce the problem;
- what an attacker could do with it.

You get an answer within 7 days. A confirmed problem is fixed in a new version and
published as a security advisory, which credits you unless you prefer otherwise.

## Scope

The widget runs inside the shell process, with the rights of your user. Its own
code starts no processes, makes no network requests and writes no files. Its input
is what media players publish on the session bus: titles, artists, positions and
the address of the album art.

In scope:

- metadata from a player that makes the widget run code, read files or crash the
  shell;
- the plugin starting a process, using the network or writing files;
- the release archives, the workflows and the scripts of this repository.

Out of scope here:

- problems in Dux Shell itself, such as in the download and cache of album art.
  Report them to [Dux Shell](https://github.com/duxlabs-dev/dux-shell/security);
- problems in a media player.

If you are not sure, report it here.

## Verifying a release

Each release on the
[releases page](https://github.com/bernardopg/mediaPlayer/releases) has a `.zip`, a
`.tar.gz`, a `.sha256` checksum file and a signed build provenance
(`.intoto.jsonl`). Installs through the plugin registry or git do not use these
files.

```sh
VERSION=X.Y.Z
gh release download "v$VERSION" --repo bernardopg/mediaPlayer --dir mediaPlayer-release
cd mediaPlayer-release
sha256sum --check --strict "mediaPlayer-v$VERSION.sha256"
gh attestation verify "mediaPlayer-v$VERSION.zip" --repo bernardopg/mediaPlayer
gh attestation verify "mediaPlayer-v$VERSION.tar.gz" --repo bernardopg/mediaPlayer
```

The attestation shows that the release workflow of this repository built the
archive from the tagged commit. To use the attached file instead of GitHub's
attestation service, add `--bundle "mediaPlayer-v$VERSION.intoto.jsonl"`.

Release tags are signed. The public key is in
[`release-signing-keys.asc`](release-signing-keys.asc). In a clone of the
repository:

```sh
gpg --import .github/release-signing-keys.asc
git verify-tag "v$VERSION"
```

## Safeguards

- Secret scanning with push protection, plus gitleaks and TruffleHog on every pull
  request and weekly.
- CodeQL and the
  [OpenSSF Scorecard](https://scorecard.dev/viewer/?uri=github.com/bernardopg/mediaPlayer).
- Workflows with read-only permissions by default, actions pinned to a commit, and
  an audit with zizmor.
- Dependabot updates for the actions, the fuzzers and the fuzzing image, seven days
  after a release at the earliest.
- Fuzzing of the widget's helpers and of the scripts that check pull requests.
- `scripts/verify.py` refuses `Process`, `curl` and `/tmp/` in the QML files.
- Protected `main` branch and release tags, described in
  [Repository rules](../docs/repository-rules.md).
