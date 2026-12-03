import QtQuick
import QtQuick.Shapes

// Circular progress. indeterminate spins a short arc.
Item {
    id: ring
    property real value: 0
    property bool indeterminate: false
    property real thickness: 12
    property color track: Theme.surfaceSunken
    implicitWidth: 200
    implicitHeight: 200
    property real shown: value
    Behavior on shown { NumberAnimation { duration: 300; easing.type: Easing.OutCubic } }

    Shape {
        anchors.fill: parent
        layer.enabled: true
        layer.samples: 8
        ShapePath {
            strokeColor: ring.track
            strokeWidth: ring.thickness
            fillColor: "transparent"
            capStyle: ShapePath.RoundCap
            PathAngleArc {
                centerX: ring.width / 2; centerY: ring.height / 2
                radiusX: ring.width / 2 - ring.thickness; radiusY: ring.height / 2 - ring.thickness
                startAngle: 0; sweepAngle: 360
            }
        }
    }
    Shape {
        id: arc
        anchors.fill: parent
        layer.enabled: true
        layer.samples: 8
        rotation: ring.indeterminate ? spin.angle : 0
        ShapePath {
            strokeWidth: ring.thickness
            fillColor: "transparent"
            capStyle: ShapePath.RoundCap
            strokeColor: Theme.accentStrong
            fillGradient: null
            PathAngleArc {
                centerX: ring.width / 2; centerY: ring.height / 2
                radiusX: ring.width / 2 - ring.thickness; radiusY: ring.height / 2 - ring.thickness
                startAngle: -90
                sweepAngle: ring.indeterminate ? 80 : Math.max(0.5, 360 * Math.min(1, ring.shown))
            }
        }
    }
    QtObject {
        id: spin
        property real angle: 0
    }
    NumberAnimation {
        target: spin
        property: "angle"
        from: 0; to: 360
        duration: 1100
        loops: Animation.Infinite
        running: ring.indeterminate && ring.visible
    }
}
