pragma ComponentBehavior: Bound

import QtQuick
import QtQuick.Shapes
import qs.Common

// Three soft lights in the theme's colors that drift over the card.
Item {
    id: root

    required property bool animate

    Repeater {
        model: [
            {
                "color": Theme.primary,
                "strength": 0.38,
                "x": 0.12,
                "y": 0.2,
                "phase": Math.PI,
                "duration": 19000
            },
            {
                "color": Theme.tertiary,
                "strength": 0.32,
                "x": 0.9,
                "y": 0.3,
                "phase": 0,
                "duration": 23000
            },
            {
                "color": Theme.primaryContainer,
                "strength": 0.95,
                "x": 0.6,
                "y": 0.95,
                "phase": Math.PI / 2,
                "duration": 29000
            }
        ]

        // The gradient is built once per size; the loop only moves it.
        delegate: Shape {
            id: light
            objectName: "mover"

            required property var modelData
            property real angle: modelData.phase

            width: Math.max(root.width, root.height) * 0.95
            height: width
            x: root.width * (modelData.x + 0.16 * Math.cos(angle)) - width / 2
            y: root.height * (modelData.y + 0.16 * Math.sin(angle)) - height / 2
            preferredRendererType: Shape.CurveRenderer

            ShapePath {
                strokeWidth: -1
                fillGradient: RadialGradient {
                    centerX: light.width / 2
                    centerY: light.height / 2
                    centerRadius: light.width / 2
                    focalX: centerX
                    focalY: centerY

                    GradientStop {
                        position: 0
                        color: Theme.withAlpha(light.modelData.color, light.modelData.strength)
                    }
                    GradientStop {
                        position: 0.5
                        color: Theme.withAlpha(light.modelData.color, light.modelData.strength * 0.35)
                    }
                    GradientStop {
                        position: 1
                        color: Theme.withAlpha(light.modelData.color, 0)
                    }
                }

                PathRectangle {
                    width: light.width
                    height: light.height
                }
            }

            NumberAnimation on angle {
                from: light.modelData.phase
                to: light.modelData.phase + 2 * Math.PI
                duration: light.modelData.duration
                loops: Animation.Infinite
                running: true
                paused: running && !root.animate
            }
        }
    }
}
