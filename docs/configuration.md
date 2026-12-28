# Configuration

Open **Settings → Desktop widgets** and select the *Media Player* widget. Changes
apply at once.

## Widget settings

| Setting | Key | Default | Values |
| --- | --- | --- | --- |
| [Background opacity](#background-opacity) | `backgroundOpacity` | `80` | 0 to 100 |
| [Border opacity](#border-opacity) | `borderOpacity` | `100` | 0 to 100 |
| [Rotate album art](#rotate-album-art) | `rotateThumbnail` | `true` | on, off |
| [Wave background](#wave-background) | `showWaves` | `true` | on, off |
| [Album art backdrop](#album-art-backdrop) | `showArtBackdrop` | `false` | on, off |
| [Hide when idle](#hide-when-idle) | `hideWhenIdle` | `true` | on, off |

<img src="../assets/settings.png" alt="Settings page of Media Player with the sections Appearance, Motion and Behavior" width="560" />

### Background opacity

Opacity of the card behind the player. At 0% only the waves, the outline and the
controls remain over the wallpaper.

### Border opacity

Opacity of the frame around the album art. The outline of the card uses 35% of
this value, so 0% removes both.

### Rotate album art

Turns the album art once every 20 seconds while media is playing. The art stays
where it is on pause. Turning the setting off puts it upright again.

### Wave background

Three waves along the bottom 30% of the card, in the theme's primary color. They
move while media is playing. On pause they stop and fade.

### Album art backdrop

A blurred copy of the album art over the card, behind the waves and the controls.
It needs a track with album art.

### Hide when idle

Hides the widget when there is no active player or the player is stopped. A
paused player keeps the widget visible. The widget waits 650 ms before it hides,
so a change of track does not make it blink.

When this is off, the widget stays visible and shows "No media playing".

## Where settings are stored

Each widget on the desktop has its own settings. Dux Shell keeps them with that
widget in `~/.config/dms/settings.json`. The plugin writes no files.

## Shell options that affect the widget

Page names are those of Dux Shell 2.2. In another version, use the search in the
settings window.

| Dux Shell option | Effect |
| --- | --- |
| Reduce motion (**Settings → Accessibility**) | Stops the rotation, the waves and the fades. |
| Animations turned off (**Settings → Motion**) | Same as *Reduce motion*. |
| Excluded players (**Settings → Media player**) | The widget ignores the players listed there, like the rest of the shell. |
| Theme, corner radius and font scale | The widget uses the theme's values and has no colors of its own. |
| Language | Brazilian Portuguese when the shell's language is Portuguese, English otherwise. |

The widget has no player selector. It shows the player that Dux Shell considers
active.
