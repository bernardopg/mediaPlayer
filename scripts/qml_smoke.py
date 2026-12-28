#!/usr/bin/env python3
"""Run the widget against the real DMS QML tree and a fake MPRIS player.

The test starts a private D-Bus session, publishes tests/fake_mpris.py on it,
and loads MediaPlayerWidget.qml in an isolated Quickshell instance that reuses
the installed DMS modules (no stubs). It then drives the widget with real
mouse clicks and checks that the player receives them.

Needs a Wayland session, quickshell (or a dms with Quickshell built in),
dbus-run-session and PyGObject. Set DMS_QML_ROOT when the DMS QML tree is not
found automatically. scripts/ci-smoke runs it without a desktop session.
"""

import os
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = ROOT / "test-results"
PRIVATE_BUS = "MEDIA_PLAYER_SMOKE_BUS"

SHELL = """import QtQuick
import QtTest
import Quickshell
import Quickshell.Wayland
import Quickshell.Services.Mpris
import qs.Common
import qs.Services
import qs.DCommon.Common as DC
import qs.Plugin

ShellRoot {
    id: shell

    property int step: 0
    property int waited: 0
    // grabToImage renders a later frame, so the steps wait until it is saved.
    property bool grabbing: false

    Component.onCompleted: {
        DC.Style.theme = Theme;
        DC.Style.settings = SettingsData;
        DC.I18n.backend = I18n;
    }

    function find(item, name) {
        if (!item)
            return null;
        if (item.objectName === name)
            return item;
        const kids = item.children || [];
        for (let i = 0; i < kids.length; i++) {
            const hit = find(kids[i], name);
            if (hit)
                return hit;
        }
        return null;
    }

    function fail(message) {
        console.log("SMOKE FAIL " + message);
        Qt.exit(1);
    }

    function shot(name) {
        grabbing = true;
        const started = widget.grabToImage(result => {
            result.saveToFile(ARTIFACTS + "/" + name + ".png");
            grabbing = false;
            waited = 0;
        });
        if (!started)
            fail("capture not started: " + name);
    }

    // Bare waves on a short card with the largest fixed radius, so any paint
    // outside the rounded bottom corners shows up as opaque pixels.
    function bareWaves(on) {
        window.implicitHeight = on ? 160 : 210;
        SettingsData.radiusMode = on ? "fixed" : "scale";
        SettingsData.fixedRadius = 32;
        widget.pluginData = on ? {
            "backgroundOpacity": 0,
            "borderOpacity": 0
        } : {};
    }

    function offCenter() {
        const button = find(widget, "playButton");
        const seekbar = find(widget, "seekbar");
        return Math.abs(button.mapToItem(seekbar, button.width / 2, 0).x - seekbar.width / 2);
    }

    // One card per arrangement, with the smallest ones, where things could collide.
    property var cards: [[200, 84, "strip"], [420, 88, "strip"], [600, 120, "strip"], [200, 150, "tall"], [320, 420, "tall"], [600, 440, "tall"], [300, 150, "wide"], [900, 300, "wide"], [390, 200, "wide"]]

    function layoutProblem() {
        const [width, height, layout] = cards[0];
        if (widget.layout !== layout)
            return "is " + widget.layout;
        const box = name => {
            const item = find(widget, name);
            return item.mapToItem(widget, 0, 0, item.width, item.height);
        };
        const panel = box("panel");
        const title = box("titleLabel");
        const play = box("playButton");
        const art = box("thumbnail");
        for (const [name, rect] of Object.entries({
            "panel": panel,
            "title": title,
            "play button": play,
            "art": art
        }))
            if (rect.x < 0 || rect.y < 0 || rect.right > width || rect.bottom > height)
                return name + " outside the card: " + rect;
        if (title.width < 90)
            return "no room for the title: " + title;
        if (layout === "strip" ? title.right > play.left : title.bottom > play.top)
            return "title and buttons overlap: " + title + ", " + play;
        if (art.width > 0 && (layout === "tall" ? art.bottom > panel.top : art.right > panel.left))
            return "art and controls overlap: " + art + ", " + panel;
        if (layout !== "strip" && offCenter() > 1)
            return "the buttons are not centered on the seekbar: " + offCenter();
        return "";
    }

    function resize(width, height) {
        window.implicitWidth = width + 10;
        window.implicitHeight = height + 10;
    }

    property var styles: ["spectrum", "ripples", "bubbles", "aurora", "waves"]
    property var pose: null

    // Where a moving part of the background is, whatever the part is.
    function currentPose() {
        const part = find(widget, "mover");
        return [part.x, part.y, part.height];
    }

    function click(name) {
        const button = find(widget, name);
        if (!button || !button.visible || !button.enabled)
            return fail("button not clickable: " + name);
        input.mouseClick(button, button.width / 2, button.height / 2);
    }

    // Motion runs while playing, stops for each way DMS has to turn it off, and comes back.
    property var motionModes: ["on", "reduced", "on", "off", "on"]
    property var motionStart: null
    property int motionTicks: 0
    readonly property bool hasSpeedSteps: SettingsData.motionDuration !== undefined
    property int defaultSpeed: -1

    function setMotion(mode) {
        // DMS 2.2 replaced the duration in ms (0 is off) with speed steps (-1 is off).
        const key = hasSpeedSteps ? "motionDuration" : "animationDuration";
        if (defaultSpeed < 0)
            defaultSpeed = SettingsData[key];
        SettingsData.reduceMotion = mode === "reduced";
        SettingsData[key] = mode === "off" ? (hasSpeedSteps ? -1 : 0) : defaultSpeed;
    }

    function checkMotion() {
        const mode = motionModes[0];
        const moves = mode === "on";
        const now = [find(widget, "artwork").rotation, currentPose()[0]];
        if (++motionTicks > 150)
            return fail("timeout: motion " + mode + ", allowed " + widget.motionAllowed + ", animate " + widget.animate);
        if (motionTicks === 1)
            return setMotion(mode);
        if (widget.motionAllowed !== moves || widget.animate !== moves)
            return;
        if (!motionStart) {
            motionStart = now;
            motionTicks = 2;
            return;
        }
        // A wave that started before its size settled used to creep by a fraction of a pixel.
        const least = moves ? 2 : 0;
        const moved = now.map((value, i) => Math.abs(value - motionStart[i]) > least);
        if (!moves && moved.includes(true))
            return fail("still moving with motion " + mode);
        // Watch for about half a second.
        if (motionTicks < 8 || (moves && moved.includes(false)))
            return;
        console.log("SMOKE motion", mode, motionStart, now);
        motionModes = motionModes.slice(1);
        motionStart = null;
        motionTicks = 0;
    }

    // Each check waits up to 15 s for its condition, then moves on.
    function waitFor(condition, label) {
        if (condition) {
            waited = 0;
            step++;
            return true;
        }
        if (++waited > 150)
            fail("timeout: " + label);
        return false;
    }

    PanelWindow {
        id: window
        anchors {
            top: true
            left: true
        }
        exclusionMode: ExclusionMode.Ignore
        WlrLayershell.layer: WlrLayer.Overlay
        WlrLayershell.namespace: "media-player-smoke"
        implicitWidth: 400
        implicitHeight: 210
        color: "transparent"

        MediaPlayerWidget {
            id: widget
            anchors.fill: parent
            anchors.margins: 5
        }

        TestCase {
            id: input
            when: false
        }
    }

    Loader {
        id: settings
        source: Qt.resolvedUrl("Plugin/MediaPlayerSettings.qml")
    }

    LazyLoader {
        id: blind

        FloatingWindow {
            title: "Media Player smoke test"
            fullscreen: true
            color: "black"
        }
    }

    Timer {
        interval: 100
        repeat: true
        running: true
        onTriggered: {
            if (shell.grabbing) {
                if (++shell.waited > 150)
                    shell.fail("timeout: capture");
                return;
            }
            const player = MprisController.activePlayer;
            const length = shell.find(widget, "lengthLabel");
            const elapsed = shell.find(widget, "elapsedLabel");
            switch (shell.step) {
            case 0:
                shell.waitFor(settings.status === Loader.Ready, "settings component");
                break;
            case 1:
                shell.waitFor(player && player.identity === "Media Player Smoke" && widget.hasMedia && !widget.hidden && MprisController.stableTitle === "Smoke Track 1", "player shows track 1");
                break;
            case 2:
                if (shell.motionModes.length) {
                    shell.checkMotion();
                    break;
                }
                if (length && length.text === "4:24" && shell.offCenter() > 1)
                    return shell.fail("the buttons are not centered on the seekbar: " + shell.offCenter());
                if (shell.waitFor(length && length.text === "4:24" && elapsed && elapsed.text !== "0:00" && shell.find(widget, "seekbar").visible, "length and seekbar")) {
                    console.log("SMOKE track ready", MprisController.stableTitle, elapsed.text, length.text);
                    shell.shot("playing-dark");
                }
                break;
            case 3:
                shell.bareWaves(true);
                shell.step++;
                break;
            case 4:
                shell.waitFor(widget.height === 150 && Theme.cornerRadius === 32 && widget.backgroundOpacity === 0, "short card with a 32 px radius");
                break;
            case 5:
                // The waves are rebuilt after the resize.
                if (shell.waitFor(shell.waited >= 10, "waves rebuilt"))
                    shell.shot("wave-corners");
                break;
            case 6:
                shell.bareWaves(false);
                shell.step++;
                break;
            case 7:
                shell.click("nextButton");
                shell.step++;
                break;
            case 8:
                shell.waitFor(MprisController.stableTitle === "Smoke Track 2", "next reaches player");
                break;
            case 9:
                shell.click("playButton");
                shell.step++;
                break;
            case 10:
                shell.waitFor(player.playbackState === MprisPlaybackState.Paused && !widget.playing, "play button pauses");
                break;
            case 11:
                shell.click("previousButton");
                shell.step++;
                break;
            case 12:
                shell.waitFor(MprisController.stableTitle === "Smoke Track 1", "previous reaches player");
                break;
            case 13:
                Theme.isLightMode = true;
                widget.pluginData = {
                    "showWaves": false,
                    "showArtBackdrop": true,
                    "rotateThumbnail": false,
                    "backgroundOpacity": 95
                };
                shell.step++;
                break;
            case 14:
                if (shell.waitFor(widget.showArtBackdrop && !widget.showWaves && !widget.rotateThumbnail && widget.backgroundOpacity === 0.95, "settings applied"))
                    shell.shot("paused-light");
                break;
            case 15:
                Theme.isLightMode = false;
                widget.pluginData = {};
                player.stop();
                shell.step++;
                break;
            case 16:
                shell.waitFor(!widget.hasMedia && widget.hidden && !widget.visible, "hides when idle");
                break;
            case 17:
                widget.pluginData = {
                    "hideWhenIdle": false
                };
                shell.step++;
                break;
            case 18:
                if (shell.waitFor(widget.visible && !widget.hasMedia, "empty state when not hiding"))
                    shell.shot("empty");
                break;
            case 19:
                player.play();
                shell.step++;
                break;
            case 20:
                if (shell.waitFor(widget.animate, "playing again"))
                    shell.resize(shell.cards[0][0], shell.cards[0][1]);
                break;
            case 21:
                if (widget.width !== shell.cards[0][0] || widget.height !== shell.cards[0][1] || shell.waited < 3) {
                    if (++shell.waited > 150)
                        shell.fail("timeout: card size " + shell.cards[0]);
                    break;
                }
                const problem = shell.layoutProblem();
                if (problem)
                    return shell.fail("card " + shell.cards[0] + ": " + problem);
                shell.waited = 0;
                shell.shot("card-" + shell.cards[0][0] + "x" + shell.cards[0][1]);
                shell.cards = shell.cards.slice(1);
                if (shell.cards.length)
                    shell.resize(shell.cards[0][0], shell.cards[0][1]);
                else
                    shell.step++;
                break;
            case 22:
                if (!shell.pose) {
                    widget.pluginData = {
                        "backgroundStyle": shell.styles[0]
                    };
                    shell.pose = shell.currentPose();
                    break;
                }
                // The first tick can still see the last style, so ask for two moves.
                if (shell.currentPose().some((value, i) => Math.abs(value - shell.pose[i]) > 0.5) && ++shell.waited > 3) {
                    console.log("SMOKE style moves", shell.styles[0]);
                    shell.waited = 0;
                    shell.pose = null;
                    shell.styles = shell.styles.slice(1);
                    if (!shell.styles.length)
                        shell.step++;
                } else if (++shell.waited > 150) {
                    shell.fail("timeout: style does not move: " + shell.styles[0]);
                }
                break;
            case 23:
                // Hyprland tells about windows over a socket that this private shell does not see.
                if (CompositorService.isHyprland) {
                    console.log("SMOKE window cover skipped on Hyprland");
                    shell.step = 26;
                    break;
                }
                blind.active = true;
                shell.step++;
                break;
            case 24:
                if (shell.waitFor(!widget.animate && widget.playing && !shell.find(widget, "seekbar").visible, "pauses behind a full screen window"))
                    blind.active = false;
                break;
            case 25:
                shell.waitFor(widget.animate && shell.find(widget, "seekbar").visible, "moves again without the window");
                break;
            case 26:
                console.log("SMOKE PASS");
                Qt.exit(0);
                break;
            }
        }
    }
}
"""

