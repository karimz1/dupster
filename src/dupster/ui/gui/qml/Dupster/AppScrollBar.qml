import QtQuick
import QtQuick.Controls.Basic

// A scroll bar people notice: always shown while there is more to see, with a
// visible track and a handle that grows when hovered or dragged.
ScrollBar {
    id: bar
    property color thumbColor: Theme.textSubtle
    readonly property bool needed: size < 0.999
    policy: needed ? ScrollBar.AlwaysOn : ScrollBar.AlwaysOff
    minimumSize: 0.08
    padding: 2
    implicitWidth: orientation === Qt.Vertical ? (hovered || pressed ? 12 : 10) : 100
    implicitHeight: orientation === Qt.Horizontal ? (hovered || pressed ? 12 : 10) : 100
    Behavior on implicitWidth { NumberAnimation { duration: Theme.fast } }

    background: Rectangle {
        radius: width / 2
        color: Theme.surfaceSunken
        border.width: 1
        border.color: Theme.border
        opacity: bar.needed ? 1 : 0
    }
    contentItem: Rectangle {
        implicitWidth: 6
        implicitHeight: 6
        radius: Math.min(width, height) / 2
        color: bar.pressed ? Theme.accent : (bar.hovered ? Theme.textMuted : bar.thumbColor)
        opacity: bar.needed ? 0.9 : 0
        Behavior on color { ColorAnimation { duration: Theme.fast } }
    }
}
