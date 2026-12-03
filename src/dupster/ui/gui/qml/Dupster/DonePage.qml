import QtQuick
import QtQuick.Layouts

Item {
    id: page
    readonly property var r: backend.lastReport
    readonly property bool dry: !!r.dryRun

    Card {
        width: 640
        height: content.implicitHeight + 80
        anchors.centerIn: parent
        radius: Theme.radiusXl

        ColumnLayout {
            id: content
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.top: parent.top
            anchors.margins: 40
            spacing: 0

            Rectangle {
                id: badge
                Layout.alignment: Qt.AlignHCenter
                width: 92; height: 92; radius: 46
                color: page.dry ? Theme.accentSoft : Theme.successSoft
                Rectangle {
                    anchors.centerIn: parent
                    width: 64; height: 64; radius: 32
                    color: page.dry ? Theme.accent : Theme.success
                    Icon { anchors.centerIn: parent; name: page.dry ? "eye" : "check"; size: 34; color: "#FFFFFF" }
                }
                scale: 0.6
                Component.onCompleted: pop.start()
                NumberAnimation on scale { id: pop; running: false; from: 0.6; to: 1; duration: 420; easing.type: Easing.OutBack }
            }
            Text {
                Layout.alignment: Qt.AlignHCenter
                Layout.topMargin: 24
                objectName: "doneTitle"
                text: page.dry ? qsTr("Dry run finished, nothing was changed")
                               : qsTr("All done! %1 copies cleaned up").arg(backend.formatCount(page.r.removed || 0))
                font.family: Theme.font; font.pixelSize: Theme.text2xl; font.weight: Font.Bold
                color: Theme.text
            }
            Text {
                Layout.alignment: Qt.AlignHCenter
                Layout.topMargin: 8
                Layout.maximumWidth: 480
                horizontalAlignment: Text.AlignHCenter
                wrapMode: Text.WordWrap
                text: page.dry
                      ? qsTr("%1 files (%2) would be moved to the %3. Go back to make it real.").arg(backend.formatCount(page.r.removed || 0)).arg(backend.formatSize(page.r.bytes || 0)).arg(backend.trashName)
                      : qsTr("Changed your mind? You can restore them from the %1 at any time.").arg(backend.trashName)
                font.family: Theme.font; font.pixelSize: Theme.textBase
                lineHeight: 1.25
                color: Theme.textMuted
            }

            TrashHint {
                objectName: "doneTrashHint"
                visible: !page.dry && (page.r.removed || 0) > 0
                Layout.fillWidth: true
                Layout.topMargin: 24
                bytes: page.r.bytes || 0
            }

            Rectangle {
                visible: (page.r.failedCount || 0) > 0
                Layout.fillWidth: true
                Layout.topMargin: 22
                radius: 12
                color: Theme.warningSoft
                implicitHeight: failCol.implicitHeight + 24
                ColumnLayout {
                    id: failCol
                    anchors.fill: parent
                    anchors.margins: 12
                    spacing: 6
                    RowLayout {
                        spacing: 8
                        Icon { name: "triangle-alert"; size: 16; color: Theme.warning }
                        Text {
                            text: qsTr("%1 files were skipped").arg(page.r.failedCount || 0)
                            font.family: Theme.font; font.pixelSize: Theme.textBase; font.weight: Font.DemiBold
                            color: Theme.text
                        }
                    }
                    Repeater {
                        model: (page.r.failed || []).slice(0, 3)
                        delegate: Text {
                            required property var modelData
                            Layout.fillWidth: true
                            text: modelData.name + "  —  " + modelData.reason
                            font.family: Theme.font; font.pixelSize: Theme.textMd
                            color: Theme.textMuted
                            elide: Text.ElideMiddle
                        }
                    }
                }
            }

            RowLayout {
                Layout.alignment: Qt.AlignHCenter
                Layout.topMargin: 28
                spacing: 10
                AppButton {
                    variant: "secondary"
                    visible: backend.groupCount > 0
                    text: page.dry ? qsTr("Back to review") : qsTr("Review remaining")
                    iconName: "arrow-left"
                    onClicked: backend.backToResults()
                }
                AppButton {
                    text: qsTr("Scan another folder")
                    iconName: "folder-search"
                    onClicked: backend.newScan()
                }
            }
        }
    }
}
