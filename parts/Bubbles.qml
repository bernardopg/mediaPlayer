pragma ComponentBehavior: Bound

import QtQuick
import qs.Common
import "Scene.js" as Scene

// Soft bubbles that rise from the bottom of the card and fade near the top.
Item {
    id: root

    required property bool animate

    Repeater {
        model: Math.max(10, Math.min(30, Math.round(root.width * root.height / 7000)))

        delegate: Rectangle {
            id: bubble
            objectName: "mover"

            required property int index

            readonly property real start: Scene.scatter(index, 3)
            property real shift: 0
            readonly property real progress: (start + shift) % 1

            width: 8 + 26 * Scene.scatter(index, 1)
            height: width
            radius: width / 2
            x: Scene.scatter(index, 2) * (root.width - width) + Math.sin((progress * 2 + start) * 2 * Math.PI) * 6
            y: root.height - progress * (root.height + height)
            color: Theme.withAlpha(index % 3 ? Theme.primary : Theme.tertiary, 0.2)
            border.width: 1
            border.color: Theme.withAlpha(index % 3 ? Theme.primary : Theme.tertiary, 0.35)
            opacity: Math.sin(progress * Math.PI)

            NumberAnimation on shift {
                from: 0
                to: 1
                duration: 9000 + 9000 * Scene.scatter(bubble.index, 4)
                loops: Animation.Infinite
                running: true
                paused: running && !root.animate
            }
        }
    }
}
