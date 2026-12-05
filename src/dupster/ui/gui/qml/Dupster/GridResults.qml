import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts

GridView {
    id: grid
    model: backend.groups
    clip: true
    boundsBehavior: Flickable.StopAtBounds
    readonly property int columns: Math.max(2, Math.floor((width - 28) / 214))
    cellWidth: Math.floor((width - 28) / columns)
    cellHeight: Math.round((cellWidth - 30) * 0.75) + 92
    topMargin: 14
    bottomMargin: 14
    leftMargin: 14
    rightMargin: 14
    reuseItems: true
    ScrollBar.vertical: AppScrollBar {}

    delegate: Item {
        id: cell
        required property int index
        required property int groupIndex
        required property string title
        required property string kind
        required property real size
        required property int count
        required property real reclaimable
        required property int markedCount
        required property string thumbUrl
        required property bool isImage
        required property bool ignored
        readonly property bool current: backend.currentGroup === groupIndex
        width: grid.cellWidth
        height: grid.cellHeight

        Rectangle {
            id: tile
            anchors.fill: parent
            anchors.margins: 7
            radius: 16
            color: tileMa.containsMouse ? Theme.surfaceAlt : Theme.surface
            border.width: cell.current ? 2 : 1
            border.color: cell.current ? Theme.accent : Theme.border
            scale: tileMa.pressed ? 0.985 : 1
            Behavior on scale { NumberAnimation { duration: Theme.fast } }

            MouseArea {
                id: tileMa
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: backend.selectGroup(cell.groupIndex)
                onDoubleClicked: { backend.selectGroup(cell.groupIndex); backend.setViewMode("compare") }
            }

            Item {
                id: pic
                anchors.left: parent.left
                anchors.right: parent.right
                anchors.top: parent.top
                anchors.margins: 8
                height: Math.round(width * 0.75)
                opacity: cell.ignored ? 0.55 : 1
                // A hint of the stacked copies behind the picture.
                Rectangle {
                    anchors.left: parent.left; anchors.right: parent.right
                    anchors.leftMargin: 12; anchors.rightMargin: 12
                    y: -5
                    height: 30
                    radius: 9
                    color: Theme.surfaceSunken
                    border.color: Theme.border
                }
                Thumb {
                    anchors.fill: parent
                    radius: 11
                    url: cell.thumbUrl
                    isImage: cell.isImage
                    kind: cell.kind
                }
                Badge {
                    anchors.left: parent.left
                    anchors.top: parent.top
                    anchors.margins: 8
                    solid: true
                    tone: Qt.rgba(0.05, 0.07, 0.11, 0.72)
                    iconName: "copy"
                    text: "× " + cell.count
                }
                Badge {
                    anchors.right: parent.right
                    anchors.top: parent.top
                    anchors.margins: 8
                    visible: cell.markedCount > 0
                    solid: true
                    tone: Theme.danger
                    iconName: "trash-2"
                    text: cell.markedCount
                }
            }
            ColumnLayout {
                anchors.left: parent.left
                anchors.right: parent.right
                anchors.top: pic.bottom
                anchors.margins: 12
                anchors.topMargin: 10
                spacing: 2
                Text {
                    text: cell.title
                    font.family: Theme.font; font.pixelSize: Theme.textBase; font.weight: Font.DemiBold
                    color: Theme.text
                    elide: Text.ElideMiddle
                    Layout.fillWidth: true
                }
                RowLayout {
                    spacing: 6
                    Layout.fillWidth: true
                    Text {
                        text: backend.formatSize(cell.size)
                        font.family: Theme.font; font.pixelSize: Theme.textMd
                        color: Theme.textMuted
                    }
                    Item { Layout.fillWidth: true }
                    Text {
                        text: cell.ignored ? qsTranslate("ListResults", "Ignored")
                                          : qsTr("Save %1").arg(backend.formatSize(cell.reclaimable))
                        font.family: Theme.font; font.pixelSize: Theme.textMd; font.weight: Font.DemiBold
                        color: cell.ignored ? Theme.textMuted : Theme.success
                    }
                }
            }
        }
    }
}
