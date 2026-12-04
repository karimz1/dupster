import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts

Card {
    id: pane
    readonly property var p: backend.preview
    readonly property bool has: p.path !== undefined
    shadowStrength: 0.5

    Flickable {
        id: previewScroll
        anchors.fill: parent
        anchors.margins: 16
        visible: pane.has
        contentWidth: width
        contentHeight: Math.max(height, previewContent.implicitHeight)
        clip: true
        boundsBehavior: Flickable.StopAtBounds
        ScrollBar.vertical: AppScrollBar {}
    }

    ColumnLayout {
        id: previewContent
        parent: previewScroll.contentItem
        width: previewScroll.width - 12
        height: previewScroll.contentHeight
        spacing: 12

        Rectangle {
            objectName: "panePreview"
            visible: (pane.p.previewKind || "") !== ""
            Layout.fillWidth: true
            Layout.preferredHeight: Math.min(260, Math.max(130, pane.height - 330))
            radius: 14
            color: Theme.surfaceSunken
            TextPreview {
                visible: pane.p.previewKind === "text"
                anchors.fill: parent
                anchors.margins: 8
                path: pane.p.previewKind === "text" ? pane.p.path : ""
            }
            Thumb {
                visible: pane.p.previewKind === "image"
                anchors.fill: parent
                anchors.margins: 10
                radius: 10
                fit: true
                url: pane.p.url || ""
                isImage: !!pane.p.isImage
                kind: pane.p.kind || "other"
                iconSize: 64
            }
        }
        ColumnLayout {
            spacing: 6
            Layout.fillWidth: true
            Text {
                text: pane.p.name || ""
                font.family: Theme.font; font.pixelSize: Theme.textLg; font.weight: Font.DemiBold
                color: Theme.text
                wrapMode: Text.WrapAnywhere
                maximumLineCount: 2
                elide: Text.ElideRight
                Layout.fillWidth: true
            }
            RowLayout {
                spacing: 6
                Badge { text: Theme.kindLabel(pane.p.kind || "other"); tone: Theme.kindColor(pane.p.kind || "other") }
                Badge {
                    text: pane.p.marked ? qsTr("Goes to %1").arg(backend.trashName) : qsTr("Kept")
                    iconName: pane.p.marked ? "trash-2" : "check"
                    tone: pane.p.marked ? Theme.danger : Theme.success
                }
            }
        }
        Rectangle { Layout.fillWidth: true; height: 1; color: Theme.border }
        GridLayout {
            columns: 2
            columnSpacing: 14
            rowSpacing: 9
            Layout.fillWidth: true
            Repeater {
                model: [
                    { k: qsTr("Folder"), v: pane.p.folder || "" },
                    { k: qsTr("Size"), v: backend.formatSize(pane.p.size || 0) },
                    { k: qsTr("Modified"), v: pane.p.modified || "" },
                    { k: qsTr("Dimensions"), v: pane.p.dimensions || "" }
                ]
                delegate: Item {
                    required property var modelData
                    visible: modelData.v !== ""
                    Layout.columnSpan: 2
                    Layout.fillWidth: true
                    implicitHeight: kv.implicitHeight
                    RowLayout {
                        id: kv
                        width: parent.width
                        spacing: 12
                        Text {
                            text: modelData.k
                            font.family: Theme.font; font.pixelSize: Theme.textMd
                            color: Theme.textSubtle
                            Layout.preferredWidth: 84
                        }
                        Text {
                            text: modelData.v
                            font.family: Theme.font; font.pixelSize: Theme.textMd; font.weight: Font.Medium
                            color: Theme.text
                            elide: Text.ElideMiddle
                            Layout.fillWidth: true
                        }
                    }
                }
            }
        }
        Item { Layout.fillHeight: true }
        RowLayout {
            Layout.fillWidth: true
            spacing: 8
            AppButton {
                objectName: "previewMarkButton"
                Layout.fillWidth: true
                enabled: !!pane.p.canMark
                variant: pane.p.marked ? "soft" : "secondary"
                text: pane.p.marked ? qsTr("Keep this copy") : qsTr("Trash this copy")
                iconName: pane.p.marked ? "rotate-ccw" : "trash-2"
                onClicked: backend.toggleMark(pane.p.path)
            }
            IconButton {
                iconName: "external-link"
                tip: qsTr("Open file")
                implicitWidth: 40; implicitHeight: 40
                onClicked: backend.openFile(pane.p.path)
            }
            IconButton {
                iconName: "folder-open"
                tip: qsTr("Show in folder")
                implicitWidth: 40; implicitHeight: 40
                onClicked: backend.revealFile(pane.p.path)
            }
        }
    }

    ColumnLayout {
        anchors.centerIn: parent
        visible: !pane.has
        spacing: 8
        Icon { Layout.alignment: Qt.AlignHCenter; name: "eye"; size: 32; color: Theme.textSubtle }
        Text {
            text: qsTr("Select a file to preview it")
            font.family: Theme.font; font.pixelSize: Theme.textBase
            color: Theme.textMuted
        }
    }
}
