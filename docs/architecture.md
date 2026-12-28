# Architecture

Media Player is one desktop widget written in QML. It has no backend, no helper
scripts at runtime and no state of its own beyond its settings.

## Files

| Path | Purpose |
| --- | --- |
| `plugin.json` | Manifest: id, version, type `desktop`, `requires_dms`, permissions. The version lives only here. |
| `MediaPlayerWidget.qml` | The widget, based on Dux Shell's `DesktopPluginComponent`. |
| `MediaPlayerSettings.qml` | The settings page, based on `PluginSettings`. |
| `MediaFormat.js` | Pure helpers: time format, percent settings and wave geometry. |
| `parts/*.qml` | The background styles, one per file, and `WindowCover.qml`, which tells when windows hide the widget. |
| `parts/Scene.js` | Pure helpers: layout choice, window cover and spectrum levels. |
| `translations/*.json` | One catalog per locale. English is the text in the QML files. |
| `assets/` | The images of the documentation. The plugin registry uses `screenshot.png`. |

`scripts/` and `tests/` are for development only. They are described in
[Development gates](./development-gates.md).

## Where the data comes from

The widget reads everything from services of the shell.

| Data | Source |
| --- | --- |
| Active player, stable title, artist and length | `MprisController` |
| Album art | `TrackArtService.resolvedArtUrl`, drawn by `MediaArtwork` and `MediaArtBackdrop` |
| Position, seeking and drag preview | `DSeekbar` |
| Colors, radius, spacing, font sizes and durations | `Theme` |
| Reduce motion | `SettingsData.reduceMotion` |
| Settings of this widget | `pluginData`, filled by `DesktopPluginComponent` |

Actions go back the same way. *Previous* and *Next* call `MprisController`, play
and pause call `togglePlaying()` on the active player, and `DSeekbar` seeks.

This keeps the widget in agreement with the bar and the dash. It also means that
the plugin has no `Process`, no network request and no file access.

## State

A few properties of the root item drive the whole widget:

- `hasMedia`: there is an active player and it is not stopped.
- `playing`: the active player is playing.
- `hidden`: *Hide when idle* is on and there has been no media for 650 ms. The
  delay hides the gap between two tracks.
- `animate`: the widget is on screen, no window covers it, media is playing and motion
  is allowed.
- `layout`: `strip`, `wide` or `tall`, from the size of the card. The same items serve
  all three. Only their positions change, so nothing is rebuilt on a resize.

## Idle cost

- **No polling in the plugin.** `DSeekbar` registers with `MprisController` while
  it is visible. The shell then refreshes the position once per second, and only
  while the player is playing. The widget has two `Timer`s: the one-shot delay before
  hiding, and one that asks Hyprland for the window positions every 2 seconds, only
  while the widget is covered. Hyprland sends no event when a window is moved by hand.
- **No repainting per frame.** Each wave is a `Shape` one period wider than the
  card. It is built when its size changes. The animation only moves it, and
  because a whole number of periods fits the card the loop has no seam. It is not a
  `Canvas`, because a `Canvas` that paints while a window covers the desktop stays
  empty.
- **Ready-made parts.** The other styles move, resize or fade a few rectangles and
  gradients. None of them paints anything per frame.
- **Animations pause** when `animate` is false. Behind a window the seekbar, which
  animates on its own, is replaced by a still copy. On the maintainer's laptop a covered
  widget went from about 9% of a processor core to less than 1%.

## Updates without a restart

A running shell loads the widget and the settings page again after an update. Qt does
not look again at anything else: it keeps the list of files of a folder and the contents
of the other files until the shell restarts. So a new file next to `plugin.json` is "not
a type", and a changed `MediaFormat.js` stays the old one. A release that adds or
changes such files must put them in a folder that no release had before, as 2.1 did
with `parts/`, or tell users to run `dms restart`.

## Settings

`MediaPlayerSettings.qml` saves each value under a `settingKey`. The widget reads
the same key from `pluginData` with a default. The two defaults must match, and
`scripts/verify.py` checks that every key exists on both sides. The settings are
direct children of the page, since `PluginSettings` only reloads those. The keys are
listed in [Configuration](./configuration.md#widget-settings).

## Translations

Every visible string uses `I18n.trFor("mediaPlayer", "...")`, with the plugin id
and the text written as literals. Dux Shell looks for the full locale first and
then for the language, so `translations/pt.json` serves both `pt` and `pt_BR`. A
missing catalog falls back to the English text.

## Security boundary

The widget runs inside the shell process with the user's rights, as every Dux
Shell plugin does. Its input is what media players publish on the session bus:
titles, artists, positions and an art address. Text is shown in text items, and
the art address is resolved by the shell. See the
[security policy](../.github/SECURITY.md).
