import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts

Item {
    id: page
    signal confirmRequested()
    readonly property bool narrow: width < 960
    readonly property bool hasGroups: backend.groupCount > 0
    property bool focusMode: false
    property real overviewScrollY: 0
    readonly property bool compactActions: width < 600
    readonly property bool compactFocus: focusMode && compactActions
    readonly property bool singleRowFocus: focusMode && width < 700 && height < 240
    readonly property bool compactViewMenu: singleRowFocus || width < 345
    readonly property int sideMargin: focusMode ? (compactFocus ? 8 : 16) : (narrow ? 18 : 28)
    readonly property bool hasListGroups: backend.viewMode === "list" && backend.visibleGroupCount > 0
    readonly property string bulkCollapseLabel: backend.groups.allVisibleCollapsed
        ? qsTr("Expand all groups") : qsTr("Collapse all groups")
    readonly property string bulkCollapseIcon: backend.groups.allVisibleCollapsed ? "chevrons-down" : "chevrons-up"
    readonly property bool canJumpBack: backend.currentRow > 0
    readonly property bool canJumpForward: backend.currentRow >= 0
        && backend.currentRow + 1 < backend.visibleGroupCount

    function jumpGroup(delta) {
        backend.stepGroup(delta)
        resultsList.positionAtSelectedGroup()
        if (!focusMode) {
            const toolbarTop = resultsToolbar.mapToItem(scroller.contentItem, 0, 0).y
            const maxScroll = scroller.originY + Math.max(0, scroller.contentHeight - scroller.height)
            scroller.contentY = Math.min(toolbarTop, maxScroll)
        }
    }

    function toggleAllGroups() {
        backend.toggleVisibleGroupsCollapsed()
        resultsList.positionAtSelectedGroup()
    }

    function compactViewItems() {
        if (!hasListGroups) return viewItems
        const items = viewItems.concat([
            { separator: true },
            { value: "collapseGroups", label: bulkCollapseLabel, icon: bulkCollapseIcon }
        ])
        if (canJumpBack)
            items.push({ value: "previousGroup", label: qsTranslate("CompareView", "Previous group"), icon: "chevron-left" })
        if (canJumpForward)
            items.push({ value: "nextGroup", label: qsTranslate("CompareView", "Next group"), icon: "chevron-right" })
        return items
    }

    function toggleFocusMode() {
        if (focusMode) {
            focusMode = false
            Qt.callLater(function() {
                if (!page.focusMode) {
                    scroller.contentY = Math.min(page.overviewScrollY,
                        scroller.originY + Math.max(0, scroller.contentHeight - scroller.height))
                }
            })
        } else {
            overviewScrollY = scroller.contentY
            focusMode = true
            focusToggle.forceActiveFocus()
        }
    }

    Shortcut {
        sequence: "F6"
        enabled: page.visible && page.hasGroups && backend.page === "results"
        onActivated: page.toggleFocusMode()
    }
    Keys.enabled: focusMode
    Keys.onEscapePressed: page.toggleFocusMode()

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
    readonly property var kindItems: [
        { value: "all", label: qsTr("All"), icon: "files" },
        { value: "image", label: qsTr("Photos"), icon: "image" },
        { value: "video", label: qsTr("Videos"), icon: "film" },
        { value: "audio", label: qsTr("Music"), icon: "music" },
        { value: "document", label: qsTr("Docs"), icon: "file-text" },
        { value: "archive", label: qsTr("Archives"), icon: "archive" },
        { value: "other", label: qsTr("Other"), icon: "file" }
    ]
    function showKind(kind) {
        return kind === "all" || backend.filterKind === kind || (backend.kindCounts[kind] || 0) > 0
    }
    readonly property var viewItems: [
        { value: "list", label: qsTr("List"), icon: "list" },
        { value: "grid", label: qsTr("Grid"), icon: "layout-grid" },
        { value: "compare", label: qsTr("Compare"), icon: "columns-2" }
    ]

    Flickable {
        id: scroller
        objectName: "resultsScroller"
        visible: !page.focusMode
        anchors.top: parent.top
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.bottom: actionBar.visible ? actionBar.top : parent.bottom
        contentWidth: width
        contentHeight: Math.max(height, content.implicitHeight + 34)
        clip: true
        boundsBehavior: Flickable.StopAtBounds
        ScrollBar.vertical: AppScrollBar { objectName: "resultsScrollBar" }
    }

    ColumnLayout {
        id: content
        parent: scroller.contentItem
        x: page.sideMargin
        y: 20
        width: scroller.width - 2 * page.sideMargin
        height: scroller.contentHeight - 34
        spacing: 14

        // ------------------------------------------------------------ header
        GridLayout {
            Layout.fillWidth: true
            columns: page.narrow ? 1 : 2
            rowSpacing: 8
            columnSpacing: 16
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
                    wrapMode: Text.Wrap
                    Layout.fillWidth: true
                }
            }
            Flow {
                Layout.fillWidth: page.narrow
                spacing: 8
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
        GridLayout {
            visible: page.hasGroups
            Layout.fillWidth: true
            columns: page.narrow ? 2 : 4
            rowSpacing: 8
            columnSpacing: page.narrow ? 12 : 16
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

        Item {
            id: overviewToolbar
            visible: page.hasGroups
            Layout.fillWidth: true
            Layout.preferredHeight: resultsToolbar.implicitHeight
        }

        // -------------------------------------------------------------- body
        GridLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            columns: page.narrow ? 1 : 2
            rowSpacing: 14
            columnSpacing: 16

            Item {
                id: overviewSlot
                Layout.fillWidth: true
                Layout.fillHeight: true
                Layout.minimumHeight: !page.hasGroups ? 150 : (backend.viewMode === "compare" ? 360 : 220)
                Layout.preferredHeight: Layout.minimumHeight
            }

            PreviewPane {
                objectName: "resultPreviewPane"
                visible: backend.visibleGroupCount > 0
                Layout.fillWidth: page.narrow
                Layout.preferredWidth: 340
                Layout.preferredHeight: page.narrow ? 360 : 0
                Layout.fillHeight: !page.narrow
            }
        }
    }

    Item {
        id: focusedToolbar
        visible: page.focusMode
        anchors.top: parent.top
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.margins: page.sideMargin
        height: resultsToolbar.implicitHeight
    }

    // ----------------------------------------------------------- toolbar
    GridLayout {
        id: resultsToolbar
        parent: page.focusMode ? focusedToolbar : overviewToolbar
        width: parent.width
        visible: page.hasGroups
        columns: !page.narrow || (page.focusMode && page.width >= 700) || page.singleRowFocus ? 2 : 1
        rowSpacing: page.focusMode ? 4 : 8
        columnSpacing: page.compactFocus ? 4 : 10
        Flow {
            id: filterControls
            Layout.fillWidth: true
            Layout.minimumWidth: 0
            spacing: page.compactFocus ? 4 : 8
            SearchBox {
                id: search
                objectName: "searchBox"
                readonly property real preferredSearchWidth: Math.max(230,
                    Math.ceil(searchPrompt.advanceWidth) + leftPadding + rightPadding)
                readonly property real spaceForSearch: page.focusMode
                    ? filterControls.width - kindButton.width - filterControls.spacing
                      - (extensions.visible ? extensions.width + filterControls.spacing : 0)
                    : filterControls.width
                width: Math.max(0, Math.min(spaceForSearch, preferredSearchWidth))
                compact: page.compactFocus
                placeholderText: qsTr("Search names and folders")
                Accessible.name: placeholderText
                TextMetrics {
                    id: searchPrompt
                    font: search.font
                    text: search.placeholderText
                }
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
                model: page.kindItems
                delegate: Chip {
                    required property var modelData
                    objectName: "filter_" + modelData.value
                    visible: !page.focusMode && page.showKind(modelData.value)
                    label: modelData.label
                    iconName: modelData.value === "all" ? "" : modelData.icon
                    iconColor: Theme.kindColor(modelData.value)
                    count: backend.kindCounts[modelData.value] || 0
                    selected: backend.filterKind === modelData.value
                    onClicked: backend.setFilterKind(modelData.value)
                }
            }
            AppButton {
                id: kindButton
                objectName: "focusKindFilter"
                visible: page.focusMode
                iconName: "files"
                Accessible.name: qsTr("File types")
                text: page.width >= 700 ? Accessible.name : ""
                ToolTip.visible: hovered && text === ""
                ToolTip.text: Accessible.name
                variant: backend.filterKind !== "all" && backend.filterKind !== "custom" ? "soft" : "secondary"
                leftPadding: 8
                rightPadding: 8
                implicitHeight: 34
                onClicked: kindMenu.open()
                AppMenu {
                    id: kindMenu
                    y: parent.height + 6
                    x: parent.width - width
                    width: 200
                    margins: 6
                    maximumHeight: Overlay.overlay ? Overlay.overlay.height - 12 : 0
                    items: page.kindItems.filter(item => page.showKind(item.value))
                    current: backend.filterKind
                    onPicked: (value) => backend.setFilterKind(value)
                }
            }
            ExtensionFilter {
                id: extensions
                compact: page.focusMode && (page.singleRowFocus || page.width < 350)
            }
        }
        RowLayout {
            Layout.alignment: Qt.AlignTop
            Layout.fillWidth: page.focusMode && resultsToolbar.columns === 1
            spacing: page.compactActions ? 4 : 10
            AppButton {
                id: sortButton
                readonly property bool iconOnly: page.compactActions || (page.focusMode && page.width < 960)
                variant: "ghost"
                text: iconOnly ? "" : Accessible.name
                Accessible.name: page.sortLabel(backend.sortMode)
                ToolTip.visible: iconOnly && hovered
                ToolTip.text: Accessible.name
                iconName: "list"
                trailingIcon: iconOnly ? "" : "chevron-down"
                implicitHeight: iconOnly ? 34 : 40
                leftPadding: iconOnly ? 8 : 16
                rightPadding: leftPadding
                onClicked: sortMenu.open()
                AppMenu {
                    id: sortMenu
                    y: parent.height + 6
                    x: parent.width - width
                    width: Math.min(240, page.width - 12)
                    margins: 6
                    maximumHeight: Overlay.overlay ? Overlay.overlay.height - 12 : 0
                    items: page.sortItems
                    current: backend.sortMode
                    onPicked: (v) => backend.setSortMode(v)
                }
            }
            RowLayout {
                visible: page.hasListGroups && !page.compactViewMenu
                spacing: 2
                IconButton {
                    objectName: "collapseAllResultsGroups"
                    implicitWidth: 32
                    implicitHeight: 34
                    iconName: page.bulkCollapseIcon
                    tip: page.bulkCollapseLabel
                    Accessible.name: tip
                    focusPolicy: Qt.StrongFocus
                    onClicked: page.toggleAllGroups()
                }
                IconButton {
                    objectName: "previousResultGroup"
                    implicitWidth: 32
                    implicitHeight: 34
                    iconName: "chevron-left"
                    tip: qsTranslate("CompareView", "Previous group")
                    Accessible.name: tip
                    focusPolicy: Qt.StrongFocus
                    enabled: page.canJumpBack
                    opacity: enabled ? 1 : 0.4
                    onClicked: page.jumpGroup(-1)
                }
                Text {
                    visible: page.width >= 780 || (resultsToolbar.columns === 1 && page.width >= 390)
                    text: backend.formatCount(backend.currentRow + 1) + " / " + backend.formatCount(backend.visibleGroupCount)
                    font.family: Theme.font; font.pixelSize: Theme.textMd
                    color: Theme.textMuted
                }
                IconButton {
                    objectName: "nextResultGroup"
                    implicitWidth: 32
                    implicitHeight: 34
                    iconName: "chevron-right"
                    tip: qsTranslate("CompareView", "Next group")
                    Accessible.name: tip
                    focusPolicy: Qt.StrongFocus
                    enabled: page.canJumpForward
                    opacity: enabled ? 1 : 0.4
                    onClicked: page.jumpGroup(1)
                }
            }
            Segmented {
                objectName: "viewMode"
                visible: !page.compactViewMenu
                compact: page.compactActions
                iconOnly: page.width < 650 || (page.focusMode && page.width < 960)
                value: backend.viewMode
                model: page.viewItems
                onActivated: (value) => backend.setViewMode(value)
            }
            IconButton {
                objectName: "focusViewMode"
                visible: page.compactViewMenu
                iconName: "layout-grid"
                tip: page.viewItems.find(item => item.value === backend.viewMode).label
                Accessible.name: tip
                focusPolicy: Qt.StrongFocus
                implicitWidth: 34
                implicitHeight: 34
                onClicked: viewsMenu.open()
                AppMenu {
                    id: viewsMenu
                    y: parent.height + 6
                    x: parent.width - width
                    width: Math.min(240, page.width - 12)
                    margins: 6
                    maximumHeight: Overlay.overlay ? Overlay.overlay.height - 12 : 0
                    items: page.compactViewItems()
                    current: backend.viewMode
                    onPicked: (value) => {
                        switch (value) {
                        case "collapseGroups": page.toggleAllGroups(); break
                        case "previousGroup": page.jumpGroup(-1); break
                        case "nextGroup": page.jumpGroup(1); break
                        default: backend.setViewMode(value)
                        }
                    }
                }
            }
            Item {
                visible: page.focusMode && resultsToolbar.columns === 1
                Layout.fillWidth: true
            }
            IconButton {
                objectName: "focusRepoButton"
                visible: page.focusMode
                iconName: "github"
                tip: qsTranslate("Main", "Dupster on GitHub")
                Accessible.name: tip
                focusPolicy: Qt.StrongFocus
                implicitWidth: page.compactFocus ? 34 : 38
                implicitHeight: implicitWidth
                onClicked: backend.openRepo()
            }
        }
    }

    Item {
        id: focusedSlot
        visible: page.focusMode
        anchors.top: focusedToolbar.bottom
        anchors.bottom: actionBar.top
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.margins: page.sideMargin
    }

    Card {
        parent: page.focusMode ? focusedSlot : overviewSlot
        anchors.fill: parent
        shadowStrength: 0.5
        clip: false

        Item {
            anchors.fill: parent
            anchors.margins: 1
            clip: true

            ListResults {
                id: resultsList
                anchors.fill: parent
                visible: backend.visibleGroupCount > 0 && backend.viewMode === "list"
                opacity: visible ? 1 : 0
                Behavior on opacity { NumberAnimation { duration: Theme.normal } }
            }
            GridResults {
                anchors.fill: parent
                visible: backend.visibleGroupCount > 0 && backend.viewMode === "grid"
                opacity: visible ? 1 : 0
                Behavior on opacity { NumberAnimation { duration: Theme.normal } }
            }
            CompareView {
                anchors.fill: parent
                visible: backend.visibleGroupCount > 0 && backend.viewMode === "compare"
                opacity: visible ? 1 : 0
                Behavior on opacity { NumberAnimation { duration: Theme.normal } }
            }

            // Empty state for filters
            ColumnLayout {
                objectName: "resultsEmptyState"
                anchors.left: parent.left
                anchors.right: parent.right
                anchors.margins: 16
                anchors.verticalCenter: parent.verticalCenter
                visible: backend.visibleGroupCount === 0
                spacing: 8
                Icon { Layout.alignment: Qt.AlignHCenter; name: backend.groupCount === 0 ? "circle-check-big" : "search"; size: 40; color: backend.groupCount === 0 ? Theme.success : Theme.textSubtle }
                Text {
                    Layout.fillWidth: true
                    horizontalAlignment: Text.AlignHCenter
                    wrapMode: Text.WordWrap
                    text: backend.groupCount === 0 ? qsTr("Everything is unique here. Nice and tidy!") : qsTr("Nothing matches your search.")
                    font.family: Theme.font; font.pixelSize: Theme.textLg; font.weight: Font.DemiBold
                    color: Theme.text
                }
            }
        }
    }

    // Keep the actions available while the results page scrolls.
    Card {
        id: actionBar
        objectName: "resultsActionBar"
        visible: page.hasGroups
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        anchors.leftMargin: page.sideMargin
        anchors.rightMargin: page.sideMargin
        anchors.bottomMargin: page.focusMode ? page.sideMargin : (page.narrow ? 12 : 20)
        height: page.compactActions ? actionRow.implicitHeight + 12 : Math.max(76, actionRow.implicitHeight + 20)
        shadowStrength: 0.9
        RowLayout {
            id: actionRow
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.verticalCenter: parent.verticalCenter
            anchors.leftMargin: page.compactActions ? 8 : 18
            anchors.rightMargin: page.compactActions ? 8 : 14
            spacing: page.compactActions ? 8 : 14
            AppButton {
                id: focusToggle
                objectName: "toggleResultsFocus"
                variant: "secondary"
                iconName: page.focusMode ? "minimize" : "maximize"
                text: page.width < 800 ? "" : Accessible.name
                Accessible.name: page.focusMode ? qsTr("Show overview") : qsTr("Focus results")
                ToolTip.visible: hovered
                ToolTip.delay: 500
                ToolTip.text: Accessible.name + " (F6)"
                implicitHeight: page.compactActions ? 36 : 40
                leftPadding: page.narrow ? 8 : 16
                rightPadding: leftPadding
                onClicked: page.toggleFocusMode()
            }
            ColumnLayout {
                spacing: 2
                Layout.fillWidth: true
                Text {
                    Layout.fillWidth: true
                    wrapMode: Text.WordWrap
                    text: page.compactActions ? qsTr("%Ln file(s)", "", backend.markedCount) : backend.markedCount > 0
                          ? qsTr("%Ln file(s) selected  ·  %1 will be freed", "", backend.markedCount).arg(backend.formatSize(backend.markedBytes))
                          : qsTr("No files selected")
                    font.family: Theme.font; font.pixelSize: page.compactActions ? Theme.textBase : Theme.textLg; font.weight: Font.DemiBold
                    color: Theme.text
                }
                Text {
                    text: page.compactActions ? backend.formatSize(backend.markedBytes)
                                            : qsTr("Auto-select: %1  ·  One copy of every file is always kept").arg(page.ruleLabel(backend.activeRule))
                    font.family: Theme.font; font.pixelSize: Theme.textMd
                    color: Theme.textMuted
                    wrapMode: Text.WordWrap
                    Layout.fillWidth: true
                }
            }
            AppButton {
                id: ruleButton
                objectName: "autoSelectButton"
                variant: "soft"
                text: page.compactActions ? "" : qsTr("Auto-select")
                Accessible.name: qsTr("Auto-select")
                ToolTip.visible: page.compactActions && hovered
                ToolTip.text: Accessible.name
                iconName: "wand-sparkles"
                trailingIcon: page.compactActions ? "" : "chevron-down"
                onClicked: ruleMenu.open()
                AppMenu {
                    id: ruleMenu
                    y: -height - 8
                    x: parent.width - width
                    width: Math.min(320, page.width - 16)
                    margins: 8
                    maximumHeight: Overlay.overlay ? Overlay.overlay.height - 16 : 0
                    items: page.ruleItems
                    current: backend.activeRule
                    onPicked: (v) => backend.applyRule(v)
                }
            }
            AppButton {
                objectName: "moveToTrashButton"
                variant: "danger"
                large: !page.compactActions
                text: page.compactActions ? "" : qsTr("Move to %1").arg(backend.trashName)
                Accessible.name: qsTr("Move to %1").arg(backend.trashName)
                ToolTip.visible: page.compactActions && hovered
                ToolTip.text: Accessible.name
                iconName: "trash-2"
                enabled: backend.markedCount > 0 && !backend.removing
                onClicked: page.confirmRequested()
            }
        }
    }
}
