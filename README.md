<div align="center">

# Media Player

**A desktop MPRIS player for Dux Shell.**

A [Dux Shell](https://github.com/duxlabs-dev/dux-shell) (DMS, formerly DankMaterialShell)
desktop widget with spinning album art, playback controls, a seekbar, animated
backgrounds and a layout that fits any size.

[![Version](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fbernardopg%2FmediaPlayer%2Fmain%2Fplugin.json&query=%24.version&label=version&color=8B5CF6)](./CHANGELOG.md)
[![Dux Shell](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fbernardopg%2FmediaPlayer%2Fmain%2Fplugin.json&query=%24.requires_dms&label=Dux%20Shell&color=7C3AED)](./docs/installation.md#requirements)
[![CI](https://github.com/bernardopg/mediaPlayer/actions/workflows/ci.yml/badge.svg)](https://github.com/bernardopg/mediaPlayer/actions/workflows/ci.yml)
[![Security](https://github.com/bernardopg/mediaPlayer/actions/workflows/security.yml/badge.svg)](https://github.com/bernardopg/mediaPlayer/actions/workflows/security.yml)
[![Script coverage](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fbernardopg%2FmediaPlayer%2Fmain%2Fdocs%2Fbadges.json&query=%24.coverage&label=script%20coverage&suffix=%25&color=22C55E)](./docs/development-gates.md#statement-coverage)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/bernardopg/mediaPlayer/badge)](https://scorecard.dev/viewer/?uri=github.com/bernardopg/mediaPlayer)
[![License](https://img.shields.io/github/license/bernardopg/mediaPlayer?color=64748B)](./LICENSE)

[**Install**](#-quick-start) · [**Settings**](#-settings) · [**Docs**](#-documentation) · [**Troubleshooting**](./docs/troubleshooting.md) · [**Support**](#-support-the-project) · [Português](./docs/README.pt-BR.md)

<br />

<img src="./assets/screenshot.png" alt="Media Player widget with round album art, track title, playback buttons and seekbar" width="720" />

</div>

## 🚀 Features

The widget follows the player that Dux Shell considers active (Spotify, mpv,
VLC, Firefox, Chromium or anything else that speaks MPRIS) and hides itself
when nothing is playing.

- **Uses the shell's media services.** Active player, track metadata, album art
  and position come from Dux Shell, so the widget agrees with the bar and the
  dash. The plugin starts no processes and makes no network requests. Remote
  album art is downloaded and cached by the shell.
- **Fits any size.** A low card becomes a strip, a wide one puts the art beside the
  controls, and a tall one puts it on top. Text and buttons grow with the card.
- **Five animated backgrounds.** Waves, ripples, bubbles, aurora and a spectrum that
  follows the sound.
- **Does no idle work.** Animations pause when playback stops, when a window covers
  the widget, when it is hidden and when *Reduce motion* is on.
- **Native controls.** Buttons and seekbar are Dux Shell components with theme
  colors and accessible names. A button is disabled when the player does not
  support its action. *Previous* rewinds the track after the first 8 seconds.
- **Long tracks.** Times switch to `h:mm:ss` from one hour up, and the elapsed
  time follows the seekbar while you drag it.
- **Two languages.** English and Brazilian Portuguese.

## 🖼 Gallery

### Layouts

The layout follows the size of the card. Resize the widget and it picks one.

| Tall | Wide and low |
| :---: | :---: |
| <img src="./assets/tall.png" alt="Tall widget with the album art above the controls" width="300" /> | <img src="./assets/screenshot.png" alt="Wide widget with the album art beside the controls" width="420" /><br /><br /><img src="./assets/strip.png" alt="Low widget with the title and the buttons in one row" width="420" /> |

### Animated backgrounds

Choose one under *Background style*. The images above show *Waves*, the default.

| Spectrum | Ripples |
| :---: | :---: |
| <img src="./assets/spectrum.png" alt="Widget with sound bars along the bottom" width="420" /> | <img src="./assets/ripples.png" alt="Widget with rings that spread from the album art" width="420" /> |
| **Bubbles** | **Aurora** |
| <img src="./assets/bubbles.png" alt="Widget with bubbles that rise behind the controls" width="420" /> | <img src="./assets/aurora.png" alt="Widget with soft lights behind the controls" width="420" /> |

### More looks

| Album art backdrop | Light theme |
| :---: | :---: |
| <img src="./assets/backdrop.png" alt="Widget over a blurred copy of the album art" width="420" /> | <img src="./assets/light.png" alt="Widget in the light theme" width="420" /> |

| Kept visible when idle |
| :---: |
| <img src="./assets/idle.png" alt="Widget with the text No media playing" width="420" /> |

### Settings page

<div align="center">

<img src="./assets/settings.png" alt="Settings page with the sections Appearance, Motion and Behavior" width="560" />

</div>

The colors, the corner radius and the font come from your Dux Shell theme. The track
and its artwork are made up for these images.

## ⚡ Quick start

> [!IMPORTANT]
> Media Player 2.x requires **Dux Shell 2.0.0 or newer**.

**1. Install** from the Dux Shell plugin registry:

```sh
dms plugins install mediaPlayer
```

Or open **Settings → Plugins → Browse** and search for *Media Player*.

Dux Shell loads desktop plugins on its own, so there is nothing to enable.

**2. Add the widget** under **Settings → Desktop widgets → Add widget**, then
play something.

For a git checkout, a release archive, updates and removal, see
[Installation](./docs/installation.md).

## 🎛 Settings

| Setting | Default | What it does |
| --- | --- | --- |
| Background opacity | 80% | Opacity of the card behind the player. |
| Border opacity | 100% | Opacity of the album art frame. The card outline follows at a lower strength. |
| Rotate album art | On | Spins the album art while media is playing. |
| Animated background | On | An animation behind the controls while media is playing. |
| Background style | Waves | Waves, spectrum, ripples, bubbles or aurora. |
| Pause behind windows | On | Stops the animations while a window covers the widget. |
| Album art backdrop | Off | A blurred copy of the album art behind the player. |
| Hide when idle | On | Hides the widget when no media is playing. Off shows "No media playing" instead. |

Each widget on the desktop keeps its own settings. See
[Configuration](./docs/configuration.md) for the keys, the ranges and the shell
options that affect the widget.

## 🧩 Requirements

- Dux Shell **2.0.0** or newer.
- A media player that publishes MPRIS on the session bus.

The *Spectrum* style follows the sound when [cava](https://github.com/karlstav/cava)
is installed. There are no other dependencies. Coming from 1.x? See
[Upgrading from 1.x](./docs/installation.md#upgrading-from-1x).

## 📚 Documentation

| | |
| --- | --- |
| [Installation](./docs/installation.md) | Registry, git and archive installs, updates, removal |
| [Configuration](./docs/configuration.md) | Every setting and the related shell options |
| [Troubleshooting](./docs/troubleshooting.md) | Widget not visible, missing art, disabled buttons |
| [Architecture](./docs/architecture.md) | Files, data flow and animation rules |
| [Contributing](./CONTRIBUTING.md) | Setup, rules, sign-off and review |
| [Development gates](./docs/development-gates.md) | Local checks and what CI runs |
| [Repository rules](./docs/repository-rules.md) | Protected branch, tags and changelog rules |
| [Release checklist](./docs/release-checklist.md) | How a version is published |
| [Governance](./GOVERNANCE.md) | Roles, decisions and continuity |
| [Security policy](./.github/SECURITY.md) | Reporting a vulnerability, verifying a release |
| [Code of conduct](./CODE_OF_CONDUCT.md) | Contributor Covenant 2.1 |
| [Changelog](./CHANGELOG.md) | Release history |

Something not working? Start with [Troubleshooting](./docs/troubleshooting.md),
then [open an issue](https://github.com/bernardopg/mediaPlayer/issues/new/choose).

## 💜 Support the project

The [Dux Shell plugin directory](https://duxlabs.dev/plugins) counts 👍 reactions
on each plugin's registry issue. A reaction there helps other people find the
widget.

<div align="center">

[![Upvote on Dux Shell Plugins](https://img.shields.io/badge/Dux%20Shell%20Plugins-%F0%9F%91%8D%20upvote-8B5CF6?style=for-the-badge)](https://github.com/duxlabs-dev/dux-plugin-registry/issues/353)
[![Star on GitHub](https://img.shields.io/github/stars/bernardopg/mediaPlayer?style=for-the-badge&color=FFC400&label=star)](https://github.com/bernardopg/mediaPlayer/stargazers)

[![GitHub Sponsors](https://img.shields.io/badge/GitHub%20Sponsors-EA4AAA?style=for-the-badge&logo=githubsponsors&logoColor=white)](https://github.com/sponsors/bernardopg)
[![Ko-fi](https://img.shields.io/badge/Ko--fi-FF5E5B?style=for-the-badge&logo=kofi&logoColor=white)](https://ko-fi.com/bernardopg)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-FFDD00?style=for-the-badge&logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/wctwom9emu)

</div>

## 👥 Contributors

<div align="center">

<!-- CONTRIBUTORS:START - generated by scripts/render-contributors -->

<a href="https://github.com/arrifat346afs" title="arrifat346afs"><img src="https://avatars.githubusercontent.com/u/175629439?v=4&amp;s=112" width="56" height="56" alt="arrifat346afs" /></a>
<a href="https://github.com/bernardopg" title="bernardopg"><img src="https://avatars.githubusercontent.com/u/69475128?v=4&amp;s=112" width="56" height="56" alt="bernardopg" /></a>
<a href="https://github.com/buraakkcayir" title="buraakkcayir"><img src="https://avatars.githubusercontent.com/u/140912627?v=4&amp;s=112" width="56" height="56" alt="buraakkcayir" /></a>

<!-- CONTRIBUTORS:END -->

</div>

Thank you to [@arrifat346afs](https://github.com/arrifat346afs), who wrote the plugin,
and to [@buraakkcayir](https://github.com/buraakkcayir) for the rounded wave corners
([#6](https://github.com/bernardopg/mediaPlayer/pull/6)). [@bernardopg](https://github.com/bernardopg)
maintains it.

Contributions are welcome. Start with [CONTRIBUTING.md](./CONTRIBUTING.md).

## Credits

Created by [Abdur Rahman Rifat (@arrifat346afs)](https://github.com/arrifat346afs),
who transferred the repository in October 2026. Maintained by
[@bernardopg](https://github.com/bernardopg).

## License

[MIT](./LICENSE)
