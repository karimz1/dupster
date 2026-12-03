import QtQuick
import QtQuick.Layouts

Card {
    id: stat
    property string label: ""
    property string value: ""
    property string caption: ""
    property string iconName: "files"
    property color tone: Theme.accent
    property bool highlight: false
    implicitHeight: 92
    color: highlight ? Theme.accentSoft : Theme.surface
    border.color: highlight ? Qt.rgba(Theme.accent.r, Theme.accent.g, Theme.accent.b, 0.35) : Theme.border
    shadowStrength: highlight ? 0.4 : 0.7

    RowLayout {
        anchors.fill: parent
        anchors.leftMargin: 18
        anchors.rightMargin: 14
        anchors.topMargin: 15
        anchors.bottomMargin: 14
        spacing: 14
        Rectangle {
            Layout.alignment: Qt.AlignTop
            width: 42
            height: 42
            radius: 12
            color: stat.highlight ? Theme.surface : Qt.rgba(stat.tone.r, stat.tone.g, stat.tone.b, Theme.dark ? 0.16 : 0.10)
            Icon {
                anchors.centerIn: parent
                name: stat.iconName
                size: 21
                color: stat.tone
            }
        }
        ColumnLayout {
            Layout.fillWidth: true
            spacing: 2
            Text {
                text: stat.label
                font.family: Theme.font
                font.pixelSize: Theme.textMd
                font.weight: Font.Medium
                color: Theme.textMuted
                elide: Text.ElideRight
                Layout.fillWidth: true
            }
            Text {
                text: stat.value
                font.family: Theme.font
                font.pixelSize: 24
                font.weight: Font.Bold
                color: Theme.text
                elide: Text.ElideRight
                Layout.fillWidth: true
            }
            Text {
                visible: text !== ""
                text: stat.caption
                font.family: Theme.font
                font.pixelSize: Theme.textSm
                color: Theme.textSubtle
                elide: Text.ElideRight
                Layout.fillWidth: true
            }
        }
    }
}
