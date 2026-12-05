import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts

// A themed popup menu. items: [{value, label, icon, hint}]
Popup {
    id: menu
    property var items: []
    property string current: ""
    property real maximumHeight: Infinity
    signal picked(string value)
    padding: 6
    width: 300
    modal: false
    focus: true
    closePolicy: Popup.CloseOnEscape | Popup.CloseOnPressOutside

    enter: Transition {
        NumberAnimation { property: "opacity"; from: 0; to: 1; duration: Theme.fast }
        NumberAnimation { property: "scale"; from: 0.96; to: 1; duration: Theme.fast; easing.type: Easing.OutCubic }
    }
    exit: Transition { NumberAnimation { property: "opacity"; to: 0; duration: 100 } }

    background: Card {
        radius: 14
        shadowStrength: 1.4
    }
    contentItem: Flickable {
        id: viewport
        implicitHeight: Math.min(entries.implicitHeight, menu.maximumHeight - menu.topPadding - menu.bottomPadding)
        contentWidth: width
        contentHeight: entries.implicitHeight
        interactive: contentHeight > height
        boundsBehavior: Flickable.StopAtBounds
        clip: true
        ScrollBar.vertical: AppScrollBar {}
        Column {
            id: entries
            width: viewport.width - (viewport.interactive ? 12 : 0)
            spacing: 2
            Repeater {
                model: menu.items
                delegate: Rectangle {
                    id: entry
                    required property var modelData
                    objectName: "menuItem_" + (modelData.value || "")
                    width: entries.width
                    height: modelData.separator ? 9 : (modelData.hint ? 54 : 40)
                    radius: 9
                    color: modelData.separator ? "transparent" : (hover.containsMouse ? Theme.surfaceHover : "transparent")
                    Rectangle {
                        visible: !!entry.modelData.separator
                        anchors.centerIn: parent
                        width: parent.width - 12
                        height: 1
                        color: Theme.border
                    }
                    RowLayout {
                        visible: !entry.modelData.separator
                        anchors.fill: parent
                        anchors.leftMargin: 12
                        anchors.rightMargin: 12
                        spacing: 12
                        Icon {
                            name: entry.modelData.icon || "check"
                            size: 18
                            color: entry.modelData.danger ? Theme.danger : Theme.textMuted
                        }
                        ColumnLayout {
                            spacing: 1
                            Layout.fillWidth: true
                            Text {
                                text: entry.modelData.label || ""
                                font.family: Theme.font
                                font.pixelSize: Theme.textBase
                                font.weight: Font.Medium
                                color: entry.modelData.danger ? Theme.danger : Theme.text
                                Layout.fillWidth: true
                                elide: Text.ElideRight
                            }
                            Text {
                                visible: !!entry.modelData.hint
                                text: entry.modelData.hint || ""
                                font.family: Theme.font
                                font.pixelSize: Theme.textSm
                                color: Theme.textSubtle
                                Layout.fillWidth: true
                                elide: Text.ElideRight
                            }
                        }
                        Icon {
                            visible: menu.current !== "" && entry.modelData.value === menu.current
                            name: "check"
                            size: 16
                            color: Theme.accent
                        }
                    }
                    MouseArea {
                        id: hover
                        anchors.fill: parent
                        enabled: !entry.modelData.separator
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: { menu.picked(entry.modelData.value); menu.close() }
                    }
                }
            }
        }
    }
}
