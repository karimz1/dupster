import QtQuick
import QtQuick.Layouts

// Plain-language reminder that the Trash still holds the space until it is emptied.
Rectangle {
    id: hint
    property real bytes: 0
    property bool upcoming: false      // true in the confirm dialog, before anything moved
    property bool showButton: true
    property bool canFree: false        // Dupster can find its files in the Trash again
    property bool busy: false
    signal freeRequested()
    readonly property string bin: backend.trashName

    implicitHeight: content.implicitHeight + 28
    radius: 14
    color: Theme.accentSoft
    border.width: 1
    border.color: Qt.rgba(Theme.accent.r, Theme.accent.g, Theme.accent.b, 0.28)

    ColumnLayout {
        id: content
        anchors.fill: parent
        anchors.margins: 14
        anchors.leftMargin: 16
        spacing: 12
        RowLayout {
            Layout.fillWidth: true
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
                          : (hint.canFree ? qsTr("To actually free up the space, empty your %1, or free it up now. Only these copies are deleted.").arg(hint.bin)
                                          : qsTr("To actually free up the space, empty your %1.").arg(hint.bin))
                    wrapMode: Text.WordWrap
                    font.family: Theme.font; font.pixelSize: Theme.textMd
                    lineHeight: 1.2
                    color: Theme.textMuted
                }
            }
        }
        Flow {
            visible: hint.showButton
            Layout.fillWidth: true
            Layout.leftMargin: 48
            spacing: 8
            AppButton {
                objectName: "freeUpSpaceButton"
                visible: hint.canFree
                variant: "danger"
                iconName: "hard-drive"
                enabled: !hint.busy
                text: hint.busy ? qsTr("Freeing up space …") : qsTr("Free up space now")
                onClicked: hint.freeRequested()
            }
            AppButton {
                objectName: "openTrashButton"
                variant: hint.canFree ? "ghost" : "secondary"
                iconName: "trash-2"
                text: qsTr("Open %1").arg(hint.bin)
                onClicked: backend.openTrash()
            }
        }
    }
}