ERRORS = (
    "TypeError:",
    "ReferenceError:",
    "is not a type",
    "Cannot assign",
    "Unable to assign",
    "Cannot load",
    "Binding loop",
    "Deprecation",
    "SMOKE FAIL",
    "Plugin/Media",
)


def find_dms():
    override = os.environ.get("DMS_QML_ROOT")
    candidates = [Path(override)] if override else []
    candidates += sorted(session_runtime().glob("dms-shell/*"), key=lambda p: p.stat().st_mtime, reverse=True)
    candidates += [Path.home() / ".config/quickshell/dms", Path("/usr/share/quickshell/dms")]
    for path in candidates:
        if (path / "VERSION").exists() and (path / "Modules/Plugins/DesktopPluginComponent.qml").exists():
            return path
    raise SystemExit("DMS QML root not found; set DMS_QML_ROOT to a DMS 2.0 tree")


def quickshell_command():
    """Returns the command that runs a QML path: quickshell, or the one built into dms."""
    if shutil.which("quickshell"):
        return ["quickshell"]
    if shutil.which("dms"):
        return ["dms", "qs"]
    raise SystemExit("quickshell not found: install quickshell, or a dms that has the qs command")


def session_runtime():
    """Returns the runtime folder of the login session, where the shell keeps its files."""
    return Path(f"/run/user/{os.getuid()}")


