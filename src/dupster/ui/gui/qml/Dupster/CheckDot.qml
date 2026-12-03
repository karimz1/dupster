import QtQuick

// A rounded checkbox. Checked means "this copy will be moved to the Trash".
Rectangle {
    id: box
    property bool checked: false
    property bool hovered: ma.containsMouse
    property color tone: Theme.danger
    signal toggled()

    width: 22
    height: 22
    radius: 7
    color: checked ? tone : (hovered ? Theme.surfaceHover : Theme.surface)
    border.width: checked ? 0 : 1.5
    border.color: hovered ? Theme.textSubtle : Theme.borderStrong
    Behavior on color { ColorAnimation { duration: Theme.fast } }

    Icon {
        anchors.centerIn: parent
        name: "check"
        size: 15
        color: "#FFFFFF"
        opacity: box.checked ? 1 : 0
        scale: box.checked ? 1 : 0.6
        Behavior on opacity { NumberAnimation { duration: Theme.fast } }
        Behavior on scale { NumberAnimation { duration: Theme.fast; easing.type: Easing.OutBack } }
    }
    MouseArea {
        id: ma
        anchors.fill: parent
        anchors.margins: -6
        hoverEnabled: true
        cursorShape: Qt.PointingHandCursor
        onClicked: box.toggled()
    }
}
