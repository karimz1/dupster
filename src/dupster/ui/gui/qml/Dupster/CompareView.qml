import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts

Item {
    id: view
    readonly property var info: backend.currentGroupInfo
    readonly property var files: backend.currentFiles

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 18
        spacing: 14
        visible: view.files.length > 0

        RowLayout {
            Layout.fillWidth: true
            spacing: 10
            IconButton {
                iconName: "chevron-left"
                tip: qsTr("Previous group")
                enabled: (view.info.row || 0) > 0
                opacity: enabled ? 1 : 0.4
                onClicked: backend.stepGroup(-1)
            }
            ColumnLayout {
                spacing: 1
                Layout.fillWidth: true
                Text {
                    text: view.info.title || ""
                    font.family: Theme.font; font.pixelSize: Theme.textLg; font.weight: Font.DemiBold
                    color: Theme.text
                    elide: Text.ElideMiddle
                    Layout.fillWidth: true
                }
                Text {
                    text: qsTr("Group %1 of %2  ·  %3 identical copies  ·  %4 each")
                          .arg((view.info.row || 0) + 1).arg(backend.visibleGroupCount)
                          .arg(view.info.count || 0).arg(backend.formatSize(view.info.size || 0))
                    font.family: Theme.font; font.pixelSize: Theme.textMd
                    color: Theme.textMuted
                }
            }
            Badge {
                iconName: "shield-check"
                text: qsTr("Byte-identical · SHA-256 %1…").arg((view.info.digest || "").substring(0, 10))
                tone: Theme.success
            }
            IconButton {
                iconName: "chevron-right"
                tip: qsTr("Next group")
                enabled: (view.info.row || 0) < backend.visibleGroupCount - 1
                opacity: enabled ? 1 : 0.4
                onClicked: backend.stepGroup(1)
            }
        }

        ListView {
            id: cards
            Layout.fillWidth: true
            Layout.fillHeight: true
            orientation: ListView.Horizontal
            spacing: 14
            clip: true
            model: view.files
            boundsBehavior: Flickable.StopAtBounds
            readonly property int perPage: Math.min(Math.max(view.files.length, 1), 3)
            ScrollBar.horizontal: ScrollBar { policy: ScrollBar.AsNeeded }

            delegate: Rectangle {
                id: fileCard
                required property var modelData
                readonly property bool marked: modelData.marked
                readonly property bool selected: backend.currentPath === modelData.path
                width: (cards.width - cards.spacing * (cards.perPage - 1)) / cards.perPage
                height: cards.height - 4
                radius: 16
                color: Theme.surfaceAlt
                border.width: 2
                border.color: marked ? Qt.rgba(Theme.danger.r, Theme.danger.g, Theme.danger.b, 0.55)
                                     : Qt.rgba(Theme.success.r, Theme.success.g, Theme.success.b, 0.55)
                Behavior on border.color { ColorAnimation { duration: Theme.normal } }

                MouseArea {
                    anchors.fill: parent
                    onClicked: backend.selectFile(fileCard.modelData.path)
                    onDoubleClicked: backend.openFile(fileCard.modelData.path)
                }

                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 12
                    spacing: 10

                    Segmented {
                        Layout.fillWidth: true
                        compact: true
                        value: fileCard.marked ? "trash" : "keep"
                        model: [
                            { value: "keep", label: qsTr("Keep"), icon: "check" },
                            { value: "trash", label: qsTr("Move to Trash"), icon: "trash-2" }
                        ]
                        onActivated: (v) => { if ((v === "trash") !== fileCard.marked) backend.toggleMark(fileCard.modelData.path) }
                    }

                    Rectangle {
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        radius: 12
                        color: Theme.surfaceSunken
                        Thumb {
                            anchors.fill: parent
                            anchors.margins: 8
                            radius: 10
                            fit: true
                            url: fileCard.modelData.url
                            isImage: fileCard.modelData.isImage
                            kind: fileCard.modelData.kind
                            iconSize: 56
                            opacity: fileCard.marked ? 0.5 : 1
                            Behavior on opacity { NumberAnimation { duration: Theme.normal } }
                        }
                        Badge {
                            anchors.left: parent.left
                            anchors.bottom: parent.bottom
                            anchors.margins: 12
                            solid: true
                            tone: fileCard.marked ? Theme.danger : Theme.success
                            iconName: fileCard.marked ? "trash-2" : "check"
                            text: fileCard.marked ? qsTr("Goes to Trash") : qsTr("Kept")
                        }
                    }

                    ColumnLayout {
                        Layout.fillWidth: true
                        spacing: 3
                        RowLayout {
                            spacing: 6
                            Layout.fillWidth: true
                            Text {
                                text: fileCard.modelData.name
                                font.family: Theme.font; font.pixelSize: Theme.textBase; font.weight: Font.DemiBold
                                color: Theme.text
                                elide: Text.ElideMiddle
                                Layout.fillWidth: true
                            }
                            Badge { visible: fileCard.modelData.isOldest; text: qsTr("Oldest"); tone: Theme.textMuted }
                            Badge { visible: fileCard.modelData.isNewest; text: qsTr("Newest"); tone: Theme.textMuted }
                        }
                        RowLayout {
                            spacing: 6
                            Layout.fillWidth: true
                            Icon { name: "folder"; size: 14; color: Theme.textSubtle }
                            Text {
                                text: backend.prettyPath(fileCard.modelData.folder)
                                font.family: Theme.font; font.pixelSize: Theme.textSm
                                color: Theme.textMuted
                                elide: Text.ElideMiddle
                                Layout.fillWidth: true
                            }
                        }
                        RowLayout {
                            spacing: 6
                            Layout.fillWidth: true
                            Icon { name: "clock"; size: 14; color: Theme.textSubtle }
                            Text {
                                text: fileCard.modelData.modified
                                font.family: Theme.font; font.pixelSize: Theme.textSm
                                color: Theme.textMuted
                                Layout.fillWidth: true
                            }
                            Text {
                                text: backend.formatSize(fileCard.modelData.size)
                                font.family: Theme.font; font.pixelSize: Theme.textSm; font.weight: Font.Medium
                                color: Theme.textMuted
                            }
                        }
                    }
                    AppButton {
                        Layout.fillWidth: true
                        variant: "secondary"
                        text: qsTr("Keep only this one")
                        iconName: "circle-check"
                        onClicked: backend.keepOnly(fileCard.modelData.path)
                    }
                }
            }
        }
    }
}
