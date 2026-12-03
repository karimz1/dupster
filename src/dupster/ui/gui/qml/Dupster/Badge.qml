import QtQuick
import QtQuick.Layouts

Rectangle {
    id: badge
    property string text: ""
    property string iconName: ""
    property color tone: Theme.accent
    property bool solid: false
    implicitHeight: 22
    implicitWidth: row.implicitWidth + 16
    radius: 11
    color: solid ? tone : Qt.rgba(tone.r, tone.g, tone.b, Theme.dark ? 0.18 : 0.12)
    RowLayout {
        id: row
        anchors.centerIn: parent
        spacing: 4
        Icon {
            visible: badge.iconName !== ""
            name: badge.iconName || "check"
            size: 12
            color: badge.solid ? "#FFFFFF" : badge.tone
        }
        Text {
            text: badge.text
            font.family: Theme.font
            font.pixelSize: Theme.textXs
            font.weight: Font.DemiBold
            color: badge.solid ? "#FFFFFF" : badge.tone
        }
    }
}
