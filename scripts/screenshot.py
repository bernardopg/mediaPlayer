#!/usr/bin/env python3
"""Render the images of the documentation into assets/.

Loads the widget and its settings page in an isolated Quickshell instance (the
real DMS modules, stock theme) on a private bus with the demo track of
tests/fake_mpris.py, so the images do not depend on what is playing or on your
settings. Needs what scripts/qml_smoke.py needs. Look at every image afterwards.
"""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from qml_smoke import ROOT, find_dms, isolated_shell, quickshell_command  # noqa: E402

ASSETS = ROOT / "assets"
COVER = ROOT / "tests/demo/cover.svg"
PRIVATE_BUS = "MEDIA_PLAYER_SCREENSHOT_BUS"
# Device pixels per logical pixel: enough for a sharp image on a HiDPI screen.
SCALE = 3
# Each language is one run, because the shell reads it at startup.
SCENES = {
    "en": [
        "screenshot",
        "backdrop",
        "light",
        "idle",
        "tall",
        "strip",
        "spectrum",
        "ripples",
        "bubbles",
        "aurora",
        "settings",
    ],
    "pt": ["settings.pt-BR"],
}
LOCALES = {"en": "en_US.UTF-8", "pt": "pt_BR.UTF-8"}

SHELL = """import QtQuick
import QtQuick.Effects
import Quickshell
import Quickshell.Wayland
import qs.Common
import qs.Services
import qs.DCommon.Common as DC
import qs.Plugin

ShellRoot {
    id: shell

    property var scenes: SCENES
    property int ticks: 0
    readonly property string scene: scenes[0] ?? ""
    readonly property bool page: scene.startsWith("settings")
    readonly property var options: ({
            "backdrop": {
                "showArtBackdrop": true
            },
            "idle": {
                "hideWhenIdle": false
            },
            "spectrum": {
                "backgroundStyle": "spectrum"
            },
            "ripples": {
                "backgroundStyle": "ripples"
            },
            "bubbles": {
                "backgroundStyle": "bubbles"
            },
            "aurora": {
                "backgroundStyle": "aurora"
            }
        })
    readonly property size size: ({
            "tall": Qt.size(320, 420),
            "strip": Qt.size(420, 88)
        })[scene] ?? Qt.size(420, 210)

    Component.onCompleted: {
        DC.Style.theme = Theme;
        DC.Style.settings = SettingsData;
        DC.I18n.backend = I18n;
        // PluginService does this in the shell.
        I18n.registerPluginTranslations("mediaPlayer", CATALOG);
    }

    onSceneChanged: {
        ticks = 0;
        Theme.isLightMode = scene === "light";
        // The art stands upright in every image.
        widget.pluginData = Object.assign({
            "rotateThumbnail": false
        }, options[scene]);
        if (scene === "idle")
            MprisController.activePlayer.stop();
        else if (widget.activePlayer && !widget.playing)
            MprisController.activePlayer.play();
    }

    // Enough of a surface to be rendered. The captures are larger than it.
    PanelWindow {
        anchors {
            top: true
            left: true
        }
        exclusionMode: ExclusionMode.Ignore
        WlrLayershell.layer: WlrLayer.Overlay
        WlrLayershell.namespace: "media-player-screenshot"
        implicitWidth: 2
        implicitHeight: 2
        color: "transparent"

        Item {
            id: desktop
            width: shell.size.width + 60
            height: shell.size.height + 60
            clip: true

            Image {
                id: wallpaper
                anchors.fill: parent
                source: COVER
                fillMode: Image.PreserveAspectCrop
                visible: false
            }

            MultiEffect {
                anchors.fill: parent
                source: wallpaper
                autoPaddingEnabled: false
                blurEnabled: true
                blur: 1
                blurMax: 64
            }

            MediaPlayerWidget {
                id: widget
                anchors.centerIn: parent
                width: shell.size.width
                height: shell.size.height
            }
        }

        Rectangle {
            id: settings
            width: 640
            height: page.height + 2 * Theme.spacingL
            color: Theme.surfaceContainer

            MediaPlayerSettings {
                id: page
                x: Theme.spacingL
                y: Theme.spacingL
                width: parent.width - 2 * Theme.spacingL
                pluginService: QtObject {
                    readonly property bool isDesktopInstance: true
                    signal pluginDataChanged(string pluginId)

                    function loadPluginData(pluginId, key, defaultValue) {
                        return defaultValue;
                    }
                }
            }
        }
    }

    Timer {
        interval: 100
        repeat: true
        running: true
        onTriggered: {
            const ready = shell.page || (shell.scene === "idle" ? !widget.hasMedia : widget.playing && TrackArtService.resolvedArtUrl !== "");
            // The art, the theme and the fades need a moment to settle.
            if (!ready || ++shell.ticks < 25)
                return;
            running = false;
            (shell.page ? settings : desktop).grabToImage(result => {
                result.saveToFile(ASSETS + "/" + shell.scene + ".png");
                console.log("SCREENSHOT SAVED", shell.scene);
                shell.scenes = shell.scenes.slice(1);
                if (shell.scene === "")
                    Qt.exit(0);
                else
                    running = true;
            });
        }
    }
}
"""


def capture(dms, language, scenes):
    catalog = ROOT / "translations" / f"{language}.json"
    source = SHELL.replace("CATALOG", catalog.read_text() if catalog.exists() else "{}")
    source = source.replace("SCENES", json.dumps(scenes))
    source = source.replace("COVER", repr(COVER.as_uri())).replace("ASSETS", repr(str(ASSETS)))
    with tempfile.TemporaryDirectory(prefix="media-player-shot-") as directory:
        path, env = isolated_shell(Path(directory), dms, source)
        locale = LOCALES[language]
        env |= {"LANG": locale, "LC_ALL": locale, "LANGUAGE": "", "QT_SCALE_FACTOR": str(SCALE)}
        # The spectrum moves on its own, whatever this machine is playing.
        env["DMS_DISABLE_CAVA"] = "1"
        result = subprocess.run(
            [*quickshell_command(), "--path", str(path), "--no-color"],
            env=env,
            capture_output=True,
            text=True,
            timeout=60,
        )
    output = result.stdout + result.stderr
    if any(f"SCREENSHOT SAVED {scene}" not in output for scene in scenes):
        print(output)
        raise SystemExit("not every screenshot was saved")


def main():
    dms = find_dms()
    if os.environ.get(PRIVATE_BUS) != "1":
        env = {**os.environ, PRIVATE_BUS: "1"}
        return subprocess.call(["dbus-run-session", "--", sys.executable, __file__], env=env)
    player = subprocess.Popen(
        [sys.executable, str(ROOT / "tests/fake_mpris.py"), "--demo"], stdout=subprocess.PIPE, text=True
    )
    try:
        if player.stdout.readline().strip() != "FAKE MPRIS READY":
            raise SystemExit("the demo player did not start")
        for language, scenes in SCENES.items():
            capture(dms, language, scenes)
    finally:
        player.terminate()
    print("saved in", ASSETS)
    return 0


if __name__ == "__main__":
    sys.exit(main())
