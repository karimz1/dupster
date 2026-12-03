import QtQuick
import QtQuick.Layouts

Rectangle {
    id: chip
    property string label: ""
    property string iconName: ""
    property color iconColor: Theme.textMuted
    property bool selected: false
    property int count: -1
    signal clicked()

    implicitHeight: 34
    implicitWidth: row.implicitWidth + 26
    radius: 17
    color: selected ? Theme.accentSoft : (ma.containsMouse ? Theme.surfaceHover : Theme.surface)
    border.width: 1
    border.color: selected ? Qt.rgba(Theme.accent.r, Theme.accent.g, Theme.accent.b, 0.45) : Theme.border
    Behavior on color { ColorAnimation { duration: Theme.fast } }

    RowLayout {
        id: row
        anchors.centerIn: parent
        spacing: 7
        Icon {
            visible: chip.iconName !== ""
            name: chip.iconName || "file"
            size: 15
            color: chip.selected ? Theme.accent : chip.iconColor
        }
        Text {
            text: chip.label
            font.family: Theme.font
            font.pixelSize: Theme.textMd
            font.weight: chip.selected ? Font.DemiBold : Font.Medium
            color: chip.selected ? Theme.accent : Theme.text
        }
        Rectangle {
            visible: chip.count >= 0
            implicitWidth: Math.max(20, countText.implicitWidth + 10)
            implicitHeight: 20
            radius: 10
            color: chip.selected ? Qt.rgba(Theme.accent.r, Theme.accent.g, Theme.accent.b, 0.18) : Theme.surfaceSunken
            Text {
                id: countText
                anchors.centerIn: parent
                text: chip.count
                font.family: Theme.font
                font.pixelSize: Theme.textXs
                font.weight: Font.DemiBold
                color: chip.selected ? Theme.accent : Theme.textMuted
            }
        }
    }
    MouseArea {
        id: ma
        anchors.fill: parent
        hoverEnabled: true
        cursorShape: Qt.PointingHandCursor
        onClicked: chip.clicked()
    }
}
