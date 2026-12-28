# Tasks

Open work on this repository, one entry per task. Remove an entry when it is done.
The history is in the [changelog](../CHANGELOG.md) and in git.

## Waiting for a date

### Merge the ClusterFuzzLite builder update

[#9](https://github.com/bernardopg/mediaPlayer/pull/9), opened by Dependabot on
2026-12-28, is red on purpose: `scripts/check-builder-age` refuses a builder image
that is less than seven days old.

- [ ] Once the image is seven days old, run the failed checks again and merge.
- [ ] If Dependabot replaces the image every week before it is old enough, change
      its schedule to monthly.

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

## Ideas

- [ ] Layout for tall widgets. The player keeps one size and stays in the middle, so
      a widget that is almost square has a lot of empty card. The art could go on
      top, or the content could grow with the card.
- [ ] Pause the animations while a window covers the desktop. Dux Shell keeps
      rendering the widget then, which costs about 10% of a processor core on the
      maintainer's laptop. The widget needs a way to know that it is covered.
