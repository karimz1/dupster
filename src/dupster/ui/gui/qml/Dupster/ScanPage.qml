import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts

Flickable {
    id: page
    objectName: "scanScroller"
    readonly property string stage: backend.scanStage
    readonly property int stageIndex: stage === "walk" ? 0 : (stage === "compare" ? 1 : 2)
    readonly property bool compact: height < 560
    contentWidth: width
    contentHeight: Math.max(height, card.height + safetyHint.height + 54)
    boundsBehavior: Flickable.StopAtBounds
    clip: true
    ScrollBar.vertical: AppScrollBar { objectName: "scanScrollBar" }

    Card {
        id: card
        width: Math.min(640, page.width - 48)
        height: content.implicitHeight + 72
        anchors.horizontalCenter: parent.horizontalCenter
        y: (page.contentHeight - height - safetyHint.height - 22) / 2
        radius: Theme.radiusXl

        ColumnLayout {
            id: content
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.top: parent.top
            anchors.margins: 36
            spacing: 0

            Item {
                Layout.alignment: Qt.AlignHCenter
                implicitWidth: page.compact ? 132 : 196
                implicitHeight: implicitWidth
                ProgressRing {
                    anchors.fill: parent
                    indeterminate: page.stage === "walk"
                    value: backend.scanProgress
                    thickness: 11
                }
                ColumnLayout {
                    anchors.centerIn: parent
                    spacing: 0
                    Text {
                        Layout.alignment: Qt.AlignHCenter
                        text: page.stage === "walk" ? backend.formatCount(backend.filesFound)
                                                     : Math.floor(backend.scanProgress * 100) + "%"
                        font.family: Theme.font; font.pixelSize: 34; font.weight: Font.Bold
                        font.features: { "tnum": 1 }
                        color: Theme.text
                    }
                    Text {
                        Layout.alignment: Qt.AlignHCenter
                        text: page.stage === "walk" ? qsTr("files found") : qsTr("compared")
                        font.family: Theme.font; font.pixelSize: Theme.textMd
                        color: Theme.textMuted
                    }
                }
            }

            Text {
                Layout.fillWidth: true
                Layout.topMargin: 26
                horizontalAlignment: Text.AlignHCenter
                wrapMode: Text.WordWrap
                text: page.stage === "walk" ? qsTr("Looking for files…")
                     : page.stage === "compare" ? qsTr("Comparing file contents…")
                     : qsTr("Almost done, preparing your results…")
                font.family: Theme.font; font.pixelSize: Theme.textXl; font.weight: Font.Bold
                color: Theme.text
            }
            Text {
                Layout.alignment: Qt.AlignHCenter
                Layout.fillWidth: true
                Layout.topMargin: 6
                Layout.maximumWidth: 520
                text: page.stage === "walk" ? backend.currentDir
                     : qsTr("Only files with the same size are read, so this is quicker than it looks.")
                font.family: Theme.font; font.pixelSize: Theme.textMd
                color: Theme.textMuted
                elide: Text.ElideMiddle
                horizontalAlignment: Text.AlignHCenter
            }

            // Stage list
            Rectangle {
                Layout.fillWidth: true
                Layout.topMargin: 26
                implicitHeight: stages.implicitHeight + 16
                radius: 14
                color: Theme.surfaceAlt
                border.color: Theme.border
                ColumnLayout {
                    id: stages
                    anchors.fill: parent
                    anchors.margins: 8
                    spacing: 0
                    Repeater {
                        model: [
                            { title: qsTr("Find files"), detail: qsTr("%Ln file(s) in this folder", "", backend.filesFound) },
                            { title: qsTr("Compare contents"), detail: backend.totalFiles > 0 ? qsTr("%1 of %2 checked").arg(backend.formatCount(backend.comparedFiles)).arg(backend.formatCount(backend.totalFiles)) : qsTr("Waiting") },
                            { title: qsTr("Group duplicates"), detail: page.stageIndex === 2 ? qsTr("Working") : qsTr("Waiting") }
                        ]
                        delegate: RowLayout {
                            required property var modelData
                            required property int index
                            readonly property bool done: index < page.stageIndex
                            readonly property bool active: index === page.stageIndex
                            Layout.fillWidth: true
                            Layout.preferredHeight: 44
                            Layout.leftMargin: 10
                            Layout.rightMargin: 12
                            spacing: 12
                            Rectangle {
                                width: 24; height: 24; radius: 12
                                color: parent.done ? Theme.success : (parent.active ? Theme.accentSoft : "transparent")
                                border.width: parent.done ? 0 : 1.5
                                border.color: parent.active ? Theme.accent : Theme.borderStrong
                                Icon { anchors.centerIn: parent; visible: parent.parent.done; name: "check"; size: 14; color: "#FFFFFF" }
                                Rectangle {
                                    anchors.centerIn: parent
                                    visible: parent.parent.active
                                    width: 8; height: 8; radius: 4
                                    color: Theme.accent
                                    SequentialAnimation on opacity {
                                        loops: Animation.Infinite
                                        NumberAnimation { from: 1; to: 0.25; duration: 650 }
                                        NumberAnimation { from: 0.25; to: 1; duration: 650 }
                                    }
                                }
                            }
                            Text {
                                text: modelData.title
                                font.family: Theme.font; font.pixelSize: Theme.textBase
                                font.weight: parent.active ? Font.DemiBold : Font.Medium
                                color: parent.done || parent.active ? Theme.text : Theme.textSubtle
                                Layout.fillWidth: true
                            }
                            Text {
                                text: parent.done ? qsTr("Done") : modelData.detail
                                font.family: Theme.font; font.pixelSize: Theme.textMd
                                font.features: { "tnum": 1 }
                                color: parent.done ? Theme.success : Theme.textMuted
                            }
                        }
                    }
                }
            }

            RowLayout {
                Layout.fillWidth: true
                Layout.topMargin: 24
                spacing: 12
                Icon { name: "clock"; size: 16; color: Theme.textSubtle }
                Text {
                    text: qsTr("Elapsed %1").arg(backend.elapsedText)
                    font.family: Theme.font; font.pixelSize: Theme.textMd
                    font.features: { "tnum": 1 }
                    color: Theme.textMuted
                }
                Item { Layout.fillWidth: true }
                AppButton {
                    objectName: "cancelScanButton"
                    variant: "secondary"
                    text: qsTr("Cancel")
                    iconName: "x"
                    onClicked: backend.cancelScan()
                }
            }
        }
    }

    RowLayout {
        id: safetyHint
        anchors.top: card.bottom
        anchors.topMargin: 22
        anchors.horizontalCenter: parent.horizontalCenter
        width: Math.min(implicitWidth, card.width)
        spacing: 8
        Icon { name: "lock"; size: 15; color: Theme.textSubtle }
        Text {
            text: qsTr("Dupster only reads your files while scanning. Nothing is changed.")
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            font.family: Theme.font; font.pixelSize: Theme.textMd
            color: Theme.textSubtle
        }
    }
}
