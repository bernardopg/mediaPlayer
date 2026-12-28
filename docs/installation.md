# Installation

## Requirements

- Dux Shell (DMS) **2.0.0** or newer (`requires_dms` in `plugin.json`). Check
  with `dms version`. CI runs the widget against Dux Shell 2.0.0 and 2.2.1.
- A media player that publishes MPRIS on the session bus. Most Linux players and
  browsers do.

There are no other dependencies.

## Plugin directory

Dux Shell 2.0 and newer reads user plugins from:

```text
~/.config/dms/plugins/
```

(`$XDG_CONFIG_HOME/dms/plugins/` when `XDG_CONFIG_HOME` is set.) Before 2.0 the
folder was `~/.config/DankMaterialShell/plugins/`. The 2.0 upgrade moves the old
folder and leaves a symlink in its place, so a path from an old guide can still
work on an upgraded machine. It does not exist on a new install.

Dux Shell watches the folder and loads desktop plugins on its own, so after any
of the installs below you only [add the widget](#add-the-widget).

## From the plugin registry

```sh
dms plugins install mediaPlayer
```

Or open **Settings → Plugins → Browse**, search for *Media Player* and install
it. Both clone the repository's `main` branch into
`~/.config/dms/plugins/mediaPlayer`.

## From git

```sh
git clone https://github.com/bernardopg/mediaPlayer ~/.config/dms/plugins/mediaPlayer
```

Use one method only. When two folders carry the same plugin id, Dux Shell loads
one of them.

## From a release archive

Published versions are on the
[releases page](https://github.com/bernardopg/mediaPlayer/releases). If the page
is empty, no version has been published as an archive yet: use the registry or
git instead.

Each release has a `.zip`, a `.tar.gz` and a `.sha256` file. Replace `vX.Y.Z` with
the version you downloaded:

```sh
sha256sum --check --ignore-missing mediaPlayer-vX.Y.Z.sha256
mkdir -p ~/.config/dms/plugins/mediaPlayer
tar -xzf mediaPlayer-vX.Y.Z.tar.gz -C ~/.config/dms/plugins/mediaPlayer --strip-components=1
```

To check that the archive was built by this repository, see
[Verifying a release](../.github/SECURITY.md#verifying-a-release).

## Add the widget

1. Open **Settings → Desktop widgets → Add widget** and choose *Media Player*.
2. Play something. With the default settings the widget is hidden while nothing
   is playing.
3. To move or resize it, use **Edit widgets** on the same page. The smallest size
   is 300 × 150.

You can add more than one. Each has its own position, size and
[settings](./configuration.md).

Dux Shell can also show desktop widgets on the lock screen: use **Add widget**
under **Settings → Lock screen**.

## Update

```sh
dms plugins update mediaPlayer
```

Or use **Settings → Plugins → Check for updates**. For a git checkout:

```sh
git -C ~/.config/dms/plugins/mediaPlayer pull
```

If the running shell still shows the old version, ask it to read the plugin again:

```sh
dms ipc call plugin-scan rescan mediaPlayer
```

If the widget looks wrong after an update, see
[Troubleshooting](./troubleshooting.md#the-widget-fails-after-an-update).

## Upgrading from 1.x

- Version 2.0.0 needs Dux Shell 2.0.0 or newer.
- The plugin id is still `mediaPlayer`, so existing widgets keep their position,
  size and settings.
- The new *Hide when idle* setting is on by default, which is how 1.x behaved.
- Version 1.x downloaded album art with `curl` into `/tmp/.dankshell`. Version
  2.0.0 does not, and needs neither.

The full list of changes is in the [changelog](../CHANGELOG.md).

## Remove

Remove the widget under **Settings → Desktop widgets**, then:

```sh
dms plugins uninstall mediaPlayer
```

For a manual install, delete `~/.config/dms/plugins/mediaPlayer`.
