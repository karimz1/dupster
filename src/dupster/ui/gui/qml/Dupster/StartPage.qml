import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Dialogs
import QtQuick.Layouts
import QtQuick.Shapes

Item {
    id: page
    readonly property bool hasFolder: backend.folder !== ""
    readonly property bool narrow: width < 960

    FolderDialog {
        id: folderDialog
        title: qsTr("Choose a folder to scan")
        onAccepted: backend.chooseFolder(selectedFolder.toString())
    }

    // Scrolls when the window is too short; the layout reflows when it is narrow.
    Flickable {
        id: scroller
        objectName: "startScroller"
        anchors.fill: parent
        contentWidth: width
        contentHeight: Math.max(height, column.implicitHeight + 56)
        boundsBehavior: Flickable.StopAtBounds
        clip: true
        ScrollBar.vertical: ScrollBar { policy: ScrollBar.AsNeeded }

    ColumnLayout {
        id: column
        width: Math.min(1120, page.width - (page.narrow ? 32 : 96))
        x: (page.width - width) / 2
        y: Math.max(page.narrow ? 16 : 28, (scroller.height - implicitHeight) / 2 - 10)
        spacing: 0

        Text {
            objectName: "startTitle"
            text: qsTr("Find duplicate files, free up space")
            font.family: Theme.font; font.pixelSize: page.narrow ? Theme.text2xl : Theme.text3xl; font.weight: Font.Bold
            font.letterSpacing: -0.6
            color: Theme.text
            wrapMode: Text.WordWrap
            horizontalAlignment: Text.AlignHCenter
            Layout.fillWidth: true
        }
        Text {
            text: qsTr("Pick a folder. Dupster finds identical copies, shows you every one, and only moves the copies you choose to the %1.").arg(backend.trashName)
            font.family: Theme.font; font.pixelSize: Theme.textLg
            color: Theme.textMuted
            horizontalAlignment: Text.AlignHCenter
            wrapMode: Text.WordWrap
            Layout.alignment: Qt.AlignHCenter
            Layout.fillWidth: true
            Layout.maximumWidth: 640
            Layout.topMargin: 10
        }

        // ---------------------------------------------------------- drop zone
        Card {
            id: drop
            Layout.fillWidth: true
            Layout.topMargin: 26
            Layout.preferredHeight: Math.max(200, emptyState.implicitHeight + 44)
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
                id: emptyState
                anchors.centerIn: parent
                spacing: 0
                visible: !page.hasFolder
                Rectangle {
                    Layout.alignment: Qt.AlignHCenter
                    width: 60; height: 60; radius: 19
                    gradient: Gradient {
                        orientation: Gradient.Horizontal
                        GradientStop { position: 0; color: "#38BDF8" }
                        GradientStop { position: 1; color: "#34D399" }
                    }
                    Icon { anchors.centerIn: parent; name: "folder-search"; size: 28; color: "#06202B" }
                }
                Text {
                    text: qsTr("Drop a folder here")
                    font.family: Theme.font; font.pixelSize: Theme.textXl; font.weight: Font.DemiBold
                    color: Theme.text
                    Layout.alignment: Qt.AlignHCenter
                    Layout.topMargin: 12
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
                anchors.margins: page.narrow ? 26 : 44
                spacing: page.narrow ? 14 : 22
                visible: page.hasFolder
                Rectangle {
                    visible: !page.narrow || page.width > 640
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
        GridLayout {
            Layout.fillWidth: true
            Layout.topMargin: 20
            columns: page.narrow ? 1 : 2
            columnSpacing: 20
            rowSpacing: 16

            Card {
                Layout.fillWidth: true
                Layout.preferredWidth: 11
                Layout.preferredHeight: 316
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
                    RowLayout {
                        Layout.fillWidth: true
                        Layout.topMargin: 6
                        Text {
                            text: qsTr("Recent")
                            font.family: Theme.font; font.pixelSize: Theme.textBase; font.weight: Font.DemiBold
                            color: Theme.text
                            Layout.fillWidth: true
                        }
                        AppButton {
                            objectName: "clearRecentButton"
                            visible: backend.recentFolders.length > 0
                            variant: "ghost"
                            implicitHeight: 28
                            leftPadding: 8; rightPadding: 8
                            font.pixelSize: Theme.textSm
                            text: qsTr("Clear")
                            onClicked: backend.clearRecent()
                        }
                    }
                    Text {
                        visible: backend.recentFolders.length === 0
                        text: qsTr("Folders you scan will show up here.")
                        font.family: Theme.font; font.pixelSize: Theme.textMd
                        color: Theme.textSubtle
                    }
                    ListView {
                        id: recentList
                        objectName: "recentList"
                        visible: count > 0
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        Layout.minimumHeight: 72
                        clip: true
                        spacing: 2
                        boundsBehavior: Flickable.StopAtBounds
                        model: backend.recentFolders
                        ScrollBar.vertical: ScrollBar {
                            objectName: "recentScrollBar"
                            policy: recentList.contentHeight > recentList.height + 1
                                    ? ScrollBar.AlwaysOn : ScrollBar.AsNeeded
                        }
                        delegate: Rectangle {
                            id: recentRow
                            required property var modelData
                            objectName: "recentRow"
                            property string path: modelData.path
                            readonly property bool hovered: rowHover.hovered
                            width: recentList.width - 10
                            height: 34
                            radius: 10
                            opacity: modelData.exists ? 1 : 0.55
                            color: hovered && modelData.exists ? Theme.surfaceHover : "transparent"
                            HoverHandler { id: rowHover }
                            RowLayout {
                                anchors.fill: parent
                                anchors.leftMargin: 8
                                anchors.rightMargin: 4
                                spacing: 10
                                Icon { name: recentRow.modelData.exists ? "history" : "triangle-alert"; size: 17; color: Theme.textSubtle }
                                Text {
                                    text: recentRow.modelData.name
                                    font.family: Theme.font; font.pixelSize: Theme.textBase; font.weight: Font.Medium
                                    color: Theme.text
                                    elide: Text.ElideRight
                                    Layout.maximumWidth: recentList.width * 0.4
                                }
                                Text {
                                    text: recentRow.modelData.exists ? recentRow.modelData.display : qsTr("Folder not found")
                                    font.family: Theme.font; font.pixelSize: Theme.textMd
                                    color: Theme.textSubtle
                                    elide: Text.ElideMiddle
                                    Layout.fillWidth: true
                                }
                                Text {
                                    visible: !recentRow.hovered && recentRow.modelData.exists
                                    text: recentRow.modelData.when
                                    font.family: Theme.font; font.pixelSize: Theme.textSm
                                    color: Theme.textSubtle
                                }
                                IconButton {
                                    objectName: "removeRecentButton"
                                    property string path: recentRow.path
                                    visible: recentRow.hovered || !recentRow.modelData.exists
                                    iconName: "x"
                                    iconSize: 14
                                    implicitWidth: 28; implicitHeight: 28
                                    tip: qsTr("Remove from the list")
                                    onClicked: backend.removeRecent(recentRow.modelData.path)
                                }
                            }
                            MouseArea {
                                id: recentMa
                                anchors.fill: parent
                                anchors.rightMargin: 36
                                enabled: recentRow.modelData.exists
                                cursorShape: Qt.PointingHandCursor
                                onClicked: backend.chooseFolder(recentRow.modelData.path)
                            }
                        }
                    }
                }
            }

            Card {
                Layout.fillWidth: true
                Layout.preferredWidth: 9
                Layout.preferredHeight: page.narrow ? implicitOptions.implicitHeight + 44 : 316
                shadowStrength: 0.5
                ColumnLayout {
                    id: implicitOptions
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
            Layout.preferredHeight: Math.max(80, footerRow.implicitHeight + 28)
            shadowStrength: 0.5
            RowLayout {
                id: footerRow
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
                        wrapMode: Text.WordWrap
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
}
