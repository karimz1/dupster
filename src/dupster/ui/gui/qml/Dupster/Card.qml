import QtQuick
import QtQuick.Effects

Item {
    id: card
    property alias color: bgRect.color
    property alias radius: bgRect.radius
    property alias border: bgRect.border
    property bool elevated: true
    property real shadowStrength: 1.0
    default property alias content: inner.data

    MultiEffect {
        anchors.fill: bgRect
        source: bgRect
        visible: card.elevated
        shadowEnabled: true
        shadowColor: Theme.shadow
        shadowBlur: 0.9
        shadowVerticalOffset: 6 * card.shadowStrength
        shadowOpacity: card.shadowStrength
        blurMax: 32
        autoPaddingEnabled: true
    }
    Rectangle {
        id: bgRect
        anchors.fill: parent
        radius: Theme.radiusLg
        color: Theme.surface
        border.color: Theme.border
        border.width: 1
        Behavior on color { ColorAnimation { duration: Theme.normal } }
    }
    Item {
        id: inner
        anchors.fill: parent
    }
}
