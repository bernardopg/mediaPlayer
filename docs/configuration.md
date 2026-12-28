# Configuration

Open **Settings → Desktop widgets** and select the *Media Player* widget. Changes
apply at once.

## Widget settings

| Setting | Key | Default | Values |
| --- | --- | --- | --- |
| [Background opacity](#background-opacity) | `backgroundOpacity` | `80` | 0 to 100 |
| [Border opacity](#border-opacity) | `borderOpacity` | `100` | 0 to 100 |
| [Rotate album art](#rotate-album-art) | `rotateThumbnail` | `true` | on, off |
| [Animated background](#animated-background) | `showWaves` | `true` | on, off |
| [Background style](#background-style) | `backgroundStyle` | `waves` | `waves`, `spectrum`, `ripples`, `bubbles`, `aurora` |
| [Pause behind windows](#pause-behind-windows) | `pauseWhenCovered` | `true` | on, off |
| [Album art backdrop](#album-art-backdrop) | `showArtBackdrop` | `false` | on, off |
| [Hide when idle](#hide-when-idle) | `hideWhenIdle` | `true` | on, off |

<img src="../assets/settings.png" alt="Settings page of Media Player with the sections Appearance, Motion and Behavior" width="560" />

### Background opacity

Opacity of the card behind the player. At 0% only the animation, the outline and the
controls remain over the wallpaper.

### Border opacity

Opacity of the frame around the album art. The outline of the card uses 35% of
this value, so 0% removes both.

### Rotate album art

Turns the album art once every 20 seconds while media is playing. The art stays
where it is on pause. Turning the setting off puts it upright again.

### Animated background

Draws the [style](#background-style) below behind the controls, in the colors of the
theme. It moves while media is playing. On pause it stops and fades.

The key is `showWaves` because the waves were once the only style. An older setting
keeps its meaning.

### Background style

| Style | What it draws |
| --- | --- |
| Waves | Three waves along the bottom of the card. |
| Spectrum | Bars that follow the sound of the computer. |
| Ripples | Rings that spread from the album art. |
| Bubbles | Bubbles that rise and fade. |
| Aurora | Three soft lights that drift over the card. |

*Spectrum* uses the audio service of Dux Shell, which needs
[cava](https://github.com/karlstav/cava). Without cava the bars move on their own. The
service listens only while the animation runs.

### Pause behind windows

Stops every animation, the wavy seekbar included, while windows cover at least 90% of
the widget. This saves processor time, because Dux Shell keeps drawing a covered
widget. Turn it off if your windows are transparent and you want to see it move.

On Hyprland the widget knows where each window is. On other compositors it pauses only
behind the active window when that one is maximized or full screen. A widget that is
shown above the windows never pauses.

### Album art backdrop

A blurred copy of the album art over the card, behind the animation and the controls.
It needs a track with album art.

### Hide when idle

Hides the widget when there is no active player or the player is stopped. A
paused player keeps the widget visible. The widget waits 650 ms before it hides,
so a change of track does not make it blink.

When this is off, the widget stays visible and shows "No media playing".

## Size and layout

Resize the widget on the desktop, down to 200 × 84. The layout follows the size:

| Card | Layout |
| --- | --- |
| Lower than 130 | One row with the art, the title and the buttons, over the seekbar. |
| Narrower than 300, or at least 260 high and less than 1.5 times as wide as high | The art on top, the controls centered below. |
| Any other size | The art on the left, the controls on the right. |

Text and buttons grow with a large card. A small card leaves out what does not fit:
first the times or the album art, then *Previous* and *Next*.

## Where settings are stored

Each widget on the desktop has its own settings. Dux Shell keeps them with that
widget in `~/.config/dms/settings.json`. The plugin writes no files.

## Shell options that affect the widget

Page names are those of Dux Shell 2.2. In another version, use the search in the
settings window.

| Dux Shell option | Effect |
| --- | --- |
| Reduce motion (**Settings → Accessibility**) | Stops the rotation, the background and the fades. |
| Animations turned off (**Settings → Motion**) | Same as *Reduce motion*. |
| Excluded players (**Settings → Media player**) | The widget ignores the players listed there, like the rest of the shell. |
| Theme, corner radius and font scale | The widget uses the theme's values and has no colors of its own. |
| Language | Brazilian Portuguese when the shell's language is Portuguese, English otherwise. |

The widget has no player selector. It shows the player that Dux Shell considers
active.
