import QtQuick
import Quickshell
import Quickshell.Hyprland
import Quickshell.Wayland
import qs.Services
import "Scene.js" as Scene

// Tells when windows hide the widget. The shell keeps drawing a covered widget, so the
// animations would cost processor time that nobody sees.
QtObject {
    id: root

    // The layer surface of the widget, or null.
    required property var surface
    // Windows are looked at only while this is true.
    required property bool active

    // Tiled windows leave gaps, so a few visible pixels do not count.
    readonly property bool covered: active && !!surface?.screen && (CompositorService.isHyprland ? Scene.coveredShare(area, windows()) >= 0.9 : filled())
    readonly property var area: ({
            "x": surface?.margins?.left ?? 0,
            "y": surface?.margins?.top ?? 0,
            "width": surface?.width ?? 0,
            "height": surface?.height ?? 0
        })

    // Hyprland tells where each window is.
    function windows() {
        const screen = surface.screen.name;
        const monitor = Hyprland.monitors.values.find(m => m.name === screen);
        const bare = name => String(name ?? "").replace(/^special:/, "");
        const special = bare(CompositorService.hyprlandVisibleSpecialWorkspaces[screen]);
        const found = [];
        for (const toplevel of Hyprland.toplevels.values) {
            const win = toplevel.lastIpcObject;
            if (!monitor || toplevel.monitor !== monitor || !win?.at || !win.size || win.hidden || win.mapped === false)
                continue;
            const place = toplevel.workspace;
            const raised = special && String(place?.name).startsWith("special") && bare(place.name) === special;
            if (win.pinned || raised || (place && place === monitor.activeWorkspace))
                found.push({
                    "x": win.at[0] - monitor.x,
                    "y": win.at[1] - monitor.y,
                    "width": win.size[0],
                    "height": win.size[1]
                });
        }
        return found;
    }

    // Other compositors tell only the state of a window, so look for one that fills the screen.
    function filled() {
        return ToplevelManager.toplevels.values.some(win => win.activated && (win.fullscreen || win.maximized) && Array.from(win.screens).some(s => s?.name === surface.screen.name));
    }

    // Hyprland sends no event when a window is moved or resized by hand. Without this the
    // widget could stay still after the window moved away.
    property Timer refresh: Timer {
        interval: 2000
        repeat: true
        running: root.covered && CompositorService.isHyprland
        onTriggered: Hyprland.refreshToplevels()
    }
}
