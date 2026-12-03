import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Dialogs
import QtQuick.Layouts
import QtQuick.Shapes

Item {
    id: page
    readonly property bool hasFolder: backend.folder !== ""

    FolderDialog {
        id: folderDialog
        title: qsTr("Choose a folder to scan")
        onAccepted: backend.chooseFolder(selectedFolder.toString())
    }

    ColumnLayout {
        id: column
        width: Math.min(1120, page.width - 96)
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.top: parent.top
        anchors.topMargin: Math.max(28, (page.height - implicitHeight) / 2 - 10)
        spacing: 0

        Text {
            text: qsTr("Find duplicate files, free up space")
            font.family: Theme.font; font.pixelSize: Theme.text3xl; font.weight: Font.Bold
            font.letterSpacing: -0.6
            color: Theme.text
            Layout.alignment: Qt.AlignHCenter
        }
        Text {
            text: qsTr("Pick a folder. Dupster finds identical copies, shows you every one, and only moves the copies you choose to the %1.").arg(backend.trashName)
            font.family: Theme.font; font.pixelSize: Theme.textLg
            color: Theme.textMuted
            horizontalAlignment: Text.AlignHCenter
            wrapMode: Text.WordWrap
            Layout.alignment: Qt.AlignHCenter
            Layout.maximumWidth: 640
            Layout.topMargin: 10
        }

        // ---------------------------------------------------------- drop zone
        Card {
            id: drop
            Layout.fillWidth: true
            Layout.topMargin: 26
            Layout.preferredHeight: 200
            elevated: true
            shadowStrength: 0.6
            color: dropArea.containsDrag ? Theme.accentSoft : Theme.surface
            border.color: "transparent"
            radius: Theme.radiusXl

            Shape {
                anchors.fill: parent
                anchors.margins: 10
                layer.enabled: true
                layer.samples: 4
                ShapePath {
                    strokeColor: dropArea.containsDrag ? Theme.accent : Theme.borderStrong
                    strokeWidth: 1.6
                    strokeStyle: ShapePath.DashLine
                    dashPattern: [5, 4]
                    fillColor: "transparent"
                    PathRectangle {
                        x: 1; y: 1
                        width: drop.width - 22; height: drop.height - 22
                        radius: Theme.radiusLg
                    }
                }
            }

            DropArea {
                id: dropArea
                anchors.fill: parent
                keys: ["text/uri-list"]
                onDropped: (drop) => {
                    if (drop.hasUrls && drop.urls.length > 0) {
                        backend.chooseFolder(drop.urls[0].toString())
                        drop.acceptProposedAction()
                    }
                }
            }

            // Empty state
            ColumnLayout {
                anchors.centerIn: parent
                spacing: 0
                visible: !page.hasFolder
                Rectangle {
                    Layout.alignment: Qt.AlignHCenter
                    width: 68; height: 68; radius: 22
                    gradient: Gradient {
                        orientation: Gradient.Horizontal
                        GradientStop { position: 0; color: "#38BDF8" }
                        GradientStop { position: 1; color: "#34D399" }
                    }
                    Icon { anchors.centerIn: parent; name: "folder-search"; size: 32; color: "#06202B" }
                }
                Text {
                    text: qsTr("Drop a folder here")
                    font.family: Theme.font; font.pixelSize: Theme.textXl; font.weight: Font.DemiBold
                    color: Theme.text
                    Layout.alignment: Qt.AlignHCenter
                    Layout.topMargin: 16
                }
                Text {
                    text: qsTr("or pick one from your computer")
                    font.family: Theme.font; font.pixelSize: Theme.textBase
                    color: Theme.textMuted
                    Layout.alignment: Qt.AlignHCenter
                    Layout.topMargin: 4
                }
                AppButton {
                    text: qsTr("Choose folder…")
                    iconName: "folder-open"
                    Layout.alignment: Qt.AlignHCenter
                    Layout.topMargin: 16
                    onClicked: folderDialog.open()
                }
            }

            // Folder chosen
            RowLayout {
                anchors.fill: parent
                anchors.margins: 44
                spacing: 22
                visible: page.hasFolder
                Rectangle {
                    width: 84; height: 84; radius: 24
                    gradient: Gradient {
                        orientation: Gradient.Horizontal
                        GradientStop { position: 0; color: "#38BDF8" }
                        GradientStop { position: 1; color: "#34D399" }
                    }
                    Icon { anchors.centerIn: parent; name: "folder"; size: 40; color: "#06202B" }
                }
                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: 4
                    Text {
                        text: qsTr("Ready to scan")
                        font.family: Theme.font; font.pixelSize: Theme.textSm; font.weight: Font.DemiBold
                        font.capitalization: Font.AllUppercase
                        font.letterSpacing: 0.8
                        color: Theme.accent
                    }
                    Text {
                        text: backend.folderName
                        font.family: Theme.font; font.pixelSize: Theme.text2xl; font.weight: Font.Bold
                        color: Theme.text
                        elide: Text.ElideRight
                        Layout.fillWidth: true
                    }
                    Text {
                        text: backend.folderDisplay
                        font.family: Theme.font; font.pixelSize: Theme.textBase
                        color: Theme.textMuted
                        elide: Text.ElideMiddle
                        Layout.fillWidth: true
                    }
                }
                AppButton {
                    variant: "secondary"
                    text: qsTr("Change folder")
                    iconName: "folder-open"
                    onClicked: folderDialog.open()
                }
            }
        }

        // ---------------------------------------------------- places + options
        RowLayout {
            Layout.fillWidth: true
            Layout.topMargin: 20
            spacing: 20

            Card {
                Layout.fillWidth: true
                Layout.preferredWidth: 1
                Layout.preferredHeight: 300
                shadowStrength: 0.5
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 22
                    spacing: 12
                    Text {
                        text: qsTr("Popular places")
                        font.family: Theme.font; font.pixelSize: Theme.textBase; font.weight: Font.DemiBold
                        color: Theme.text
                    }
                    Flow {
                        Layout.fillWidth: true
                        spacing: 8
                        Repeater {
                            model: backend.quickPlaces
                            delegate: Chip {
                                required property var modelData
                                label: modelData.name
                                iconName: modelData.icon
                                selected: backend.folder === modelData.path
                                onClicked: backend.chooseFolder(modelData.path)
                            }
                        }
                    }
                    Text {
                        text: qsTr("Recent")
                        font.family: Theme.font; font.pixelSize: Theme.textBase; font.weight: Font.DemiBold
                        color: Theme.text
                        Layout.topMargin: 6
                    }
                    Text {
                        visible: backend.recentFolders.length === 0
                        text: qsTr("Folders you scan will show up here.")
                        font.family: Theme.font; font.pixelSize: Theme.textMd
                        color: Theme.textSubtle
                    }
                    Repeater {
                        model: backend.recentFolders.slice(0, 3)
                        delegate: Rectangle {
                            required property var modelData
                            Layout.fillWidth: true
                            implicitHeight: 36
                            radius: 10
                            color: recentMa.containsMouse ? Theme.surfaceHover : "transparent"
                            RowLayout {
                                anchors.fill: parent
                                anchors.leftMargin: 8
                                anchors.rightMargin: 8
                                spacing: 10
                                Icon { name: "history"; size: 17; color: Theme.textSubtle }
                                Text {
                                    text: modelData.name
                                    font.family: Theme.font; font.pixelSize: Theme.textBase; font.weight: Font.Medium
                                    color: Theme.text
                                }
                                Text {
                                    text: modelData.display
                                    font.family: Theme.font; font.pixelSize: Theme.textMd
                                    color: Theme.textSubtle
                                    elide: Text.ElideMiddle
                                    Layout.fillWidth: true
                                }
                                Icon { name: "chevron-right"; size: 16; color: Theme.textSubtle }
                            }
                            MouseArea {
                                id: recentMa
                                anchors.fill: parent
                                hoverEnabled: true
                                cursorShape: Qt.PointingHandCursor
                                onClicked: backend.chooseFolder(modelData.path)
                            }
                        }
                    }
                    Item { Layout.fillHeight: true }
                }
            }

            Card {
                Layout.fillWidth: true
                Layout.preferredWidth: 1
                Layout.preferredHeight: 300
                shadowStrength: 0.5
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 22
                    spacing: 12
                    Text {
                        text: qsTr("What should Dupster look for?")
                        font.family: Theme.font; font.pixelSize: Theme.textBase; font.weight: Font.DemiBold
                        color: Theme.text
                    }
                    RowLayout {
                        Layout.fillWidth: true
                        spacing: 8
                        Repeater {
                            model: [
                                { value: "all", label: qsTr("Everything"), icon: "files", kind: "other" },
                                { value: "image", label: qsTr("Photos"), icon: "image", kind: "image" },
                                { value: "video", label: qsTr("Videos"), icon: "film", kind: "video" },
                                { value: "audio", label: qsTr("Music"), icon: "music", kind: "audio" },
                                { value: "document", label: qsTr("Documents"), icon: "file-text", kind: "document" }
                            ]
                            delegate: Rectangle {
                                id: tile
                                required property var modelData
                                readonly property bool selected: backend.scanKind === modelData.value
                                Layout.fillWidth: true
                                implicitHeight: 76
                                radius: 14
                                color: selected ? Theme.accentSoft : (tileMa.containsMouse ? Theme.surfaceHover : Theme.surfaceAlt)
                                border.width: selected ? 2 : 1
                                border.color: selected ? Theme.accent : Theme.border
                                Behavior on color { ColorAnimation { duration: Theme.fast } }
                                ColumnLayout {
                                    anchors.centerIn: parent
                                    spacing: 7
                                    Icon {
                                        Layout.alignment: Qt.AlignHCenter
                                        name: tile.modelData.icon
                                        size: 22
                                        color: tile.selected ? Theme.accent : Theme.kindColor(tile.modelData.kind)
                                    }
                                    Text {
                                        Layout.alignment: Qt.AlignHCenter
                                        text: tile.modelData.label
                                        font.family: Theme.font; font.pixelSize: Theme.textMd
                                        font.weight: tile.selected ? Font.DemiBold : Font.Medium
                                        color: Theme.text
                                    }
                                }
                                MouseArea {
                                    id: tileMa
                                    anchors.fill: parent
                                    hoverEnabled: true
                                    cursorShape: Qt.PointingHandCursor
                                    onClicked: backend.setScanKind(tile.modelData.value)
                                }
                            }
                        }
                    }
                    Text {
                        text: qsTr("Skip files smaller than")
                        font.family: Theme.font; font.pixelSize: Theme.textBase; font.weight: Font.DemiBold
                        color: Theme.text
                        Layout.topMargin: 6
                    }
                    Segmented {
                        compact: true
                        value: String(backend.minSizeIndex)
                        model: [
                            { value: "0", label: qsTr("Any size") },
                            { value: "1", label: "100 KB" },
                            { value: "2", label: "1 MB" },
                            { value: "3", label: "10 MB" }
                        ]
                        onActivated: (v) => backend.setMinSizeIndex(parseInt(v))
                    }
                    RowLayout {
                        Layout.topMargin: 6
                        spacing: 10
                        CheckDot {
                            checked: backend.skipHidden
                            tone: Theme.accent
                            onToggled: backend.setSkipHidden(!backend.skipHidden)
                        }
                        Text {
                            text: qsTr("Skip hidden files and app data")
                            font.family: Theme.font; font.pixelSize: Theme.textBase; font.weight: Font.Medium
                            color: Theme.text
                        }
                        Badge { text: qsTr("Recommended"); tone: Theme.success }
                    }
                    Item { Layout.fillHeight: true }
                }
            }
        }

        // ------------------------------------------------------------ footer
        Card {
            Layout.fillWidth: true
            Layout.topMargin: 20
            Layout.preferredHeight: 80
            shadowStrength: 0.5
            RowLayout {
                anchors.fill: parent
                anchors.leftMargin: 22
                anchors.rightMargin: 16
                spacing: 14
                Rectangle {
                    width: 40; height: 40; radius: 12
                    color: Theme.successSoft
                    Icon { anchors.centerIn: parent; name: "shield-check"; size: 20; color: Theme.success }
                }
                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: 2
                    Text {
                        text: qsTr("Safe by design")
                        font.family: Theme.font; font.pixelSize: Theme.textBase; font.weight: Font.DemiBold
                        color: Theme.text
                    }
                    Text {
                        text: qsTr("Scanning only reads your files. Nothing changes until you confirm, and removed copies go to the %1.").arg(backend.trashName)
                        font.family: Theme.font; font.pixelSize: Theme.textMd
                        color: Theme.textMuted
                        elide: Text.ElideRight
                        Layout.fillWidth: true
                    }
                }
                AppButton {
                    objectName: "startScanButton"
                    large: true
                    text: qsTr("Start scan")
                    trailingIcon: "chevron-right"
                    enabled: page.hasFolder
                    onClicked: backend.startScan()
                }
            }
        }
    }
}
