import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts

// A pill-shaped segmented control. model: [{value, label, icon}]
Rectangle {
    id: seg
    property var model: []
    property string value: ""
    property bool compact: false
    property bool iconOnly: false
    signal activated(string value)

    implicitHeight: compact ? 34 : 40
    implicitWidth: row.implicitWidth + 8
    radius: compact ? 10 : 12
    color: Theme.surfaceSunken
    border.color: Theme.border
    border.width: 1

    Rectangle {
        id: thumb
        property Item target: row.children[Math.max(0, seg.indexOf(seg.value))] || null
        x: target ? target.x + row.x : 4
        width: target ? target.width : 0
        y: 4
        height: parent.height - 8
        radius: seg.radius - 3
        color: Theme.surface
        border.color: Theme.border
        border.width: Theme.dark ? 1 : 0
        visible: seg.indexOf(seg.value) >= 0
        Behavior on x { NumberAnimation { duration: Theme.normal; easing.type: Easing.OutCubic } }
        Behavior on width { NumberAnimation { duration: Theme.normal; easing.type: Easing.OutCubic } }
        Rectangle {
            anchors.fill: parent
            anchors.topMargin: 1
            radius: parent.radius
            z: -1
            color: Theme.shadow
            opacity: Theme.dark ? 0 : 0.9
        }
    }

    function indexOf(v) {
        for (var i = 0; i < model.length; ++i)
            if (model[i].value === v) return i
        return -1
    }

    Row {
        id: row
        x: 4
        anchors.verticalCenter: parent.verticalCenter
        spacing: 0
        Repeater {
            model: seg.model
            delegate: Item {
                id: cell
                required property var modelData
                objectName: (seg.objectName || "segment") + "_" + modelData.value
                readonly property bool selected: modelData.value === seg.value
                ToolTip.visible: seg.iconOnly && ma.containsMouse && !!modelData.label
                ToolTip.text: modelData.label || ""
                ToolTip.delay: 500
                width: seg.iconOnly ? seg.height - 8 + 6 : content.implicitWidth + (seg.compact ? 24 : 30)
                height: seg.height - 8
                RowLayout {
                    id: content
                    anchors.centerIn: parent
                    spacing: 7
                    Icon {
                        visible: !!cell.modelData.icon
                        name: cell.modelData.icon || "file"
                        size: seg.compact ? 15 : 16
                        color: cell.selected ? Theme.accent : (ma.containsMouse ? Theme.text : Theme.textMuted)
                    }
                    Text {
                        visible: !seg.iconOnly && !!cell.modelData.label
                        text: cell.modelData.label || ""
                        font.family: Theme.font
                        font.pixelSize: seg.compact ? Theme.textMd : Theme.textBase
                        font.weight: cell.selected ? Font.DemiBold : Font.Medium
                        color: cell.selected ? Theme.text : (ma.containsMouse ? Theme.text : Theme.textMuted)
                    }
                }
                MouseArea {
                    id: ma
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: seg.activated(cell.modelData.value)
                }
            }
        }
    }
}