def wayland_display():
    """Returns the absolute socket path, since the test runs with its own XDG_RUNTIME_DIR."""
    display = os.environ.get("WAYLAND_DISPLAY")
    if display:
        return os.path.join(os.environ.get("XDG_RUNTIME_DIR", str(session_runtime())), display)
    for path in sorted(session_runtime().glob("wayland-*")):
        if path.is_socket():
            return str(path)
    raise SystemExit("no Wayland session found; the QML smoke test needs one")


def isolated_shell(target, dms, source):
    """Writes a shell with the real DMS modules into target; returns its path and environment."""
    # qs.* resolves relative to this shell; reuse the real modules, not stubs.
    for child in dms.iterdir():
        if child.name != "shell.qml":
            (target / child.name).symlink_to(child)
    (target / "Plugin").symlink_to(ROOT)
    path = target / "shell.qml"
    path.write_text(source)
    private_runtime = target / "runtime"
    private_runtime.mkdir(mode=0o700)
    return path, {
        **os.environ,
        "QT_QPA_PLATFORM": "wayland",
        "WAYLAND_DISPLAY": wayland_display(),
        "XDG_RUNTIME_DIR": str(private_runtime),
        "HOME": str(target),
        "XDG_CONFIG_HOME": str(target / "config"),
        "XDG_CACHE_HOME": str(target / "cache"),
        "XDG_DATA_HOME": str(target / "data"),
        "XDG_STATE_HOME": str(target / "state"),
        # GPU rendering by default: the art clip and wave seekbar are shaders.
        "QT_QUICK_BACKEND": os.environ.get("QT_QUICK_BACKEND", ""),
        # DMS writes its color scheme to dconf, which ignores HOME; keep it in memory.
        "GSETTINGS_BACKEND": "memory",
        "QT_LOGGING_RULES": "qml.debug=true",
    }


