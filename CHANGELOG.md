# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [Unreleased]

## [2.1.0] - 2026-12-28

### Added

- The layout follows the size of the card: a strip for low cards, the album art beside
  the controls for wide ones and above them for tall ones. Text and buttons grow with
  the card, and the widget can be as small as 200 × 84.
- Four more animated backgrounds: a spectrum that follows the sound, ripples, bubbles
  and aurora. Choose one under *Background style*. The spectrum needs `cava` to
  follow the sound; without it, the bars move on their own.
- The animations pause while a window covers the widget. *Pause behind windows* turns
  this off.

| Tall card | Wide card |
| :---: | :---: |
| ![Tall widget with the album art above the controls](./assets/tall.png) | ![Wide widget with the album art beside the controls](./assets/screenshot.png) |

| Low card |
| :---: |
| ![Low widget with the title and the buttons in one row](./assets/strip.png) |

| Spectrum | Ripples |
| :---: | :---: |
| ![Widget with sound bars along the bottom](./assets/spectrum.png) | ![Widget with rings that spread from the album art](./assets/ripples.png) |
| **Bubbles** | **Aurora** |
| ![Widget with bubbles that rise behind the controls](./assets/bubbles.png) | ![Widget with soft lights behind the controls](./assets/aurora.png) |

### Changed

- *Wave background* is now called *Animated background*. It keeps its value.
- `scripts/check-builder-age --update` pins the newest fuzzing image that is a week
  old. Dependabot no longer proposes one that is too young to merge.
- Release notes show the images of the changelog.

## [2.0.1] - 2026-12-28

### Fixed

- The waves no longer stay invisible when the music starts while a window covers
  the desktop. They are now shapes instead of a painted canvas.
- The edge of the album art stays smooth while it turns.
- The wave background follows the card's rounded bottom corners at any corner
  radius and widget size instead of poking out as sharp 90° edges
  ([#6](https://github.com/bernardopg/mediaPlayer/pull/6), by
  [@buraakkcayir](https://github.com/buraakkcayir)).

### Removed

- `screenshot_8.png` at the repository root; the screenshot lives in
  `assets/screenshot.png`.

### Changed

- The playback buttons are centered on the seekbar instead of on its left end.
- The settings page groups the options under Appearance, Motion and Behavior, shows
  the value of each opacity and says what it affects.
- New screenshots, rendered at three times the size with artwork made for this
  repository. `scripts/screenshot.py` no longer needs a playing track.
- Animations read the shell's motion duration instead of an enum that Dux Shell
  2.2 removed, so the album art and the waves move again on 2.2.
- The waves always travel a full period. When the widget had no final size at
  startup, they could creep by less than a pixel per second.
- The QML smoke test also checks motion, works with the Quickshell built into
  `dms`, and no longer writes the desktop's color scheme.
- Every commit in a pull request now needs a `Signed-off-by` line
  (`git commit -s`).
- The changelog check no longer counts notes hidden in an unclosed comment or code
  fence, and `scripts/verify.py` reports malformed files instead of crashing.

### Added

- CI runs the widget with the real Dux Shell 2.0.0 and 2.2.1 modules, next to
  gates for the changelog, QML syntax, scripts, workflows, packaging and
  secrets.
- Release workflow for signed tags, with checksums and build provenance.
- Guides for installation, configuration, troubleshooting, architecture and
  releases, a Portuguese README, governance and a code of conduct.
- Fuzzing of the time, opacity and wave helpers and of the scripts that check
  pull requests, with ClusterFuzzLite.
- Statement coverage of `scripts/`, at least 97%, shown in the README.
- A generated contributor grid in both READMEs (`scripts/render-contributors`).

## [2.0.0] - 2026-10-28

Maintenance moved from [@arrifat346afs](https://github.com/arrifat346afs) to
[@bernardopg](https://github.com/bernardopg). The repository now lives at
`bernardopg/mediaPlayer`; the plugin id stays `mediaPlayer`, so existing
widgets keep their position and settings.

### Changed

- Rebuilt the widget for Dux Shell (DMS) 2.0 on the shell's own media
  services: `MprisController` for the active player and stable metadata,
  `TrackArtService` for album art, and `DSeekbar` with its shared position
  polling. The widget no longer runs its own timers.
- Playback buttons are `DIconButton`s with Theme sizes, accessible names and
  disabled states that follow the player's capabilities.
- The wave background is painted once per size or color change and only
  translated while playing, instead of being redrawn at 60 FPS. It pauses when
  playback stops, when the widget is off screen and when reduce motion is on.
- Album art rotation pauses in the same cases and resets when turned off.
- The time labels follow the seekbar, including while dragging, and show hours
  for long tracks.
- `plugin.json` only declares permissions from the DMS schema and requires
  DMS 2.0.0.

### Added

- Settings to hide the widget when idle (on by default, the 1.x behavior),
  toggle the wave background and use a blurred album art backdrop.
- Empty state ("No media playing") when the widget is kept visible.
- Brazilian Portuguese translation through `translations/pt.json`.
- Static checks, unit tests and a QML smoke test against the real DMS modules
  and a fake MPRIS player, plus CI.

### Removed

- Album art downloads with `curl` into `/tmp/.dankshell` and the cleanup
  `find -delete`; the file was never displayed.
- The 50 ms and 100 ms polling timers, the unused infinite tick animation and
  the stale-position workarounds that `DSeekbar` now handles.
- Placeholder title and artist text shown when a player has no metadata.
- The `cava` dependency, which the code never used.

## [1.0.0] - 2025-12-23

Initial release by [@arrifat346afs](https://github.com/arrifat346afs).
