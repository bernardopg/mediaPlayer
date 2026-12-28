pragma ComponentBehavior: Bound

import QtQuick
import qs.Common
import qs.Services
import "Scene.js" as Scene

// Bars along the bottom of the card that follow the sound. The levels come from the
// shell's CavaService. Without cava the bars move on their own.
Item {
    id: root

    required property bool animate

    readonly property bool live: CavaService.cavaAvailable
    readonly property int bars: Math.max(12, Math.min(56, Math.round(width / 14)))
    readonly property real slot: width / bars
    readonly property real reach: Math.min(height * 0.42, 130)

    // The service listens to the sound only while someone holds it.
    Ref {
        service: CavaService
        active: root.animate
    }

    Repeater {
        model: root.bars

        delegate: Rectangle {
            id: bar
            objectName: "mover"

            required property int index

            readonly property real variation: Scene.scatter(index, 1)
            property real idle: 0.15 + 0.25 * variation
            readonly property real level: root.live ? Scene.bandLevel(CavaService.values, index / (root.bars - 1)) * (0.7 + 0.3 * variation) : idle

            x: (index + 0.18) * root.slot
            width: root.slot * 0.64
            anchors.bottom: parent.bottom
            anchors.bottomMargin: -radius
            height: radius * 2 + root.reach * level
            radius: width / 2
            color: Theme.withAlpha(Theme.primary, 0.2)

            Behavior on height {
                enabled: root.live && root.animate
                SmoothedAnimation {
                    velocity: -1
                    duration: 140
                }
            }

            SequentialAnimation on idle {
                loops: Animation.Infinite
                running: !root.live
                paused: running && !root.animate

                NumberAnimation {
                    to: 0.45 + 0.5 * Scene.scatter(bar.index, 2)
                    duration: 420 + 500 * Scene.scatter(bar.index, 3)
                    easing.type: Easing.InOutSine
                }
                NumberAnimation {
                    to: 0.1 + 0.25 * Scene.scatter(bar.index, 4)
                    duration: 420 + 500 * Scene.scatter(bar.index, 5)
                    easing.type: Easing.InOutSine
                }
            }
        }
    }
}
