import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts

// "Scan again?" when files were picked by hand: a new scan starts over.
Popup {
    id: dialog
    parent: Overlay.overlay
    anchors.centerIn: parent
    width: Math.min(480, parent ? parent.width - 48 : 480)
    modal: true
    focus: true
    padding: 0
    closePolicy: Popup.CloseOnEscape
    property var onAccept: null

    function ask(callback) {
        onAccept = callback
        open()
    }

    Overlay.modal: Rectangle { color: Theme.overlay }
    background: Card { radius: Theme.radiusXl; shadowStrength: 2.2 }

    contentItem: ColumnLayout {
        spacing: 0
        ColumnLayout {
            Layout.margins: 28
            spacing: 8
            Rectangle {
                width: 52; height: 52; radius: 16
                color: Theme.warningSoft
                Icon { anchors.centerIn: parent; name: "rotate-ccw"; size: 24; color: Theme.warning }
            }
            Text {
                Layout.topMargin: 10
                Layout.fillWidth: true
                text: qsTr("Start a new scan?")
                wrapMode: Text.WordWrap
                font.family: Theme.font; font.pixelSize: Theme.textXl; font.weight: Font.Bold
                color: Theme.text
            }
            Text {
                Layout.fillWidth: true
                text: qsTr("You picked files by hand. A new scan starts the review over, so that selection is lost. Nothing is moved or deleted.")
                wrapMode: Text.WordWrap
                lineHeight: 1.25
                font.family: Theme.font; font.pixelSize: Theme.textBase
                color: Theme.textMuted
            }
        }
        Rectangle {
            Layout.fillWidth: true
            implicitHeight: 72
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
                    objectName: "rescanCancelButton"
                    variant: "secondary"
                    text: qsTr("Keep reviewing")
                    onClicked: dialog.close()
                }
                AppButton {
                    objectName: "rescanConfirmButton"
                    text: qsTr("Scan again")
                    iconName: "rotate-ccw"
                    onClicked: {
                        var cb = dialog.onAccept
                        dialog.close()
                        if (cb) cb()
                    }
                }
            }
        }
    }
}
