## What changes

<!-- What will users notice, and why is it needed? Link the issue: Closes #123 -->

## Type of change

- [ ] Bug fix
- [ ] New feature or setting
- [ ] Translation
- [ ] Documentation
- [ ] CI, scripts or tests

## Checks run

- [ ] `scripts/check --core`
- [ ] `scripts/check` (adds the QML smoke test; needed for any QML change)
- [ ] Manual test on a live shell (Dux Shell version and player: )

## Checklist

- [ ] `CHANGELOG.md` has a new bullet under `## [Unreleased]`
- [ ] Every commit is signed off (`git commit -s`), see the [DCO](https://github.com/bernardopg/mediaPlayer/blob/main/CONTRIBUTING.md#developer-certificate-of-origin)
- [ ] New texts use `I18n.trFor("mediaPlayer", "...")` and are in every `translations/*.json`
- [ ] No new processes, network calls or timers that always run
- [ ] README, its Portuguese version and `docs/` match the new behavior
- [ ] Screenshots attached for visual changes

<!-- Rules and review process: https://github.com/bernardopg/mediaPlayer/blob/main/CONTRIBUTING.md -->
