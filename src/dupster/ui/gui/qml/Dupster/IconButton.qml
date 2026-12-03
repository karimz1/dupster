import QtQuick
import QtQuick.Controls.Basic

AbstractButton {
    id: control
    property string iconName: "x"
    property color iconColor: Theme.textMuted
    property int iconSize: 18
    property string tip: ""
    property bool active: false
    implicitWidth: 38
    implicitHeight: 38
    hoverEnabled: true

    HoverHandler { cursorShape: Qt.PointingHandCursor }
    ToolTip.visible: tip !== "" && hovered
    ToolTip.delay: 500
    ToolTip.text: tip

    contentItem: Item {
        Icon {
            anchors.centerIn: parent
            name: control.iconName
            size: control.iconSize
            color: control.active ? Theme.accent : (control.hovered ? Theme.text : control.iconColor)
        }
    }
    background: Rectangle {
        radius: 10
        color: control.active ? Theme.accentSoft : (control.hovered ? Theme.surfaceHover : "transparent")
        Behavior on color { ColorAnimation { duration: Theme.fast } }
    }
}
