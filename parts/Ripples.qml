pragma ComponentBehavior: Bound

import QtQuick
import qs.Common

// Rings that spread from the album art over the card.
Item {
    id: root

    required property bool animate
    required property point origin

    readonly property int rings: 4
    readonly property real reach: Math.max(width, height) * 1.7
    property real phase: 0

    NumberAnimation on phase {
        from: 0
        to: 1
        duration: 11000
        loops: Animation.Infinite
        running: true
        paused: running && !root.animate
    }

    Repeater {
        model: root.rings

        delegate: Rectangle {
            objectName: "mover"

            required property int index
            readonly property real progress: (root.phase + index / root.rings) % 1

            width: root.reach * progress
            height: width
            x: root.origin.x - width / 2
            y: root.origin.y - height / 2
            radius: width / 2
            color: Theme.withAlpha(Theme.primary, 0.1)
            border.width: 1.5
            border.color: Theme.withAlpha(Theme.primary, 0.5)
            opacity: 1 - progress
        }
    }
}
