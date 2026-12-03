import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts

// The second, permanent step: delete only the copies Dupster just put in the Trash.
Popup {
    id: dialog
    parent: Overlay.overlay
    anchors.centerIn: parent
    width: 520
    modal: true
    focus: true
    padding: 0
    closePolicy: Popup.CloseOnEscape

    Overlay.modal: Rectangle { color: Theme.overlay }
    enter: Transition {
        ParallelAnimation {
            NumberAnimation { property: "opacity"; from: 0; to: 1; duration: Theme.normal }
            NumberAnimation { property: "scale"; from: 0.94; to: 1; duration: Theme.normal; easing.type: Easing.OutBack }
        }
    }
    exit: Transition { NumberAnimation { property: "opacity"; to: 0; duration: Theme.fast } }
    background: Card { radius: Theme.radiusXl; shadowStrength: 2.2 }

    contentItem: ColumnLayout {
        spacing: 0
        ColumnLayout {
            Layout.fillWidth: true
            Layout.margins: 28
            spacing: 0
            Rectangle {
                width: 56; height: 56; radius: 18
                color: Theme.dangerSoft
                Icon { anchors.centerIn: parent; name: "triangle-alert"; size: 26; color: Theme.danger }
            }
            Text {
                objectName: "freeSpaceTitle"
                Layout.topMargin: 18
                Layout.fillWidth: true
                text: qsTr("Delete %Ln file(s) for good?", "", backend.trashedCount)
                wrapMode: Text.WordWrap
                font.family: Theme.font; font.pixelSize: Theme.textXl; font.weight: Font.Bold
                color: Theme.text
            }
            Text {
                Layout.topMargin: 8
                Layout.fillWidth: true
                text: qsTr("This frees up %1 right away. This can't be undone.").arg(backend.formatSize(backend.trashedBytes))
                wrapMode: Text.WordWrap
                font.family: Theme.font; font.pixelSize: Theme.textBase; font.weight: Font.DemiBold
                color: Theme.danger
            }
            Text {
                Layout.topMargin: 10
                Layout.fillWidth: true
                text: qsTr("Only the copies Dupster just moved to the %1 are deleted. Everything else in your %1 stays where it is, and you keep one copy of every file.").arg(backend.trashName)
                wrapMode: Text.WordWrap
                lineHeight: 1.25
                font.family: Theme.font; font.pixelSize: Theme.textBase
                color: Theme.textMuted
            }
        }
        Rectangle {
            Layout.fillWidth: true
            implicitHeight: 76
            color: Theme.surfaceAlt
            radius: Theme.radiusXl
            Rectangle { width: parent.width; height: Theme.radiusXl; color: parent.color }
            Rectangle { width: parent.width; height: 1; color: Theme.border }
            RowLayout {
                anchors.fill: parent
                anchors.leftMargin: 28
                anchors.rightMargin: 20
                spacing: 10
                Item { Layout.fillWidth: true }
                AppButton {
                    objectName: "freeSpaceCancelButton"
                    variant: "secondary"
                    text: qsTr("Cancel")
                    onClicked: dialog.close()
                }
                AppButton {
                    objectName: "freeSpaceConfirmButton"
                    variant: "danger"
                    iconName: "trash-2"
                    text: qsTr("Delete for good")
                    onClicked: { backend.freeUpSpace(); dialog.close() }
                }
            }
        }
    }
}
