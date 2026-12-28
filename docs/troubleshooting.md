# Troubleshooting

Two commands answer most questions:

```sh
dms ipc call plugins status mediaPlayer     # loaded, disabled or PLUGIN_NOT_FOUND
journalctl --user -u dms -b | grep -i mediaPlayer
```

The second one needs Dux Shell to run as the `dms` user service.

## The widget is not visible

1. **Nothing is playing.** *Hide when idle* is on by default. Play something, or
   turn the setting off to see the "No media playing" state.
2. **The widget was not added.** Installing the plugin does not place it. Use
   **Settings → Desktop widgets → Add widget**.
3. **The plugin is not loaded.** Check the status command above.
   - `PLUGIN_NOT_FOUND`: the folder is in the wrong place. It must be
     `~/.config/dms/plugins/mediaPlayer`, with `plugin.json` directly inside. See
     [Plugin directory](./installation.md#plugin-directory).
   - `disabled`: turn it on under **Settings → Plugins**, or run
     `dms ipc call plugins enable mediaPlayer`.
4. **Dux Shell is too old.** Version 2.x of the plugin needs Dux Shell 2.0.0. Check
   with `dms version`.
5. **A window covers it.** Desktop widgets are drawn below windows.

## The widget does not follow my player

The widget shows the player that Dux Shell considers active. Compare it with the
media controls in the bar or the dash.

- **They show the same wrong player.** Check **Settings → Media player → Excluded
  players**.
- **No media controls show the player.** It does not publish MPRIS. With
  `playerctl` installed, `playerctl -l` lists the players that do. mpv needs the
  `mpv-mpris` plugin.
- **Only the widget is wrong.** That is a bug in this plugin. Please
  [report it](https://github.com/bernardopg/mediaPlayer/issues/new/choose).

## Album art is missing

Dux Shell finds, downloads and caches album art. A placeholder means that the
player sent no art or that the download failed. If the bar or the dash shows the
art and the widget does not, please report it here.

## A button is disabled

Buttons follow what the player says it can do:

| Button | Enabled when |
| --- | --- |
| Previous | The player can go back, or it can seek and the track is past 8 seconds. |
| Play or pause | The player can toggle playback. |
| Next | The player can go forward. |

Many browser tabs offer no previous or next.

## Previous restarts the track

After the first 8 seconds, *Previous* goes back to the start of the track. Press
it again to go to the previous one.

## The seekbar is missing or does not move

The seekbar and the times are hidden when the player reports no track length, as
with live streams. When the player reports a length but cannot seek, the bar shows
the progress and does not react to clicks.

## Clicks do nothing

Turn off **Click through** in the options of that widget under **Settings →
Desktop widgets**.

## Nothing moves

The album art and the background move only while media is playing and no window covers
the widget. *Reduce motion* and
turned-off animations in Dux Shell stop them too. See
[Shell options](./configuration.md#shell-options-that-affect-the-widget).

## The widget fails after an update

The running shell can keep an old copy of the plugin in memory. Ask it to read the
folder again:

```sh
dms ipc call plugin-scan rescan mediaPlayer
```

If that is not enough, `dms restart` restarts the shell and always loads the
current files.

## Report a bug

Include the version from `plugin.json`, the output of `dms version`, the name of
the player and the log lines from the command at the top. Open a
[bug report](https://github.com/bernardopg/mediaPlayer/issues/new/choose). Report
security problems [privately](../.github/SECURITY.md#reporting-a-vulnerability).