def alpha_rows(path):
    """Returns the alpha channel of an 8-bit RGBA PNG as rows of bytes."""
    data = path.read_bytes()
    width, height, depth, color, _, _, interlace = struct.unpack(">IIBBBBB", data[16:29])
    if (depth, color, interlace) != (8, 6, 0):
        raise SystemExit(f"{path.name}: expected a plain 8-bit RGBA PNG")
    packed, offset = b"", 8
    while offset < len(data):
        size, kind = struct.unpack(">I4s", data[offset : offset + 8])
        if kind == b"IDAT":
            packed += data[offset + 8 : offset + 8 + size]
        offset += size + 12
    raw, stride, rows = zlib.decompress(packed), width * 4, []
    previous = bytearray(stride)
    for y in range(height):
        start = y * (stride + 1)
        method, row = raw[start], bytearray(raw[start + 1 : start + 1 + stride])
        for i in range(stride):
            left = row[i - 4] if i >= 4 else 0
            up = previous[i]
            corner = previous[i - 4] if i >= 4 else 0
            if method == 1:
                guess = left
            elif method == 2:
                guess = up
            elif method == 3:
                guess = (left + up) // 2
            elif method == 4:
                p = left + up - corner
                guess = min((left, up, corner), key=lambda value: abs(p - value))
            else:
                guess = 0
            row[i] = (row[i] + guess) & 0xFF
        rows.append(bytes(row[3::4]))
        previous = row
    return rows


