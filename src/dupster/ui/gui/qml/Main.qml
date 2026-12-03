import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Effects
import QtQuick.Layouts
import Dupster

ApplicationWindow {
    id: window
    width: 1440
    height: 900
    minimumWidth: 1080
    minimumHeight: 720
    visible: true
    title: qsTr("Dupster – Duplicate File Finder")
    color: Theme.bg
    font.family: Theme.font

    Binding { target: Theme; property: "mode"; value: backend.themeMode }

    readonly property var steps: [
        { page: "start", label: qsTr("Choose folder") },
        { page: "scan", label: qsTr("Scan") },
        { page: "results", label: qsTr("Review") },
        { page: "done", label: qsTr("Done") }
    ]
    function stepIndex(page) {
        for (var i = 0; i < steps.length; ++i) if (steps[i].page === page) return i
        return 0
    }

    // Soft brand glow behind everything.
    Item {
        anchors.fill: parent
        Rectangle {
            id: glow
            width: 760; height: 520; radius: 260
            x: -220; y: -300
            color: Theme.bgGlow
            visible: false
        }
        MultiEffect {
            source: glow
            anchors.fill: glow
            blurEnabled: true
            blur: 1.0
            blurMax: 64
            autoPaddingEnabled: true
            opacity: Theme.dark ? 0.7 : 0.9
        }
    }

    header: Item {
        implicitHeight: 68
        Rectangle {
            anchors.fill: parent
            color: Theme.dark ? Qt.rgba(0.07, 0.09, 0.13, 0.85) : Qt.rgba(1, 1, 1, 0.78)
            Rectangle { anchors.bottom: parent.bottom; width: parent.width; height: 1; color: Theme.border }
        }
        RowLayout {
            anchors.fill: parent
            anchors.leftMargin: 24
            anchors.rightMargin: 16
            spacing: 12
            Image {
                source: logoUrl
                sourceSize: Qt.size(68, 72)
                Layout.preferredWidth: 34
                Layout.preferredHeight: 36
                smooth: true
                mipmap: true
            }
            ColumnLayout {
                spacing: 0
                Text {
                    text: "Dupster"
                    font.family: Theme.font; font.pixelSize: Theme.textLg; font.weight: Font.Bold
                    color: Theme.text
                }
                Text {
                    text: qsTr("Duplicate File Finder")
                    font.family: Theme.font; font.pixelSize: Theme.textSm
                    color: Theme.textMuted
                }
            }
            Item { Layout.fillWidth: true }

            // Step indicator
            Row {
                spacing: 6
                Repeater {
                    model: window.steps
                    delegate: Row {
                        required property var modelData
                        required property int index
                        readonly property int current: window.stepIndex(backend.page)
                        readonly property bool done: index < current
                        readonly property bool active: index === current
                        spacing: 6
                        Rectangle {
                            width: 26; height: 26; radius: 13
                            anchors.verticalCenter: parent.verticalCenter
                            color: parent.active ? Theme.accent : (parent.done ? Theme.accentSoft : Theme.surfaceSunken)
                            border.width: parent.active || parent.done ? 0 : 1
                            border.color: Theme.border
                            Behavior on color { ColorAnimation { duration: Theme.normal } }
                            Text {
                                anchors.centerIn: parent
                                visible: !parent.parent.done
                                text: index + 1
                                font.family: Theme.font; font.pixelSize: Theme.textSm; font.weight: Font.Bold
                                color: parent.parent.active ? Theme.textOnAccent : Theme.textMuted
                            }
                            Icon {
                                anchors.centerIn: parent
                                visible: parent.parent.done
                                name: "check"; size: 14; color: Theme.accent
                            }
                        }
                        Text {
                            anchors.verticalCenter: parent.verticalCenter
                            text: modelData.label
                            font.family: Theme.font; font.pixelSize: Theme.textMd
                            font.weight: parent.active ? Font.DemiBold : Font.Medium
                            color: parent.active ? Theme.text : Theme.textMuted
                        }
                        Rectangle {
                            visible: index < window.steps.length - 1
                            anchors.verticalCenter: parent.verticalCenter
                            width: 28; height: 2; radius: 1
                            color: parent.done ? Theme.accent : Theme.border
                        }
                    }
                }
            }
            Item { Layout.fillWidth: true }

            IconButton {
                id: themeButton
                iconName: backend.themeMode === "dark" ? "moon" : (backend.themeMode === "light" ? "sun" : "sun-moon")
                tip: qsTr("Appearance")
                onClicked: themeMenu.open()
                AppMenu {
                    id: themeMenu
                    y: parent.height + 8
                    x: parent.width - width
                    width: 220
                    current: backend.themeMode
                    items: [
                        { value: "system", label: qsTr("Match system"), icon: "sun-moon" },
                        { value: "light", label: qsTr("Light"), icon: "sun" },
                        { value: "dark", label: qsTr("Dark"), icon: "moon" }
                    ]
                    onPicked: (value) => backend.setThemeMode(value)
                }
            }
        }
    }

    StackView {
        id: stack
        anchors.fill: parent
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
    }
    function showPage(page) {
        if (page === shownPage) return
        shownPage = page
        var comp = page === "scan" ? scanPage : page === "results" ? resultsPage : page === "done" ? donePage : startPage
        stack.replace(stack.currentItem, comp)
    }
    Component.onCompleted: showPage(backend.page)

    ConfirmDialog { id: confirm; objectName: "confirmDialog" }

    Toast {
        id: toast
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 28
        z: 100
    }
}
