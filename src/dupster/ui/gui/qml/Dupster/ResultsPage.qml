import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts

Item {
    id: page
    signal confirmRequested()

    readonly property var ruleItems: [
        { value: "oldest", label: qsTr("Keep the oldest copy"), hint: qsTr("Usually the original"), icon: "history" },
        { value: "newest", label: qsTr("Keep the newest copy"), hint: qsTr("The most recently changed file"), icon: "clock" },
        { value: "shortest_path", label: qsTr("Keep the shortest path"), hint: qsTr("Prefers files that are not buried in subfolders"), icon: "folder" },
        { separator: true, value: "-" },
        { value: "none", label: qsTr("Clear selection"), hint: qsTr("Keep everything, then pick by hand"), icon: "rotate-ccw" }
    ]
    function ruleLabel(rule) {
        switch (rule) {
        case "oldest": return qsTr("Keep oldest")
        case "newest": return qsTr("Keep newest")
        case "shortest_path": return qsTr("Keep shortest path")
        case "none": return qsTr("Nothing selected")
        default: return qsTr("Custom selection")
        }
    }
    function kindLabel(kind) {
        switch (kind) {
        case "image": return qsTr("Photos")
        case "video": return qsTr("Videos")
        case "audio": return qsTr("Music")
        case "document": return qsTr("Documents")
        }
        return qsTr("All file types")
    }
    function kindIcon(kind) {
        switch (kind) {
        case "image": return "image"
        case "video": return "film"
        case "audio": return "music"
        case "document": return "file-text"
        }
        return "files"
    }
    function sizeLabel(index) {
        var sizes = ["", "100 KB", "1 MB", "10 MB"]
        return index > 0 ? qsTr("Files from %1").arg(sizes[index]) : qsTr("Files of any size")
    }
    function applyFilters(kind, minSizeIndex, skipHidden) {
        if (backend.selectionEdited)
            rescanConfirm.ask(function() { backend.rescanWith(kind, minSizeIndex, skipHidden) })
        else
            backend.rescanWith(kind, minSizeIndex, skipHidden)
    }
    ScanOptionsDialog {
        id: filtersDialog
        objectName: "scanOptionsDialog"
        onApplyRequested: (kind, minSizeIndex, skipHidden) => page.applyFilters(kind, minSizeIndex, skipHidden)
    }
    RescanDialog { id: rescanConfirm; objectName: "resultsRescanConfirm" }

    readonly property var sortItems: [
        { value: "size", label: qsTr("Most space first"), icon: "hard-drive" },
        { value: "count", label: qsTr("Most copies first"), icon: "layers" },
        { value: "name", label: qsTr("Name A–Z"), icon: "list" }
    ]
    function sortLabel(v) {
        for (var i = 0; i < sortItems.length; ++i) if (sortItems[i].value === v) return sortItems[i].label
        return ""
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.leftMargin: 28
        anchors.rightMargin: 28
        anchors.topMargin: 20
        anchors.bottomMargin: 20
        spacing: 14

        // ------------------------------------------------------------ header
        RowLayout {
            Layout.fillWidth: true
            spacing: 16
            ColumnLayout {
                spacing: 3
                Layout.fillWidth: true
                Text {
                    objectName: "resultsTitle"
                    Layout.fillWidth: true
                    wrapMode: Text.WordWrap
                    text: backend.groupCount > 0
                          ? qsTr("We found %Ln file(s) with duplicates", "", backend.groupCount)
                          : qsTr("No duplicates found")
                    font.family: Theme.font; font.pixelSize: Theme.text2xl; font.weight: Font.Bold
                    font.letterSpacing: -0.4
                    color: Theme.text
                }
                Text {
                    text: qsTr("In %1  ·  %Ln file(s) checked in %2", "", backend.filesScanned).arg(backend.appliedSetup.folderDisplay || backend.folderDisplay).arg(backend.scanDurationText)
                    font.family: Theme.font; font.pixelSize: Theme.textBase
                    color: Theme.textMuted
                    elide: Text.ElideMiddle
                    Layout.fillWidth: true
                }
            }
            AppButton {
                variant: "secondary"
                objectName: "scanAgainButton"
                text: qsTr("Scan again")
                iconName: "rotate-ccw"
                onClicked: backend.selectionEdited ? rescanConfirm.ask(function() { backend.startScan() }) : backend.startScan()
            }
            AppButton {
                variant: "secondary"
                text: qsTr("Start a new search")
                iconName: "folder-search"
                onClicked: backend.newScan()
            }
        }

        // ------------------------------------------- filters of this scan
        Flow {
            id: filterSummary
            objectName: "filterSummary"
            Layout.fillWidth: true
            spacing: 8
            Accessible.role: Accessible.Grouping
            Accessible.name: qsTr("Filters of this scan")
            Text {
                height: 34
                verticalAlignment: Text.AlignVCenter
                text: qsTr("Scanned with")
                font.family: Theme.font; font.pixelSize: Theme.textMd
                color: Theme.textMuted
            }
            Chip {
                objectName: "filterChip_folder"
                iconName: "folder"
                label: backend.appliedSetup.folderName || ""
                Accessible.name: qsTr("Folder: %1").arg(backend.appliedSetup.folderDisplay || "")
                onClicked: backend.goToStep("start")
            }
            Chip {
                objectName: "filterChip_kind"
                iconName: page.kindIcon(backend.appliedSetup.kind)
                label: page.kindLabel(backend.appliedSetup.kind)
                onClicked: filtersDialog.open()
            }
            Chip {
                objectName: "filterChip_size"
                iconName: "hard-drive"
                label: page.sizeLabel(backend.appliedSetup.minSizeIndex || 0)
                onClicked: filtersDialog.open()
            }
            Chip {
                objectName: "filterChip_hidden"
                iconName: backend.appliedSetup.skipHidden ? "eye-off" : "eye"
                label: backend.appliedSetup.skipHidden ? qsTr("Hidden files skipped") : qsTr("Hidden files included")
                onClicked: filtersDialog.open()
            }
            AppButton {
                objectName: "changeFiltersButton"
                variant: "soft"
                implicitHeight: 34
                iconName: "sliders-horizontal"
                text: qsTr("Change filters")
                onClicked: filtersDialog.open()
            }
        }

        // ------------------------------------------------------------- stats
        RowLayout {
            Layout.fillWidth: true
            spacing: 16
            StatCard {
                Layout.fillWidth: true
                Layout.preferredWidth: 1
                label: qsTr("Files with copies")
                value: backend.formatCount(backend.groupCount)
                caption: qsTr("groups of identical files")
                iconName: "layers"
                tone: Theme.kindColor("image")
            }
            StatCard {
                Layout.fillWidth: true
                Layout.preferredWidth: 1
                label: qsTr("Extra copies")
                value: backend.formatCount(backend.duplicateFileCount)
                caption: qsTr("you could remove")
                iconName: "copy"
                tone: Theme.kindColor("document")
            }
            StatCard {
                Layout.fillWidth: true
                Layout.preferredWidth: 1
                label: qsTr("Space you can free")
                value: backend.formatSize(backend.reclaimableBytes)
                caption: qsTr("one copy of each kept · freed once the %1 is emptied").arg(backend.trashName)
                iconName: "hard-drive"
                tone: Theme.success
            }
            StatCard {
                Layout.fillWidth: true
                Layout.preferredWidth: 1
                highlight: true
                label: qsTr("Selected for the %1").arg(backend.trashName)
                value: backend.formatSize(backend.markedBytes)
                caption: qsTr("%Ln file(s)", "", backend.markedCount)
                iconName: "trash-2"
                tone: Theme.accent
            }
        }

        // ----------------------------------------------------------- toolbar
        RowLayout {
            Layout.fillWidth: true
            spacing: 10
            Flow {
                Layout.fillWidth: true
                spacing: 8
                SearchBox {
                    id: search
                    objectName: "searchBox"
                    width: 230
                    placeholderText: qsTr("Search names and folders")
                    Component.onCompleted: text = backend.filterText
                    onTextEdited: backend.setFilterText(text)
                    onTextChanged: if (text === "" && backend.filterText !== "") backend.setFilterText("")
                    // Follow outside changes (e.g. a new scan) without a binding loop while typing.
                    Connections {
                        target: backend
                        function onViewChanged() {
                            if (search.text !== backend.filterText) search.text = backend.filterText
                        }
                    }
                }
                Repeater {
                    model: [
                        { value: "all", label: qsTr("All"), icon: "" },
                        { value: "image", label: qsTr("Photos"), icon: "image" },
                        { value: "video", label: qsTr("Videos"), icon: "film" },
                        { value: "audio", label: qsTr("Music"), icon: "music" },
                        { value: "document", label: qsTr("Docs"), icon: "file-text" },
                        { value: "archive", label: qsTr("Archives"), icon: "archive" },
                        { value: "other", label: qsTr("Other"), icon: "file" }
                    ]
                    delegate: Chip {
                        required property var modelData
                        objectName: "filter_" + modelData.value
                        visible: modelData.value === "all" || backend.filterKind === modelData.value
                                 || (backend.kindCounts[modelData.value] || 0) > 0
                        label: modelData.label
                        iconName: modelData.icon
                        iconColor: Theme.kindColor(modelData.value)
                        count: backend.kindCounts[modelData.value] || 0
                        selected: backend.filterKind === modelData.value
                        onClicked: backend.setFilterKind(modelData.value)
                    }
                }
                ExtensionFilter { }
            }
            AppButton {
                id: sortButton
                Layout.alignment: Qt.AlignTop
                variant: "ghost"
                text: page.sortLabel(backend.sortMode)
                iconName: "list"
                trailingIcon: "chevron-down"
                onClicked: sortMenu.open()
                AppMenu {
                    id: sortMenu
                    y: parent.height + 6
                    x: parent.width - width
                    width: 240
                    items: page.sortItems
                    current: backend.sortMode
                    onPicked: (v) => backend.setSortMode(v)
                }
            }
            Segmented {
                objectName: "viewMode"
                Layout.alignment: Qt.AlignTop
                value: backend.viewMode
                model: [
                    { value: "list", label: qsTr("List"), icon: "list" },
                    { value: "grid", label: qsTr("Grid"), icon: "layout-grid" },
                    { value: "compare", label: qsTr("Compare"), icon: "columns-2" }
                ]
                onActivated: (v) => backend.setViewMode(v)
            }
        }

        // -------------------------------------------------------------- body
        RowLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 16

            Card {
                Layout.fillWidth: true
                Layout.fillHeight: true
                shadowStrength: 0.5
                clip: false

                Item {
                    anchors.fill: parent
                    anchors.margins: 1
                    clip: true

                    ListResults {
                        anchors.fill: parent
                        visible: backend.viewMode === "list"
                        opacity: visible ? 1 : 0
                        Behavior on opacity { NumberAnimation { duration: Theme.normal } }
                    }
                    GridResults {
                        anchors.fill: parent
                        visible: backend.viewMode === "grid"
                        opacity: visible ? 1 : 0
                        Behavior on opacity { NumberAnimation { duration: Theme.normal } }
                    }
                    CompareView {
                        anchors.fill: parent
                        visible: backend.viewMode === "compare"
                        opacity: visible ? 1 : 0
                        Behavior on opacity { NumberAnimation { duration: Theme.normal } }
                    }

                    // Empty state for filters
                    ColumnLayout {
                        anchors.centerIn: parent
                        visible: backend.visibleGroupCount === 0
                        spacing: 8
                        Icon { Layout.alignment: Qt.AlignHCenter; name: backend.groupCount === 0 ? "circle-check-big" : "search"; size: 40; color: backend.groupCount === 0 ? Theme.success : Theme.textSubtle }
                        Text {
                            Layout.alignment: Qt.AlignHCenter
                            text: backend.groupCount === 0 ? qsTr("Everything is unique here. Nice and tidy!") : qsTr("Nothing matches your search.")
                            font.family: Theme.font; font.pixelSize: Theme.textLg; font.weight: Font.DemiBold
                            color: Theme.text
                        }
                    }
                }
            }

            PreviewPane {
                Layout.preferredWidth: 340
                Layout.fillHeight: true
            }
        }

        // ------------------------------------------------------- action bar
        Card {
            Layout.fillWidth: true
            Layout.preferredHeight: 76
            shadowStrength: 0.9
            RowLayout {
                anchors.fill: parent
                anchors.leftMargin: 18
                anchors.rightMargin: 14
                spacing: 14
                Rectangle {
                    width: 44; height: 44; radius: 13
                    color: Theme.dangerSoft
                    Icon { anchors.centerIn: parent; name: "trash-2"; size: 21; color: Theme.danger }
                }
                ColumnLayout {
                    spacing: 2
                    Layout.fillWidth: true
                    Text {
                        text: backend.markedCount > 0
                              ? qsTr("%Ln file(s) selected  ·  %1 will be freed", "", backend.markedCount).arg(backend.formatSize(backend.markedBytes))
                              : qsTr("No files selected")
                        font.family: Theme.font; font.pixelSize: Theme.textLg; font.weight: Font.DemiBold
                        color: Theme.text
                    }
                    Text {
                        text: qsTr("Auto-select: %1  ·  One copy of every file is always kept").arg(page.ruleLabel(backend.activeRule))
                        font.family: Theme.font; font.pixelSize: Theme.textMd
                        color: Theme.textMuted
                        elide: Text.ElideRight
                        Layout.fillWidth: true
                    }
                }
                AppButton {
                    id: ruleButton
                    objectName: "autoSelectButton"
                    variant: "soft"
                    text: qsTr("Auto-select")
                    iconName: "wand-sparkles"
                    trailingIcon: "chevron-down"
                    onClicked: ruleMenu.open()
                    AppMenu {
                        id: ruleMenu
                        y: -height - 8
                        x: parent.width - width
                        width: 320
                        items: page.ruleItems
                        current: backend.activeRule
                        onPicked: (v) => backend.applyRule(v)
                    }
                }
                AppButton {
                    objectName: "moveToTrashButton"
                    variant: "danger"
                    large: true
                    text: qsTr("Move to %1").arg(backend.trashName)
                    iconName: "trash-2"
                    enabled: backend.markedCount > 0 && !backend.removing
                    onClicked: page.confirmRequested()
                }
            }
        }
    }
}
