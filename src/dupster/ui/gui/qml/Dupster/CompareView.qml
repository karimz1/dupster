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
                    text: qsTr("Group %1 of %2  ·  %Ln identical copies  ·  %3 each", "", view.info.count || 0)
                          .arg((view.info.row || 0) + 1).arg(backend.visibleGroupCount)
                          .arg(backend.formatSize(view.info.size || 0))
                    Layout.fillWidth: true
                    elide: Text.ElideRight
                    font.family: Theme.font; font.pixelSize: Theme.textMd
                    color: Theme.textMuted
                }
            }
            Rectangle {
                id: fp
                objectName: "fingerprint"
                readonly property string digest: view.info.digest || ""
                implicitWidth: fpRow.implicitWidth + 20
                implicitHeight: 46
                radius: 12
                color: Theme.successSoft
                ToolTip.visible: fpHover.hovered
                ToolTip.delay: 400
                ToolTip.text: qsTr("Dupster computed a SHA-256 fingerprint of every copy. The same fingerprint means the content is identical, byte for byte.\n\n%1").arg(digest)
                HoverHandler { id: fpHover }
                RowLayout {
                    id: fpRow
                    anchors.verticalCenter: parent.verticalCenter
                    anchors.left: parent.left
                    anchors.leftMargin: 12
                    spacing: 10
                    Icon { name: "shield-check"; size: 18; color: Theme.success }
                    ColumnLayout {
                        spacing: 0
                        RowLayout {
                            spacing: 6
                            Text {
                                text: qsTr("Digital fingerprint (SHA-256)")
                                font.family: Theme.font; font.pixelSize: Theme.textSm; font.weight: Font.DemiBold
                                color: Theme.text
                            }
                            Text {
                                objectName: "fingerprintShort"
                                text: fp.digest.substring(0, 8) + "…" + fp.digest.slice(-6)
                                font.family: "monospace"; font.pixelSize: Theme.textSm
                                color: Theme.success
                            }
                        }
                        Text {
                            text: qsTr("Same fingerprint = identical content")
                            font.family: Theme.font; font.pixelSize: Theme.textXs
                            color: Theme.textMuted
                        }
                    }
                    IconButton {
                        objectName: "copyFingerprintButton"
                        iconName: "copy"
                        iconSize: 15
                        implicitWidth: 30; implicitHeight: 30
                        tip: qsTr("Copy the full fingerprint")
                        onClicked: backend.copyText(fp.digest)
                    }
                }
            }
            IconButton {
                iconName: "chevron-right"
                tip: qsTr("Next group")
                enabled: (view.info.row || 0) < backend.visibleGroupCount - 1
                opacity: enabled ? 1 : 0.4
                onClicked: backend.stepGroup(1)
            }
            IconButton {
                iconName: view.info.ignored ? "eye-off" : "eye"
                tip: view.info.ignored ? qsTranslate("ListResults", "Include group again")
                                       : qsTranslate("ListResults", "Ignore group")
                Accessible.name: tip
                focusPolicy: Qt.StrongFocus
                active: !!view.info.ignored
                enabled: !backend.removing
                onClicked: backend.toggleGroupIgnored(view.info.index)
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
            readonly property int perPage: Math.max(1, Math.min(view.files.length, 3, Math.floor((width + spacing) / (240 + spacing))))
            ScrollBar.horizontal: AppScrollBar {}

            delegate: Rectangle {
                id: fileCard
                required property var modelData
                readonly property bool marked: modelData.marked
                readonly property bool selected: backend.currentPath === modelData.path
                width: (cards.width - cards.spacing * (cards.perPage - 1)) / cards.perPage
                readonly property bool hasPreview: modelData.previewKind !== ""
                // Without a preview the card only needs room for its details.
                height: hasPreview ? cards.height - 4 : Math.min(cards.height - 4, cardBody.implicitHeight + 24)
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
                    id: cardBody
                    anchors.fill: parent
                    anchors.margins: 12
                    spacing: 10

                    Segmented {
                        Layout.fillWidth: true
                        compact: true
                        enabled: fileCard.modelData.canMark
                        value: fileCard.marked ? "trash" : "keep"
                        model: [
                            { value: "keep", label: qsTr("Keep"), icon: "check" },
                            { value: "trash", label: qsTr("Move to %1").arg(backend.trashName), icon: "trash-2" }
                        ]
                        onActivated: (v) => { if ((v === "trash") !== fileCard.marked) backend.toggleMark(fileCard.modelData.path) }
                    }

                    // Preview: a picture, the start of a text file, or nothing at all.
                    Rectangle {
                        objectName: "comparePreview"
                        visible: fileCard.modelData.previewKind !== ""
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        radius: 12
                        color: Theme.surfaceSunken
                        TextPreview {
                            visible: fileCard.modelData.previewKind === "text"
                            anchors.fill: parent
                            anchors.margins: 8
                            path: fileCard.modelData.previewKind === "text" ? fileCard.modelData.path : ""
                            opacity: fileCard.marked ? 0.6 : 1
                        }
                        Thumb {
                            visible: fileCard.modelData.previewKind === "image"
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
                            visible: fileCard.modelData.previewKind === "image"
                            anchors.left: parent.left
                            anchors.bottom: parent.bottom
                            anchors.margins: 12
                            solid: true
                            tone: fileCard.marked ? Theme.danger : Theme.success
                            iconName: fileCard.marked ? "trash-2" : "check"
                            text: fileCard.marked ? qsTr("Goes to %1").arg(backend.trashName) : qsTr("Kept")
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
                            Badge {
                                visible: fileCard.modelData.previewKind !== "image"
                                solid: true
                                tone: fileCard.marked ? Theme.danger : Theme.success
                                iconName: fileCard.marked ? "trash-2" : "check"
                                text: fileCard.marked ? qsTr("Goes to %1").arg(backend.trashName) : qsTr("Kept")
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
                        enabled: fileCard.modelData.canMark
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
