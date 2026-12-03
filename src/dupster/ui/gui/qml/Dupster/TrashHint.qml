import QtQuick
import QtQuick.Layouts

// Plain-language reminder that the Trash still holds the space until it is emptied.
Rectangle {
    id: hint
    property real bytes: 0
    property bool upcoming: false      // true in the confirm dialog, before anything moved
    property bool showButton: true
    readonly property string bin: backend.trashName

    implicitHeight: row.implicitHeight + 28
    radius: 14
    color: Theme.accentSoft
    border.width: 1
    border.color: Qt.rgba(Theme.accent.r, Theme.accent.g, Theme.accent.b, 0.28)

    RowLayout {
        id: row
        anchors.fill: parent
        anchors.margins: 14
        anchors.leftMargin: 16
        spacing: 14
        Rectangle {
            Layout.alignment: Qt.AlignTop
            width: 34; height: 34; radius: 10
            color: Theme.surface
            Icon { anchors.centerIn: parent; name: "info"; size: 18; color: Theme.accent }
        }
        ColumnLayout {
            Layout.fillWidth: true
            spacing: 3
            Text {
                objectName: "trashHintText"
                Layout.fillWidth: true
                text: hint.upcoming
                      ? qsTr("%1 will go to your %2.").arg(backend.formatSize(hint.bytes)).arg(hint.bin)
                      : qsTr("%1 are now in your %2.").arg(backend.formatSize(hint.bytes)).arg(hint.bin)
                wrapMode: Text.WordWrap
                font.family: Theme.font; font.pixelSize: Theme.textBase; font.weight: Font.DemiBold
                color: Theme.text
            }
            Text {
                Layout.fillWidth: true
                text: hint.upcoming
                      ? qsTr("To actually free up the space, empty your %1 afterwards.").arg(hint.bin)
                      : qsTr("To actually free up the space, empty your %1.").arg(hint.bin)
                wrapMode: Text.WordWrap
                font.family: Theme.font; font.pixelSize: Theme.textMd
                lineHeight: 1.2
                color: Theme.textMuted
            }
        }
        AppButton {
            objectName: "openTrashButton"
            visible: hint.showButton
            Layout.alignment: Qt.AlignVCenter
            variant: "secondary"
            iconName: "trash-2"
            text: qsTr("Open %1").arg(hint.bin)
            onClicked: backend.openTrash()
        }
    }
}
