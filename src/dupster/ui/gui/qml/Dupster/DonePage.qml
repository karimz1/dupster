import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts

Flickable {
    id: page
    readonly property var r: backend.lastReport
    readonly property bool undone: !!r.undone
    readonly property int moveFailedCount: r.failedCount || 0
    readonly property int purgeFailedCount: r.purgeFailedCount || 0
    readonly property bool hasSkipped: moveFailedCount > 0 || purgeFailedCount > 0
    contentWidth: width
    contentHeight: Math.max(height, doneCard.height + 32)
    clip: true
    boundsBehavior: Flickable.StopAtBounds
    ScrollBar.vertical: AppScrollBar {}

    Card {
        id: doneCard
        width: Math.min(700, page.width - 48)
        height: content.implicitHeight + 80
        anchors.horizontalCenter: parent.horizontalCenter
        y: (page.contentHeight - height) / 2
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
                color: page.undone ? Theme.accentSoft : Theme.successSoft
                Rectangle {
                    anchors.centerIn: parent
                    width: 64; height: 64; radius: 32
                    color: page.undone ? Theme.accent : Theme.success
                    Icon { anchors.centerIn: parent; name: page.undone ? "rotate-ccw" : "check"; size: 34; color: "#FFFFFF" }
                }
                scale: 0.6
                Component.onCompleted: pop.start()
                NumberAnimation on scale { id: pop; running: false; from: 0.6; to: 1; duration: 420; easing.type: Easing.OutBack }
            }
            Text {
                Layout.alignment: Qt.AlignHCenter
                Layout.topMargin: 24
                objectName: "doneTitle"
                Layout.maximumWidth: parent.width
                horizontalAlignment: Text.AlignHCenter
                wrapMode: Text.WordWrap
                text: page.undone ? qsTr("%Ln file(s) put back", "", page.r.restoredCount || 0)
                      : page.hasSkipped ? qsTr("%Ln copy/copies moved to the %1", "", page.r.removed || 0).arg(backend.trashName)
                      : qsTr("All done! %Ln copies cleaned up", "", page.r.removed || 0)
                font.family: Theme.font; font.pixelSize: Theme.text2xl; font.weight: Font.Bold
                color: Theme.text
            }
            Text {
                Layout.alignment: Qt.AlignHCenter
                Layout.topMargin: 8
                Layout.maximumWidth: 480
                horizontalAlignment: Text.AlignHCenter
                wrapMode: Text.WordWrap
                text: page.undone
                      ? qsTr("Everything is back where it was. Scan again to review the duplicates.")
                      : (page.r.purged
                         ? qsTr("One copy of every file is still where it was.")
                         : qsTr("Changed your mind? You can restore them from the %1 at any time.").arg(backend.trashName))
                font.family: Theme.font; font.pixelSize: Theme.textBase
                lineHeight: 1.25
                color: Theme.textMuted
            }

            Text {
                objectName: "doneFolders"
                visible: !page.undone && (page.r.folders || 0) > 0
                Layout.alignment: Qt.AlignHCenter
                Layout.topMargin: 6
                text: qsTr("%Ln empty folder(s) moved to the %1", "", page.r.folders || 0).arg(backend.trashName)
                font.family: Theme.font; font.pixelSize: Theme.textBase; font.weight: Font.Medium
                color: Theme.textMuted
            }

            TrashHint {
                objectName: "doneTrashHint"
                visible: !page.undone && (page.r.removed || 0) > 0 && !page.r.purged
                Layout.fillWidth: true
                Layout.topMargin: 24
                bytes: backend.trashedCount > 0 ? backend.trashedBytes : (page.r.bytes || 0)
                canFree: backend.canFreeUpSpace
                busy: backend.purging
                onFreeRequested: freeDialog.open()
            }

            // After "Free up space now": the space is really back.
            Rectangle {
                objectName: "freedCard"
                visible: !!page.r.purged && (page.r.purgedCount || 0) > 0
                Layout.fillWidth: true
                Layout.topMargin: 24
                implicitHeight: 64
                radius: 14
                color: Theme.successSoft
                RowLayout {
                    anchors.fill: parent
                    anchors.margins: 14
                    spacing: 12
                    Icon { name: "circle-check-big"; size: 22; color: Theme.success }
                    Text {
                        objectName: "freedText"
                        Layout.fillWidth: true
                        text: qsTr("%1 freed by permanently deleting %Ln file(s).", "", page.r.purgedCount).arg(backend.formatSize(page.r.purgedBytes || 0))
                        wrapMode: Text.WordWrap
                        font.family: Theme.font; font.pixelSize: Theme.textBase; font.weight: Font.DemiBold
                        color: Theme.text
                    }
                }
            }

            Rectangle {
                objectName: "cleanupProblems"
                visible: page.hasSkipped
                Layout.fillWidth: true
                Layout.topMargin: 22
                radius: 12
                color: Theme.warningSoft
                implicitHeight: failCol.implicitHeight + 24
                ColumnLayout {
                    id: failCol
                    anchors.fill: parent
                    anchors.margins: 12
                    spacing: 12
                    Repeater {
                        model: [
                            { purge: true, count: page.purgeFailedCount, entries: page.r.purgeFailed || [] },
                            { purge: false, count: page.moveFailedCount, entries: page.r.failed || [] }
                        ].filter(stage => stage.count > 0)
                        delegate: ColumnLayout {
                            id: warningStage
                            required property var modelData
                            Layout.fillWidth: true
                            spacing: 6
                            RowLayout {
                                Layout.fillWidth: true
                                spacing: 8
                                Icon { name: "triangle-alert"; size: 16; color: Theme.warning }
                                Text {
                                    objectName: warningStage.modelData.purge ? "purgeWarningTitle" : "moveWarningTitle"
                                    Layout.fillWidth: true
                                    wrapMode: Text.WordWrap
                                    text: !warningStage.modelData.purge
                                          ? qsTr("%Ln item(s) skipped while moving to the %1", "", warningStage.modelData.count).arg(backend.trashName)
                                          : (page.r.purgeFailedFolderCount === warningStage.modelData.count
                                             ? qsTr("%Ln folder(s) skipped during permanent deletion", "", warningStage.modelData.count)
                                             : qsTr("%Ln item(s) skipped during permanent deletion", "", warningStage.modelData.count))
                                    font.family: Theme.font; font.pixelSize: Theme.textBase; font.weight: Font.DemiBold
                                    color: Theme.text
                                }
                            }
                            Repeater {
                                model: warningStage.modelData.entries.slice(0, 3)
                                delegate: Text {
                                    required property var modelData
                                    objectName: "cleanupProblem"
                                    Layout.fillWidth: true
                                    text: modelData.name + "  —  " + modelData.reason
                                    font.family: Theme.font; font.pixelSize: Theme.textMd
                                    color: Theme.textMuted
                                    wrapMode: Text.Wrap
                                    maximumLineCount: 2
                                    elide: Text.ElideRight
                                }
                            }
                            Text {
                                objectName: "purgeTrashHelp"
                                visible: warningStage.modelData.purge && backend.canOpenRecycleBin
                                Layout.fillWidth: true
                                text: qsTr("Open the Recycle Bin and review the remaining items. Choose “Empty Recycle Bin” to permanently delete everything in it.")
                                font.family: Theme.font; font.pixelSize: Theme.textMd
                                color: Theme.textMuted
                                wrapMode: Text.WordWrap
                            }
                            AppButton {
                                objectName: "purgeOpenTrashButton"
                                visible: warningStage.modelData.purge && backend.canOpenRecycleBin
                                variant: "secondary"
                                iconName: "trash-2"
                                text: qsTr("Open Recycle Bin")
                                onClicked: backend.openTrash()
                            }
                        }
                    }
                }
            }

            // Undo failures: what stayed in the Trash and why.
            Text {
                objectName: "undoProblems"
                visible: page.undone && (page.r.restoreFailedCount || 0) > 0
                Layout.fillWidth: true
                Layout.topMargin: 14
                horizontalAlignment: Text.AlignHCenter
                wrapMode: Text.WordWrap
                text: qsTr("%Ln file(s) stayed in the %1: ", "", page.r.restoreFailedCount || 0).arg(backend.trashName)
                      + (page.r.restoreFailed || []).slice(0, 3).map(function(f) { return f.name + " (" + f.reason + ")" }).join(", ")
                font.family: Theme.font; font.pixelSize: Theme.textMd
                color: Theme.warning
            }

            Flow {
                Layout.fillWidth: true
                Layout.topMargin: 28
                spacing: 10
                layoutDirection: Qt.LeftToRight
                // centre the buttons
                leftPadding: Math.max(0, (width - buttonsWidth) / 2)
                readonly property real buttonsWidth: {
                    var w = 0, n = 0
                    for (var i = 0; i < children.length; ++i)
                        if (children[i].visible) { w += children[i].implicitWidth; n++ }
                    return w + Math.max(0, n - 1) * spacing
                }
                AppButton {
                    objectName: "undoButton"
                    visible: backend.canUndo || backend.restoring
                    enabled: backend.canUndo
                    variant: "secondary"
                    text: backend.restoring ? qsTr("Putting back…") : qsTr("Undo")
                    iconName: "rotate-ccw"
                    Accessible.description: qsTr("Put the files back from the %1").arg(backend.trashName)
                    onClicked: backend.undoRemoval()
                }
                AppButton {
                    objectName: "showRemovedButton"
                    visible: backend.removalLog.length > 0
                    variant: "secondary"
                    text: qsTr("What was removed")
                    iconName: "list"
                    onClicked: summary.open()
                }
                AppButton {
                    variant: "secondary"
                    visible: backend.groupCount > 0 && backend.resultsCurrent && !page.undone
                    text: qsTr("Review remaining")
                    iconName: "arrow-left"
                    onClicked: backend.backToResults()
                }
                AppButton {
                    objectName: "doneScanAgainButton"
                    visible: page.undone
                    text: qsTr("Scan again")
                    iconName: "rotate-ccw"
                    onClicked: backend.startScan()
                }
                AppButton {
                    objectName: "newSearchButton"
                    variant: page.undone ? "secondary" : "primary"
                    text: qsTr("Start a new search")
                    iconName: "folder-search"
                    onClicked: backend.newScan()
                }
            }
        }
    }

    RemovalSummaryDialog { id: summary; objectName: "removalSummary" }
    FreeSpaceDialog { id: freeDialog; objectName: "freeSpaceDialog" }
}
