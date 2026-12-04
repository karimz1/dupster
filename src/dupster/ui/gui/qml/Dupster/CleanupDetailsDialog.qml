import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts

Popup {
    id: dialog
    objectName: "cleanupDetailsDialog"
    property bool showRecycleBinAction: false
    parent: Overlay.overlay
    anchors.centerIn: parent
    width: Math.min(720, parent ? parent.width - 48 : 720)
    height: Math.min(520, parent ? parent.height - 48 : 520)
    padding: 20
    modal: true
    focus: true
    closePolicy: Popup.CloseOnEscape | Popup.CloseOnPressOutside
    onAboutToShow: problemList.model = backend.cleanupProblems()
    onOpened: problemList.positionViewAtBeginning()
    onClosed: problemList.model = []

    Overlay.modal: Rectangle { color: Theme.overlay }
    background: Card { radius: Theme.radiusXl; shadowStrength: 2.2 }

    contentItem: ColumnLayout {
        spacing: 12
        RowLayout {
            Layout.fillWidth: true
            spacing: 12
            Icon { name: "triangle-alert"; size: 22; color: Theme.warning }
            Text {
                Layout.fillWidth: true
                text: qsTr("Skipped items")
                font.family: Theme.font; font.pixelSize: Theme.textXl; font.weight: Font.Bold
                color: Theme.text
            }
            IconButton {
                objectName: "closeCleanupDetailsButton"
                tip: qsTr("Close")
                Accessible.name: tip
                onClicked: dialog.close()
            }
        }

        ListView {
            id: problemList
            objectName: "cleanupDetailsList"
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            spacing: 4
            boundsBehavior: Flickable.StopAtBounds
            reuseItems: true
            model: []
            ScrollBar.vertical: AppScrollBar { objectName: "cleanupDetailsScrollBar" }

            delegate: Column {
                id: row
                required property int index
                required property var modelData
                readonly property var previous: problemList.model[index - 1]
                width: problemList.width - 14
                spacing: 4

                Text {
                    objectName: "cleanupProblemStage"
                    visible: !row.previous || row.previous.purge !== row.modelData.purge
                    width: parent.width
                    topPadding: row.index === 0 ? 0 : 8
                    text: row.modelData.purge ? qsTr("Permanent deletion") : qsTr("Move to %1").arg(backend.trashName)
                    font.family: Theme.font; font.pixelSize: Theme.textBase; font.weight: Font.DemiBold
                    color: Theme.textMuted
                    wrapMode: Text.Wrap
                }

                Rectangle {
                    width: parent.width
                    height: entry.implicitHeight + 16
                    radius: 10
                    color: row.index % 2 ? "transparent" : Theme.surfaceAlt

                    ColumnLayout {
                        id: entry
                        anchors.left: parent.left
                        anchors.right: parent.right
                        anchors.verticalCenter: parent.verticalCenter
                        anchors.leftMargin: 12
                        anchors.rightMargin: 12
                        spacing: 2
                        Text {
                            objectName: "cleanupProblem"
                            Layout.fillWidth: true
                            text: row.modelData.name + "  —  " + row.modelData.reason
                            textFormat: Text.PlainText
                            font.family: Theme.font; font.pixelSize: Theme.textBase
                            color: Theme.text
                            wrapMode: Text.Wrap
                        }
                        Text {
                            Layout.fillWidth: true
                            visible: text !== ""
                            text: row.modelData.folder
                            textFormat: Text.PlainText
                            font.family: Theme.font; font.pixelSize: Theme.textMd
                            color: Theme.textMuted
                            wrapMode: Text.Wrap
                        }
                    }
                }
            }
        }

        ColumnLayout {
            visible: dialog.showRecycleBinAction
            Layout.fillWidth: true
            spacing: 8
            Text {
                objectName: "purgeTrashHelp"
                Layout.fillWidth: true
                text: qsTr("Open the Recycle Bin and review the remaining items. Choose “Empty Recycle Bin” to permanently delete everything in it.")
                font.family: Theme.font; font.pixelSize: Theme.textMd
                color: Theme.textMuted
                wrapMode: Text.WordWrap
            }
            AppButton {
                objectName: "purgeOpenTrashButton"
                variant: "secondary"
                iconName: "trash-2"
                text: qsTr("Open Recycle Bin")
                onClicked: backend.openTrash()
            }
        }
    }
}
