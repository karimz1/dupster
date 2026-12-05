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
    onVisibleChanged: if (!visible) fileMenu.close()

    function positionAtSelectedGroup() {
        if (backend.currentRow < 0) return
        forceLayout()
        positionViewAtIndex(backend.currentRow, ListView.Beginning)
    }

    function openFileMenu(file, button) {
        fileMenu.filePath = file.path
        fileMenu.canMark = file.canMark
        fileMenu.marked = file.marked
        const point = button.mapToItem(fileMenu.parent, button.width, button.height)
        fileMenu.x = point.x - fileMenu.width
        fileMenu.y = point.y
        fileMenu.open()
    }

    Menu {
        id: fileMenu
        objectName: "resultFileMenu"
        parent: Overlay.overlay
        property string filePath: ""
        property bool canMark: false
        property bool marked: false
        width: Math.min(290, parent.width - 12)
        margins: 6
        padding: 6
        font.family: Theme.font; font.pixelSize: Theme.textBase
        palette.window: Theme.surface
        palette.text: Theme.text
        palette.windowText: Theme.text
        palette.light: Theme.surfaceHover
        palette.midlight: Theme.surfaceSunken
        background: Card { radius: 12 }

        MenuItem {
            objectName: "fileActionKeepOnly"
            text: qsTranslate("CompareView", "Keep only this one")
            enabled: fileMenu.canMark && !backend.removing
            opacity: enabled ? 1 : 0.45
            onTriggered: backend.keepOnly(fileMenu.filePath)
        }
        MenuItem {
            objectName: "fileActionToggleMark"
            text: fileMenu.marked ? qsTranslate("PreviewPane", "Keep this copy")
                                  : qsTranslate("PreviewPane", "Trash this copy")
            enabled: fileMenu.canMark && !backend.removing
            opacity: enabled ? 1 : 0.45
            onTriggered: backend.toggleMark(fileMenu.filePath)
        }
        MenuItem {
            objectName: "fileActionReveal"
            text: qsTranslate("PreviewPane", "Show in folder")
            onTriggered: backend.revealFile(fileMenu.filePath)
        }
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
        required property bool ignored
        required property bool collapsed
        readonly property bool current: backend.currentGroup === groupIndex

        width: list.width - list.leftMargin - list.rightMargin
        height: head.height + (collapsed ? 0 : filesColumn.implicitHeight + 10)
        radius: 14
        color: Theme.surface
        border.width: current && !ignored ? 2 : 1
        border.color: current && !ignored ? Qt.rgba(Theme.accent.r, Theme.accent.g, Theme.accent.b, 0.7) : Theme.border
        Behavior on border.color { ColorAnimation { duration: Theme.fast } }

        // Group header
        Rectangle {
            id: head
            width: parent.width
            height: Math.max(62, groupSummary.implicitHeight + 14)
            radius: 14
            color: groupCard.current && !groupCard.ignored ? Theme.accentSoft : Theme.surfaceAlt
            Rectangle { visible: !groupCard.collapsed; anchors.bottom: parent.bottom; width: parent.width; height: 14; color: parent.color }
            Rectangle { visible: !groupCard.collapsed; anchors.bottom: parent.bottom; width: parent.width; height: 1; color: Theme.border }
            MouseArea {
                anchors.fill: parent
                cursorShape: Qt.PointingHandCursor
                onClicked: backend.selectGroup(groupCard.groupIndex)
            }
            RowLayout {
                anchors.fill: parent
                anchors.leftMargin: 14
                anchors.rightMargin: 14
                spacing: groupCard.width < 560 ? 6 : 12
                IconButton {
                    objectName: "collapseGroup_" + groupCard.groupIndex
                    iconName: groupCard.collapsed ? "chevron-right" : "chevron-down"
                    tip: groupCard.collapsed ? qsTr("Expand group") : qsTr("Collapse group")
                    Accessible.name: tip
                    focusPolicy: Qt.StrongFocus
                    onClicked: backend.toggleGroupCollapsed(groupCard.groupIndex)
                }
                Thumb {
                    visible: groupCard.width >= 460
                    opacity: groupCard.ignored ? 0.55 : 1
                    width: 40; height: 40; radius: 10
                    url: groupCard.thumbUrl
                    isImage: groupCard.isImage
                    kind: groupCard.kind
                }
                ColumnLayout {
                    id: groupSummary
                    spacing: 2
                    Layout.fillWidth: true
                    Text {
                        text: groupCard.title
                        font.family: Theme.font; font.pixelSize: Theme.textBase; font.weight: Font.DemiBold
                        color: groupCard.ignored ? Theme.textMuted : Theme.text
                        elide: Text.ElideMiddle
                        Layout.fillWidth: true
                    }
                    Text {
                        objectName: "groupMarkedCount_" + groupCard.groupIndex
                        text: qsTr("%1 of %2 marked for removal")
                              .arg(backend.formatCount(groupCard.markedCount)).arg(backend.formatCount(groupCard.count))
                        font.family: Theme.font; font.pixelSize: Theme.textMd
                        font.weight: Font.DemiBold
                        color: groupCard.markedCount > 0 ? Theme.text : Theme.textMuted
                        elide: Text.ElideRight
                        Layout.fillWidth: true
                    }
                    Text {
                        text: qsTr("%Ln identical copies  ·  %1 each", "", groupCard.count).arg(backend.formatSize(groupCard.size))
                        font.family: Theme.font; font.pixelSize: Theme.textMd
                        color: Theme.textMuted
                        elide: Text.ElideRight
                        Layout.fillWidth: true
                    }
                }
                Badge {
                    visible: groupCard.width >= 640 && !groupCard.ignored
                    text: Theme.kindLabel(groupCard.kind)
                    tone: Theme.kindColor(groupCard.kind)
                }
                Badge {
                    visible: groupCard.width >= 560 && !groupCard.ignored
                    text: qsTr("Save %1").arg(backend.formatSize(groupCard.reclaimable))
                    iconName: "hard-drive"
                    tone: Theme.success
                }
                AppButton {
                    objectName: "ignoreGroup_" + groupCard.groupIndex
                    variant: "secondary"
                    text: groupCard.ignored ? qsTr("Ignored") : qsTr("Ignore group")
                    Accessible.name: groupCard.ignored ? qsTr("Include group again") : text
                    ToolTip.visible: hovered && groupCard.ignored
                    ToolTip.text: Accessible.name
                    enabled: !backend.removing
                    onClicked: backend.toggleGroupIgnored(groupCard.groupIndex)
                }
            }
        }

        Column {
            id: filesColumn
            visible: !groupCard.collapsed
            opacity: groupCard.ignored ? 0.65 : 1
            anchors.top: head.bottom
            anchors.topMargin: 4
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.leftMargin: 6
            anchors.rightMargin: 6
            Repeater {
                model: groupCard.collapsed ? [] : groupCard.files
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
                        acceptedButtons: Qt.LeftButton | Qt.RightButton
                        cursorShape: Qt.PointingHandCursor
                        onClicked: (mouse) => {
                            if (mouse.button === Qt.RightButton)
                                list.openFileMenu(row.modelData, rowActions)
                            else
                                backend.selectFile(row.modelData.path)
                        }
                        onDoubleClicked: (mouse) => {
                            if (mouse.button === Qt.LeftButton) backend.openFile(row.modelData.path)
                        }
                    }
                    ToolTip.visible: rowMa.containsMouse && !rowActions.hovered && !fileMenu.visible
                                     && (folderLabel.truncated || !modifiedLabel.visible)
                    ToolTip.delay: 650
                    ToolTip.text: backend.prettyPath(row.modelData.path) + "\n" + row.modelData.modified
                    RowLayout {
                        anchors.fill: parent
                        anchors.leftMargin: 10
                        anchors.rightMargin: 10
                        spacing: row.width < 490 ? 6 : 12
                        CheckDot {
                            objectName: "markResultFile_" + row.modelData.path
                            checked: row.modelData.marked
                            enabled: row.modelData.canMark
                            opacity: enabled ? 1 : 0
                            onToggled: backend.toggleMark(row.modelData.path)
                        }
                        Thumb {
                            visible: row.width >= 300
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
                                    Layout.fillWidth: true
                                }
                                Badge { visible: row.width >= 540 && row.modelData.isOldest; text: qsTr("Oldest"); tone: Theme.textMuted }
                                Badge { visible: row.width >= 540 && row.modelData.isNewest; text: qsTr("Newest"); tone: Theme.textMuted }
                            }
                            Text {
                                id: folderLabel
                                text: backend.prettyPath(row.modelData.folder)
                                font.family: Theme.font; font.pixelSize: Theme.textSm
                                color: Theme.textSubtle
                                elide: Text.ElideMiddle
                                Layout.fillWidth: true
                            }
                        }
                        Text {
                            id: modifiedLabel
                            visible: row.width >= 490
                            text: row.modelData.modified
                            font.family: Theme.font; font.pixelSize: Theme.textMd
                            color: Theme.textMuted
                            Layout.preferredWidth: 150
                            horizontalAlignment: Text.AlignRight
                        }
                        Badge {
                            visible: row.width >= 360
                            Layout.preferredWidth: 78
                            text: row.modelData.marked ? qsTr("To Trash") : qsTr("Keep")
                            iconName: row.modelData.marked ? "trash-2" : "check"
                            tone: row.modelData.marked ? Theme.danger : Theme.success
                        }
                        IconButton {
                            id: rowActions
                            objectName: "fileActions_" + row.modelData.path
                            iconName: "ellipsis"
                            tip: qsTr("File actions")
                            Accessible.name: tip + " · " + row.modelData.name
                            focusPolicy: Qt.StrongFocus
                            implicitWidth: 32
                            implicitHeight: 32
                            opacity: row.selected || rowMa.containsMouse || hovered || activeFocus
                                     || (fileMenu.visible && fileMenu.filePath === row.modelData.path) ? 1 : 0
                            onClicked: list.openFileMenu(row.modelData, rowActions)
                        }
                    }
                }
            }
        }
    }
}
