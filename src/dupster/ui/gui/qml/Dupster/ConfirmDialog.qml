import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts

Popup {
    id: dialog
    parent: Overlay.overlay
    anchors.centerIn: parent
    width: Math.min(560, parent ? parent.width - 32 : 560)
    height: Math.min(bodyScroll.contentHeight + footer.implicitHeight,
                     parent ? parent.height - 32 : bodyScroll.contentHeight + footer.implicitHeight)
    modal: true
    focus: true
    padding: 0
    closePolicy: Popup.CloseOnEscape

    Overlay.modal: Rectangle {
        color: Theme.overlay
        Behavior on opacity { NumberAnimation { duration: Theme.normal } }
    }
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
        Flickable {
            id: bodyScroll
            Layout.fillWidth: true
            Layout.fillHeight: true
            contentWidth: width
            contentHeight: body.implicitHeight + 56
            clip: true
            boundsBehavior: Flickable.StopAtBounds
            ScrollBar.vertical: AppScrollBar {}
            ColumnLayout {
                id: body
                anchors.left: parent.left
                anchors.right: parent.right
                anchors.top: parent.top
                anchors.margins: 28
                spacing: 0
                Rectangle {
                    width: 56; height: 56; radius: 18
                    color: Theme.dangerSoft
                    Icon { anchors.centerIn: parent; name: "trash-2"; size: 26; color: Theme.danger }
                }
                Text {
                    Layout.topMargin: 18
                    Layout.fillWidth: true
                    wrapMode: Text.WordWrap
                    text: qsTr("Move %Ln file(s) to the %1?", "", backend.markedCount).arg(backend.trashName)
                    font.family: Theme.font; font.pixelSize: Theme.textXl; font.weight: Font.Bold
                    color: Theme.text
                }
                Text {
                    Layout.topMargin: 8
                    Layout.fillWidth: true
                    text: qsTr("One copy of every file is always kept, and you can get anything back from the %1 later.").arg(backend.trashName)
                    wrapMode: Text.WordWrap
                    font.family: Theme.font; font.pixelSize: Theme.textBase
                    lineHeight: 1.25
                    color: Theme.textMuted
                }
                Rectangle {
                    Layout.fillWidth: true
                    Layout.topMargin: 18
                    radius: 12
                    color: Theme.surfaceAlt
                    border.color: Theme.border
                    implicitHeight: files.implicitHeight + 16
                    ColumnLayout {
                        id: files
                        anchors.fill: parent
                        anchors.margins: 8
                        spacing: 0
                        Repeater {
                            model: backend.markedPreview
                            delegate: RowLayout {
                                required property var modelData
                                Layout.fillWidth: true
                                Layout.preferredHeight: 34
                                Layout.leftMargin: 8
                                Layout.rightMargin: 8
                                spacing: 10
                                Icon { name: "file"; size: 15; color: Theme.textSubtle }
                                Text {
                                    text: modelData.name
                                    font.family: Theme.font; font.pixelSize: Theme.textMd; font.weight: Font.Medium
                                    color: Theme.text
                                    elide: Text.ElideMiddle
                                    Layout.maximumWidth: 220
                                }
                                Text {
                                    text: modelData.folder
                                    font.family: Theme.font; font.pixelSize: Theme.textSm
                                    color: Theme.textSubtle
                                    elide: Text.ElideMiddle
                                    Layout.fillWidth: true
                                }
                            }
                        }
                        Text {
                            visible: backend.markedCount > backend.markedPreview.length
                            Layout.leftMargin: 8
                            Layout.preferredHeight: 28
                            verticalAlignment: Text.AlignVCenter
                            text: qsTr("and %1 more").arg(backend.formatCount(backend.markedCount - backend.markedPreview.length))
                            font.family: Theme.font; font.pixelSize: Theme.textMd
                            color: Theme.textMuted
                        }
                    }
                }
                TrashHint {
                    objectName: "confirmTrashHint"
                    Layout.fillWidth: true
                    Layout.topMargin: 14
                    upcoming: true
                    showButton: false
                    bytes: backend.markedBytes
                }
                RowLayout {
                    Layout.topMargin: 16
                    Layout.fillWidth: true
                    spacing: 10
                    CheckDot {
                        objectName: "removeEmptyFoldersCheck"
                        checked: backend.removeEmptyFolders
                        tone: Theme.accent
                        onToggled: backend.setRemoveEmptyFolders(!backend.removeEmptyFolders)
                        activeFocusOnTab: true
                        Accessible.role: Accessible.CheckBox
                        Accessible.name: qsTr("Also remove folders left empty")
                        Accessible.checkable: true
                        Accessible.checked: checked
                        Keys.onSpacePressed: backend.setRemoveEmptyFolders(!backend.removeEmptyFolders)
                    }
                    ColumnLayout {
                        spacing: 1
                        Layout.fillWidth: true
                        Text {
                            text: qsTr("Also remove folders left empty")
                            font.family: Theme.font; font.pixelSize: Theme.textBase; font.weight: Font.DemiBold
                            color: Theme.text
                            MouseArea {
                                anchors.fill: parent
                                cursorShape: Qt.PointingHandCursor
                                onClicked: backend.setRemoveEmptyFolders(!backend.removeEmptyFolders)
                            }
                        }
                        Text {
                            Layout.fillWidth: true
                            text: qsTr("Folders that hold nothing else afterwards go to the %1 too, never the scanned folder itself.").arg(backend.trashName)
                            wrapMode: Text.WordWrap
                            font.family: Theme.font; font.pixelSize: Theme.textMd
                            color: Theme.textMuted
                        }
                    }
                }
            }
        }
        Rectangle {
            id: footer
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
                    objectName: "confirmCancelButton"
                    variant: "secondary"
                    text: qsTr("Cancel")
                    onClicked: dialog.close()
                }
                AppButton {
                    objectName: "confirmMoveButton"
                    variant: "danger"
                    text: qsTr("Move to %1").arg(backend.trashName)
                    iconName: "trash-2"
                    onClicked: { backend.removeMarked(); dialog.close() }
                }
            }
        }
    }
}
