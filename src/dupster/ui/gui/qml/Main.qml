import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts
import Dupster

ApplicationWindow {
    id: window
    width: backend.windowSize.width
    height: backend.windowSize.height
    minimumWidth: 800
    minimumHeight: 480
    readonly property bool compactHeader: surface.width < 1240
    readonly property bool narrowHeader: surface.width < 700
    readonly property bool resultsFocused: shownPage === "results" && !!stack.currentItem?.focusMode
    // Opens maximized (not full screen) unless the user last left it restored.
    Component.onCompleted: {
        showPage(backend.page)
        if (backend.startMaximized) window.showMaximized()
        else window.show()
    }
    onClosing: backend.rememberWindow(window.visibility === Window.Maximized, window.width, window.height)
    title: qsTr("Dupster – Duplicate File Finder")
    color: Theme.bg
    font.family: Theme.font

    Binding { target: Theme; property: "mode"; value: backend.themeMode }

    Scale {
        id: interfaceScale
        xScale: backend.uiScale / 100
        yScale: xScale
    }

    Item {
        id: surface
        width: window.width / interfaceScale.xScale
        height: window.height / interfaceScale.yScale
        transform: interfaceScale
    }

    // Keep popups in the same logical coordinates as their controls.
    Overlay.overlay.transform: interfaceScale
    Overlay.overlay.width: surface.width
    Overlay.overlay.height: surface.height

    readonly property var steps: [
        { page: "start", label: qsTr("Choose folder") },
        { page: "scan", label: qsTr("Scan") },
        { page: "results", label: qsTr("Review") },
        { page: "done", label: qsTr("Done") }
    ]
    function stepHint(page) {
        switch (page) {
        case "start": return qsTr("Back to the folder and filters")
        case "scan": return backend.page === "start" ? qsTr("Start the scan") : qsTr("Scan this folder again")
        case "results": return qsTr("Back to the results")
        case "done": return qsTr("Back to the summary")
        }
        return ""
    }
    // Going to "Scan" from the results starts a new scan; ask first if files
    // were picked by hand, since that selection would be lost.
    function goToStep(page) {
        if (!backend.reachableSteps[page]) return
        if (page === "scan" && backend.page === "results" && backend.selectionEdited) {
            rescanConfirm.ask(function() { backend.goToStep("scan") })
            return
        }
        backend.goToStep(page)
    }
    function stepIndex(page) {
        for (var i = 0; i < steps.length; ++i) if (steps[i].page === page) return i
        return 0
    }

    Item {
        id: appHeader
        parent: surface
        width: parent.width
        visible: !window.resultsFocused
        height: visible ? 68 : 0
        Rectangle {
            anchors.fill: parent
            color: Theme.surface
            Rectangle { anchors.bottom: parent.bottom; width: parent.width; height: 1; color: Theme.border }
        }
        RowLayout {
            anchors.fill: parent
            anchors.leftMargin: window.narrowHeader ? 8 : 24
            anchors.rightMargin: window.narrowHeader ? 8 : 16
            spacing: window.narrowHeader ? 6 : 12
            Image {
                source: logoUrl
                sourceSize: Qt.size(68, 72)
                Layout.preferredWidth: 34
                Layout.preferredHeight: 36
                smooth: true
                mipmap: true
            }
            ColumnLayout {
                visible: !window.narrowHeader
                spacing: 0
                Text {
                    text: "Dupster"
                    font.family: Theme.font; font.pixelSize: Theme.textLg; font.weight: Font.Bold
                    color: Theme.text
                }
                Text {
                    objectName: "headerVersion"
                    visible: surface.width >= 900
                    text: qsTr("Duplicate File Finder · v%1").arg(backend.appVersion)
                    font.family: Theme.font; font.pixelSize: Theme.textSm
                    color: Theme.textMuted
                }
            }
            Item { Layout.fillWidth: true }

            // Step indicator: click a step (or press Alt+1..4) to go back to it.
            Row {
                id: stepper
                objectName: "stepper"
                spacing: 6
                Accessible.role: Accessible.PageTabList
                Accessible.name: qsTr("Steps")
                Repeater {
                    model: window.steps
                    delegate: Item {
                        id: step
                        required property var modelData
                        required property int index
                        objectName: "step_" + modelData.page
                        readonly property int current: window.stepIndex(backend.page)
                        readonly property bool done: index < current
                        readonly property bool active: index === current
                        readonly property bool reachable: !!backend.reachableSteps[modelData.page]
                        readonly property bool hovered: stepMa.containsMouse && reachable
                        implicitWidth: stepRow.implicitWidth
                        implicitHeight: 34
                        activeFocusOnTab: reachable
                        opacity: active || done || reachable ? 1 : 0.7

                        Accessible.role: Accessible.PageTab
                        Accessible.name: qsTr("Step %1 of %2: %3").arg(index + 1).arg(window.steps.length).arg(modelData.label)
                        Accessible.description: active ? qsTr("Current step")
                                                : (reachable ? window.stepHint(modelData.page) : qsTr("Not available yet"))
                        Accessible.selected: active
                        Accessible.focusable: reachable
                        Accessible.onPressAction: window.goToStep(modelData.page)
                        Keys.onReturnPressed: window.goToStep(modelData.page)
                        Keys.onEnterPressed: window.goToStep(modelData.page)
                        Keys.onSpacePressed: window.goToStep(modelData.page)

                        ToolTip.visible: hovered || (activeFocus && reachable)
                        ToolTip.delay: 400
                        ToolTip.text: window.stepHint(modelData.page)

                        Rectangle {
                            // hover and keyboard focus highlight
                            anchors.fill: parent
                            anchors.leftMargin: -6
                            anchors.rightMargin: !window.narrowHeader && step.index < window.steps.length - 1 ? 34 : -6
                            radius: 17
                            color: step.hovered ? Theme.surfaceHover : "transparent"
                            border.width: step.activeFocus ? 2 : 0
                            border.color: Theme.accent
                        }
                        Row {
                            id: stepRow
                            spacing: 6
                            anchors.verticalCenter: parent.verticalCenter
                            Rectangle {
                                width: 26; height: 26; radius: 13
                                anchors.verticalCenter: parent.verticalCenter
                                color: step.active ? Theme.accent : (step.done ? Theme.accentSoft : Theme.surfaceSunken)
                                border.width: step.active || step.done ? 0 : 1
                                border.color: step.reachable ? Theme.accent : Theme.border
                                Behavior on color { ColorAnimation { duration: Theme.normal } }
                                Text {
                                    anchors.centerIn: parent
                                    visible: !step.done || step.hovered
                                    text: step.index + 1
                                    font.family: Theme.font; font.pixelSize: Theme.textSm; font.weight: Font.Bold
                                    color: step.active ? Theme.textOnAccent : (step.done ? Theme.accent : Theme.textMuted)
                                }
                                Icon {
                                    anchors.centerIn: parent
                                    visible: step.done && !step.hovered
                                    name: "check"; size: 14; color: Theme.accent
                                }
                            }
                            Text {
                                visible: !window.compactHeader || (step.active && !window.narrowHeader)
                                anchors.verticalCenter: parent.verticalCenter
                                text: step.modelData.label
                                font.family: Theme.font; font.pixelSize: Theme.textMd
                                font.weight: step.active ? Font.DemiBold : Font.Medium
                                font.underline: step.hovered
                                color: step.active ? Theme.text : (step.reachable ? Theme.accent : Theme.textMuted)
                            }
                            Rectangle {
                                visible: !window.narrowHeader && step.index < window.steps.length - 1
                                anchors.verticalCenter: parent.verticalCenter
                                width: 28; height: 2; radius: 1
                                color: step.done ? Theme.accent : Theme.border
                            }
                        }
                        MouseArea {
                            id: stepMa
                            anchors.fill: parent
                            anchors.rightMargin: !window.narrowHeader && step.index < window.steps.length - 1 ? 34 : 0
                            hoverEnabled: true
                            enabled: step.reachable
                            cursorShape: step.reachable ? Qt.PointingHandCursor : Qt.ArrowCursor
                            onClicked: window.goToStep(step.modelData.page)
                        }
                        Shortcut {
                            sequence: "Alt+" + (step.index + 1)
                            enabled: step.reachable
                            onActivated: window.goToStep(step.modelData.page)
                        }
                    }
                }
            }
            Item { Layout.fillWidth: true }

            AppButton {
                id: supportButton
                objectName: "donateButton"
                visible: surface.width >= 360
                variant: "ghost"
                iconName: "heart"
                text: qsTr("Support")
                implicitHeight: 38
                readonly property bool iconOnly: surface.width < 1000
                leftPadding: 12; rightPadding: 14
                ToolTip.visible: hovered
                ToolTip.delay: 500
                ToolTip.text: qsTr("Dupster is free. A small donation keeps it going.")
                contentItem: RowLayout {
                    spacing: 7
                    Icon { name: "heart"; size: 16; color: "#E11D48"; Layout.alignment: Qt.AlignVCenter }
                    Text {
                        visible: !supportButton.iconOnly
                        text: supportButton.text
                        font.family: Theme.font; font.pixelSize: Theme.textMd; font.weight: Font.DemiBold
                        color: Theme.text
                        Layout.alignment: Qt.AlignVCenter
                    }
                }
                onClicked: backend.openDonate()
            }
            IconButton {
                objectName: "repoButton"
                visible: surface.width >= 360
                iconName: "github"
                tip: qsTr("Dupster on GitHub")
                onClicked: backend.openRepo()
            }
            IconButton {
                objectName: "settingsButton"
                iconName: "settings"
                tip: qsTr("Settings")
                Accessible.name: tip
                focusPolicy: Qt.StrongFocus
                onClicked: settingsDialog.open()
                Rectangle {
                    visible: backend.updater.state === "available"
                    width: 9; height: 9; radius: 5
                    color: Theme.success
                    border.width: 2; border.color: Theme.surface
                    anchors.right: parent.right; anchors.top: parent.top
                    anchors.margins: 6
                }
            }
        }
    }

    UpdateBanner {
        id: banner
        parent: surface
        objectName: "updateBanner"
        visible: backend.updater.bannerVisible && !window.resultsFocused
        anchors.top: appHeader.bottom
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.topMargin: visible ? 12 : 0
        anchors.leftMargin: 24
        anchors.rightMargin: 24
        z: 2
    }

    StackView {
        id: stack
        parent: surface
        objectName: "pageStack"
        anchors.top: banner.bottom
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        clip: true
        initialItem: startPage

        replaceEnter: Transition {
            ParallelAnimation {
                NumberAnimation { property: "opacity"; from: 0; to: 1; duration: Theme.normal; easing.type: Easing.OutCubic }
                NumberAnimation { property: "y"; from: 18; to: 0; duration: Theme.normal + 60; easing.type: Easing.OutCubic }
            }
        }
        replaceExit: Transition {
            NumberAnimation { property: "opacity"; from: 1; to: 0; duration: Theme.fast }
        }
    }

    Component { id: startPage; StartPage {} }
    Component { id: scanPage; ScanPage {} }
    Component { id: resultsPage; ResultsPage { onConfirmRequested: confirm.open() } }
    Component { id: donePage; DonePage {} }

    property string shownPage: "start"
    Connections {
        target: backend
        function onPageChanged() { window.showPage(backend.page) }
        function onToast(message, tone) { toast.show(message, tone) }
        function onToastAction(message, tone, slot) { toast.show(message, tone, slot) }
        function onErrorDetails(summary, details) {
            toast.show(summary || errorDialog.unexpectedError, "error", "", function() {
                errorDialog.openFor(summary, details)
            })
        }
    }
    function showPage(page) {
        if (page === shownPage) return
        const scanTransition = page === "scan" || shownPage === "scan"
        shownPage = page
        var comp = page === "scan" ? scanPage : page === "results" ? resultsPage : page === "done" ? donePage : startPage
        stack.replaceCurrentItem(comp, {}, scanTransition ? StackView.Immediate : StackView.ReplaceTransition)
    }

    ConfirmDialog { id: confirm; objectName: "confirmDialog" }
    RescanDialog { id: rescanConfirm; objectName: "rescanConfirm" }
    AboutDialog {
        id: settingsDialog
        objectName: "settingsDialog"
        onErrorDetailsRequested: (summary, details) => errorDialog.openFor(summary, details)
    }
    ErrorDetailsDialog { id: errorDialog; objectName: "errorDetailsDialog"; z: 101 }

    Toast {
        id: toast
        parent: Overlay.overlay
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 28
        z: 100
    }
}
