import QtQuick
import QtQuick.Controls.Basic

TextField {
    id: field
    implicitHeight: 40
    leftPadding: 40
    rightPadding: 34
    font.family: Theme.font
    font.pixelSize: Theme.textBase
    color: Theme.text
    placeholderTextColor: Theme.textSubtle
    selectionColor: Theme.accent
    selectedTextColor: Theme.textOnAccent
    background: Rectangle {
        radius: 12
        color: Theme.surface
        border.width: field.activeFocus ? 2 : 1
        border.color: field.activeFocus ? Theme.accent : Theme.border
        Behavior on border.color { ColorAnimation { duration: Theme.fast } }
        Icon {
            anchors.left: parent.left
            anchors.leftMargin: 13
            anchors.verticalCenter: parent.verticalCenter
            name: "search"
            size: 17
            color: Theme.textSubtle
        }
    }
    IconButton {
        anchors.right: parent.right
        anchors.rightMargin: 4
        anchors.verticalCenter: parent.verticalCenter
        width: 30
        height: 30
        iconName: "x"
        iconSize: 15
        visible: field.text !== ""
        onClicked: field.text = ""
    }
}