def corner_errors(path):
    """Checks that the waves stay inside the card's rounded bottom corners.

    With a 32 px radius the point 8 px in from both edges is outside the arc, but
    inside the smaller arc a mask gets when its radius is capped by its own height.
    Captures are in device pixels, so the insets follow the scale of the 150 px card.
    """
    if not path.exists():
        return [f"{path.name} was not captured"]
    rows = alpha_rows(path)
    width, height = len(rows[0]), len(rows)
    problems = []
    for logical in (0, 3, 8):
        inset = logical * height // 150
        for side, x in (("left", inset), ("right", width - 1 - inset)):
            alpha = rows[height - 1 - inset][x]
            if alpha:
                problems.append(f"waves leak past the bottom {side} corner, {logical} px in (alpha {alpha})")
    if not rows[height - 2][width // 2]:
        problems.append("waves are not painted along the bottom edge")
    return problems


def run():
    dms = find_dms()
    quickshell = quickshell_command()
    if not shutil.which("dbus-run-session"):
        raise SystemExit("dbus-run-session is required for the QML smoke test")
    if os.environ.get(PRIVATE_BUS) != "1":
        # Re-run inside a private bus so the fake player never reaches the real shell.
        env = {**os.environ, PRIVATE_BUS: "1"}
        return subprocess.call(["dbus-run-session", "--", sys.executable, __file__], env=env)

    ARTIFACTS.mkdir(exist_ok=True)
    corners = ARTIFACTS / "wave-corners.png"
    corners.unlink(missing_ok=True)
    player = subprocess.Popen(
        [sys.executable, str(ROOT / "tests/fake_mpris.py")],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    try:
        if player.stdout.readline().strip() != "FAKE MPRIS READY":
            raise SystemExit("fake MPRIS player did not start")
        with tempfile.TemporaryDirectory(prefix="media-player-qml-") as directory:
            shell = SHELL.replace("ARTIFACTS", repr(str(ARTIFACTS)))
            path, env = isolated_shell(Path(directory), dms, shell)
            started = time.monotonic()
            try:
                result = subprocess.run(
                    [*quickshell, "--path", str(path), "--no-color"],
                    env=env,
                    capture_output=True,
                    text=True,
                    timeout=90,
                )
            except subprocess.TimeoutExpired as expired:
                for stream in (expired.stdout, expired.stderr):
                    print((stream or b"").decode(errors="replace"))
                raise SystemExit("the QML smoke test did not finish in 90 s") from None
    finally:
        player.terminate()
        calls, _ = player.communicate(timeout=5)

    output = result.stdout + result.stderr
    print(output)
    print(calls)
    plugin_errors = [
        line for line in output.splitlines() if any(error in line for error in ERRORS) and "SMOKE PASS" not in line
    ]
    plugin_errors += corner_errors(corners)
    expected_calls = ("CALL Next", "CALL Pause", "CALL Previous", "CALL Stop")
    missing = [call for call in expected_calls if call not in calls]
    if result.returncode or "SMOKE PASS" not in output or plugin_errors or missing:
        for line in plugin_errors:
            print("unexpected:", line)
        if missing:
            print("player never received:", ", ".join(missing))
        return 1
    print(
        f"QML smoke passed in {time.monotonic() - started:.1f}s with real DMS imports:",
        dms,
        (dms / "VERSION").read_text().strip(),
    )
    return 0


if __name__ == "__main__":
    sys.exit(run())
