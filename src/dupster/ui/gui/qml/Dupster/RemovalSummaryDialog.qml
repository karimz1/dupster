import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Dialogs
import QtQuick.Layouts

// What the last cleanup removed: every file with its kept copy and SHA-256,
// and the empty folders. Can be saved as HTML, plain text or JSON.
Popup {
    id: dialog
    parent: Overlay.overlay
    anchors.centerIn: parent
    width: Math.min(900, parent ? parent.width - 48 : 900)
    height: Math.min(640, parent ? parent.height - 48 : 640)
    modal: true
    focus: true
    padding: 0
    closePolicy: Popup.CloseOnEscape | Popup.CloseOnPressOutside

    function actionLabel(entry) {
        var text = entry.action === "permanent" ? qsTr("Deleted for good")
                 : entry.action === "restored" ? qsTr("Put back")
                 : qsTr("In the %1").arg(backend.trashName)
        return entry.kind === "folder" ? qsTr("Empty folder") + " · " + text : text
    }
    function stamp() {
        var d = new Date()
        function two(n) { return (n < 10 ? "0" : "") + n }
        return d.getFullYear() + two(d.getMonth() + 1) + two(d.getDate()) + "-" + two(d.getHours()) + two(d.getMinutes())
    }

    FileDialog {
        id: saveDialog
        objectName: "summarySaveDialog"
        property string format: "html"
        title: qsTr("Save the summary")
        fileMode: FileDialog.SaveFile
        defaultSuffix: format === "text" ? "txt" : format
        nameFilters: format === "json" ? [qsTr("JSON file (*.json)")]
                   : format === "text" ? [qsTr("Text file (*.txt)")]
                   : [qsTr("Web page (*.html)")]
        selectedFile: "dupster-removed-" + dialog.stamp() + "." + defaultSuffix
        onAccepted: backend.exportRemovalLog(selectedFile.toString(), format === "text" ? "txt" : format)
    }
    function save(format) {
        saveDialog.format = format
        saveDialog.open()
    }

    Overlay.modal: Rectangle { color: Theme.overlay }
    background: Card { radius: Theme.radiusXl; shadowStrength: 2.2 }

    contentItem: ColumnLayout {
        spacing: 0
        RowLayout {
            Layout.fillWidth: true
            Layout.margins: 24
            Layout.bottomMargin: 12
            spacing: 12
            Rectangle {
                width: 44; height: 44; radius: 14
                color: Theme.accentSoft
                Icon { anchors.centerIn: parent; name: "list"; size: 22; color: Theme.accent }
            }
            ColumnLayout {
                spacing: 2
                Layout.fillWidth: true
                Text {
                    text: qsTr("What was removed")
                    font.family: Theme.font; font.pixelSize: Theme.textXl; font.weight: Font.Bold
                    color: Theme.text
                }
                Text {
                    text: qsTr("Every removed copy, the copy that was kept, and the SHA-256 fingerprint they share.")
                    font.family: Theme.font; font.pixelSize: Theme.textMd
                    color: Theme.textMuted
                    wrapMode: Text.WordWrap
                    Layout.fillWidth: true
                }
            }
            IconButton {
                iconName: "x"
                tip: qsTr("Close")
                onClicked: dialog.close()
            }
        }
        ListView {
            id: list
            objectName: "removedList"
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.leftMargin: 16
            Layout.rightMargin: 16
            clip: true
            spacing: 2
            boundsBehavior: Flickable.StopAtBounds
            model: backend.removalLog
            ScrollBar.vertical: AppScrollBar {}
            delegate: Rectangle {
                id: row
                required property var modelData
                required property int index
                width: list.width - 14
                height: col.implicitHeight + 16
                radius: 10
                color: index % 2 ? "transparent" : Theme.surfaceAlt
                ColumnLayout {
                    id: col
                    anchors.left: parent.left
                    anchors.right: parent.right
                    anchors.verticalCenter: parent.verticalCenter
                    anchors.leftMargin: 12
                    anchors.rightMargin: 12
                    spacing: 2
                    RowLayout {
                        Layout.fillWidth: true
                        spacing: 8
                        Icon { name: row.modelData.kind === "folder" ? "folder-x" : "file"; size: 15; color: Theme.textSubtle }
                        Text {
                            text: row.modelData.name
                            font.family: Theme.font; font.pixelSize: Theme.textBase; font.weight: Font.DemiBold
                            color: Theme.text
                            elide: Text.ElideMiddle
                            Layout.maximumWidth: list.width * 0.35
                        }
                        Text {
                            text: row.modelData.folder
                            font.family: Theme.font; font.pixelSize: Theme.textMd
                            color: Theme.textSubtle
                            elide: Text.ElideMiddle
                            Layout.fillWidth: true
                        }
                        Text {
                            text: row.modelData.size
                            font.family: Theme.font; font.pixelSize: Theme.textMd
                            color: Theme.textMuted
                        }
                        Badge {
                            text: dialog.actionLabel(row.modelData)
                            tone: row.modelData.action === "permanent" ? Theme.warning
                                : row.modelData.action === "restored" ? Theme.success : Theme.accent
                        }
                    }
                    Text {
                        visible: row.modelData.kind === "file"
                        Layout.fillWidth: true
                        Layout.leftMargin: 23
                        text: qsTr("Kept: %1").arg(row.modelData.kept) + "   ·   " + row.modelData.time
                        font.family: Theme.font; font.pixelSize: Theme.textSm
                        color: Theme.textMuted
                        elide: Text.ElideMiddle
                    }
                    Text {
                        visible: row.modelData.kind === "file" && row.modelData.sha256 !== ""
                        Layout.fillWidth: true
                        Layout.leftMargin: 23
                        text: "SHA-256 " + row.modelData.sha256
                        font.family: "monospace"; font.pixelSize: Theme.textXs
                        color: Theme.textSubtle
                        elide: Text.ElideRight
                    }
                }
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
                anchors.leftMargin: 24
                anchors.rightMargin: 20
                spacing: 10
                Text {
                    text: qsTr("Save as")
                    font.family: Theme.font; font.pixelSize: Theme.textMd; font.weight: Font.DemiBold
                    color: Theme.textMuted
                }
                AppButton { objectName: "saveHtmlButton"; variant: "secondary"; text: qsTr("Web page"); iconName: "download"; onClicked: dialog.save("html") }
                AppButton { objectName: "saveTextButton"; variant: "secondary"; text: qsTr("Text"); onClicked: dialog.save("text") }
                AppButton { objectName: "saveJsonButton"; variant: "secondary"; text: "JSON"; onClicked: dialog.save("json") }
                Item { Layout.fillWidth: true }
                AppButton { text: qsTr("Done"); onClicked: dialog.close() }
            }
        }
    }
}
