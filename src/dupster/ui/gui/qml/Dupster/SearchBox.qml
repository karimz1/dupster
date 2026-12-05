import QtQuick
import QtQuick.Controls.Basic

TextField {
    id: field
    property bool compact: false
    implicitHeight: compact ? 34 : 40
    leftPadding: compact ? 8 : 40
    rightPadding: compact ? (text === "" ? 8 : 28) : 34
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
            visible: !field.compact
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
        width: field.compact ? 24 : 30
        height: width
        iconName: "x"
        iconSize: 15
        visible: field.text !== ""
        onClicked: field.text = ""
    }
}
