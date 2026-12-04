import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts

ListView {
    id: list
    objectName: "resultsList"
    model: backend.groups
    spacing: 12
    topMargin: 14
    bottomMargin: 14
    leftMargin: 14
    rightMargin: 14
    clip: true
    boundsBehavior: Flickable.StopAtBounds
    currentIndex: backend.currentRow
    highlightFollowsCurrentItem: false
    reuseItems: true
    ScrollBar.vertical: AppScrollBar {}

    onCurrentIndexChanged: {
        if (visible && currentIndex >= 0) positionViewAtIndex(currentIndex, ListView.Visible)
    }

    delegate: Rectangle {
        id: groupCard
        required property int index
        required property int groupIndex
        required property string title
        required property string kind
        required property real size
        required property int count
        required property real reclaimable
        required property int markedCount
        required property var files
        required property string thumbUrl
        required property bool isImage
        readonly property bool current: backend.currentGroup === groupIndex

        width: list.width - list.leftMargin - list.rightMargin
        height: head.height + filesColumn.implicitHeight + 10
        radius: 14
        color: Theme.surface
        border.width: current ? 2 : 1
        border.color: current ? Qt.rgba(Theme.accent.r, Theme.accent.g, Theme.accent.b, 0.7) : Theme.border
        Behavior on border.color { ColorAnimation { duration: Theme.fast } }

        // Group header
        Rectangle {
            id: head
            width: parent.width
            height: 62
            radius: 14
            color: groupCard.current ? Theme.accentSoft : Theme.surfaceAlt
            Rectangle { anchors.bottom: parent.bottom; width: parent.width; height: 14; color: parent.color }
            Rectangle { anchors.bottom: parent.bottom; width: parent.width; height: 1; color: Theme.border }
            MouseArea {
                anchors.fill: parent
                cursorShape: Qt.PointingHandCursor
                onClicked: backend.selectGroup(groupCard.groupIndex)
            }
            RowLayout {
                anchors.fill: parent
                anchors.leftMargin: 14
                anchors.rightMargin: 14
                spacing: 12
                Thumb {
                    width: 40; height: 40; radius: 10
                    url: groupCard.thumbUrl
                    isImage: groupCard.isImage
                    kind: groupCard.kind
                }
                ColumnLayout {
                    spacing: 2
                    Layout.fillWidth: true
                    Text {
                        text: groupCard.title
                        font.family: Theme.font; font.pixelSize: Theme.textBase; font.weight: Font.DemiBold
                        color: Theme.text
                        elide: Text.ElideMiddle
                        Layout.fillWidth: true
                    }
                    Text {
                        text: qsTr("%Ln identical copies  ·  %1 each", "", groupCard.count).arg(backend.formatSize(groupCard.size))
                        font.family: Theme.font; font.pixelSize: Theme.textMd
                        color: Theme.textMuted
                    }
                }
                Badge {
                    text: Theme.kindLabel(groupCard.kind)
                    tone: Theme.kindColor(groupCard.kind)
                }
                Badge {
                    text: qsTr("Save %1").arg(backend.formatSize(groupCard.reclaimable))
                    iconName: "hard-drive"
                    tone: Theme.success
                }
            }
        }

        Column {
            id: filesColumn
            anchors.top: head.bottom
            anchors.topMargin: 4
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.leftMargin: 6
            anchors.rightMargin: 6
            Repeater {
                model: groupCard.files
                delegate: Rectangle {
                    id: row
                    required property var modelData
                    objectName: "resultFile_" + modelData.path
                    readonly property bool selected: backend.currentPath === modelData.path
                    width: filesColumn.width
                    height: 52
                    radius: 10
                    color: selected ? Theme.surfaceHover : (rowMa.containsMouse ? Theme.surfaceAlt : "transparent")
                    MouseArea {
                        id: rowMa
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: backend.selectFile(row.modelData.path)
                        onDoubleClicked: backend.openFile(row.modelData.path)
                    }
                    RowLayout {
                        anchors.fill: parent
                        anchors.leftMargin: 10
                        anchors.rightMargin: 10
                        spacing: 12
                        CheckDot {
                            objectName: "markResultFile_" + row.modelData.path
                            checked: row.modelData.marked
                            enabled: row.modelData.canMark
                            opacity: enabled ? 1 : 0
                            onToggled: backend.toggleMark(row.modelData.path)
                        }
                        Thumb {
                            width: 34; height: 34; radius: 8
                            url: row.modelData.url
                            isImage: row.modelData.isImage
                            kind: row.modelData.kind
                            opacity: row.modelData.marked ? 0.55 : 1
                        }
                        ColumnLayout {
                            spacing: 1
                            Layout.fillWidth: true
                            RowLayout {
                                spacing: 8
                                Layout.fillWidth: true
                                Text {
                                    text: row.modelData.name
                                    font.family: Theme.font; font.pixelSize: Theme.textBase; font.weight: Font.Medium
                                    color: row.modelData.marked ? Theme.textMuted : Theme.text
                                    font.strikeout: false
                                    elide: Text.ElideMiddle
                                    Layout.maximumWidth: 320
                                }
                                Badge { visible: row.modelData.isOldest; text: qsTr("Oldest"); tone: Theme.textMuted }
                                Badge { visible: row.modelData.isNewest; text: qsTr("Newest"); tone: Theme.textMuted }
                                Item { Layout.fillWidth: true }
                            }
                            Text {
                                text: backend.prettyPath(row.modelData.folder)
                                font.family: Theme.font; font.pixelSize: Theme.textSm
                                color: Theme.textSubtle
                                elide: Text.ElideMiddle
                                Layout.fillWidth: true
                            }
                        }
                        Text {
                            text: row.modelData.modified
                            font.family: Theme.font; font.pixelSize: Theme.textMd
                            color: Theme.textMuted
                            Layout.preferredWidth: 150
                            horizontalAlignment: Text.AlignRight
                        }
                        Badge {
                            Layout.preferredWidth: 78
                            text: row.modelData.marked ? qsTr("To Trash") : qsTr("Keep")
                            iconName: row.modelData.marked ? "trash-2" : "check"
                            tone: row.modelData.marked ? Theme.danger : Theme.success
                        }
                    }
                }
            }
        }
    }
}
