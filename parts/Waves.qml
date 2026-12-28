pragma ComponentBehavior: Bound

import QtQuick
import QtQuick.Shapes
import qs.Common
import "../MediaFormat.js" as MediaFormat

// Three translucent waves along the bottom of the card.
Item {
    id: root

    required property bool animate

    Item {
        id: sea
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        height: Math.min(parent.height * 0.3, 140)

        Repeater {
            model: [
                {
                    "alpha": 0.06,
                    "amplitude": 0.16,
                    "cycles": 2,
                    "phase": 0,
                    "duration": 9000
                },
                {
                    "alpha": 0.09,
                    "amplitude": 0.12,
                    "cycles": 3,
                    "phase": 1.4,
                    "duration": 7000
                },
                {
                    "alpha": 0.12,
                    "amplitude": 0.09,
                    "cycles": 4,
                    "phase": 2.6,
                    "duration": 5200
                }
            ]

            // Built once per size; the loop only moves the strip. A Canvas would lose its
            // paint when the media starts while a window covers the desktop.
            delegate: Shape {
                id: wave
                objectName: "mover"

                required property var modelData

                property real shift: 0
                readonly property real period: sea.width / modelData.cycles
                readonly property real amplitude: height * modelData.amplitude

                width: sea.width + period
                height: sea.height
                x: -shift * period
                preferredRendererType: Shape.CurveRenderer

                ShapePath {
                    strokeWidth: -1
                    fillColor: Theme.withAlpha(Theme.primary, wave.modelData.alpha)

                    PathPolyline {
                        path: {
                            const points = [Qt.point(0, wave.height)];
                            if (sea.width <= 0 || wave.height <= 0)
                                return points;
                            for (let x = 0; x < wave.width + 4; x += 4)
                                points.push(Qt.point(x, MediaFormat.waveY(x, sea.width, wave.amplitude + 2, wave.amplitude, wave.modelData.cycles, wave.modelData.phase)));
                            points.push(Qt.point(points[points.length - 1].x, wave.height));
                            return points;
                        }
                    }
                }

                NumberAnimation on shift {
                    from: 0
                    to: 1
                    duration: wave.modelData.duration
                    loops: Animation.Infinite
                    running: true
                    paused: running && !root.animate
                }
            }
        }
    }
}
