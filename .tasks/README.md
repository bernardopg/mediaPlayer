# Tasks

Open work on this repository, one entry per task. Remove an entry when it is done.
The history is in the [changelog](../CHANGELOG.md) and in git.

## Open Scorecard alerts

None of them reports a defect in the code. They are listed under
[code scanning](https://github.com/bernardopg/mediaPlayer/security/code-scanning).

- [ ] `CodeReview` and `BranchProtection`: they ask for an approval by a second
      person. This needs another maintainer. Until then, requiring approvals would
      block every merge.
- [ ] `CITests` and `SAST`: they look at recent pull requests and commits, most of
      them older than the current workflows. Check again after a few more merges.
- [ ] `CIIBestPractices`: register the project at
      [bestpractices.dev](https://www.bestpractices.dev/), answer the
      questionnaire and add the badge to both READMEs. Only the owner can do it.
