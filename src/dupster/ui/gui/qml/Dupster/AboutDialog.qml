import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts

Popup {
    id: dialog
    parent: Overlay.overlay
    anchors.centerIn: parent
    width: Math.min(520, parent ? parent.width - 24 : 520)
    height: Math.min(header.implicitHeight + bodyScroll.contentHeight,
                     parent ? parent.height - 24 : header.implicitHeight + bodyScroll.contentHeight)
    modal: true
    focus: true
    padding: 0
    closePolicy: Popup.CloseOnEscape | Popup.CloseOnPressOutside
    onAboutToShow: bodyScroll.contentY = 0
    readonly property var u: backend.updater
    signal errorDetailsRequested(string summary, string details)

    Overlay.modal: Rectangle { color: Theme.overlay }
    enter: Transition {
        ParallelAnimation {
            NumberAnimation { property: "opacity"; from: 0; to: 1; duration: Theme.normal }
            NumberAnimation { property: "scale"; from: 0.95; to: 1; duration: Theme.normal; easing.type: Easing.OutCubic }
        }
    }
    exit: Transition { NumberAnimation { property: "opacity"; to: 0; duration: Theme.fast } }
    background: Card { radius: Theme.radiusXl; shadowStrength: 2.2 }

    component SettingsComboBox: ComboBox {
        id: picker
        Layout.fillWidth: true
        font.family: Theme.font; font.pixelSize: Theme.textBase
        palette.base: Theme.surface
        palette.button: Theme.surfaceAlt
        palette.buttonText: Theme.text
        palette.text: Theme.text
        palette.window: Theme.surface
        palette.highlight: Theme.dark ? Theme.accent : Theme.accentHover
        palette.highlightedText: Theme.textOnAccent

        delegate: ItemDelegate {
            id: option
            required property int index
            required property string modelData
            objectName: picker.objectName + "Option_" + index
            readonly property bool selected: index === picker.currentIndex
            width: options.width - 16
            height: 36
            text: modelData
            font: picker.font
            highlighted: index === picker.highlightedIndex
            Accessible.selected: selected
            contentItem: RowLayout {
                Text {
                    Layout.fillWidth: true
                    text: option.text
                    font: option.font
                    color: option.selected ? picker.palette.highlightedText : Theme.text
                }
                Icon {
                    visible: option.selected
                    name: "check"
                    size: 16
                    color: picker.palette.highlightedText
                }
            }
            background: Rectangle {
                radius: 6
                color: option.selected ? picker.palette.highlight
                     : option.highlighted || option.hovered ? Theme.surfaceHover : Theme.surface
                border.width: option.highlighted && !option.selected ? 2 : 0
                border.color: picker.palette.highlight
            }
        }

        popup: Popup {
            y: picker.height
            width: picker.width
            height: Math.min(picker.count * 36 + 12, 300, dialog.parent.height - 12)
            padding: 6
            margins: 6
            background: Card { radius: 10 }
            onOpened: options.positionViewAtIndex(picker.currentIndex, ListView.Center)
            contentItem: ListView {
                id: options
                objectName: picker.objectName + "Options"
                clip: true
                model: picker.delegateModel
                currentIndex: picker.highlightedIndex
                highlightMoveDuration: 0
                boundsBehavior: Flickable.StopAtBounds
                ScrollBar.vertical: AppScrollBar {
                    objectName: picker.objectName + "ScrollBar"
                    thumbColor: Theme.textMuted
                }
            }
        }
    }

    readonly property var themeModes: ["system", "light", "dark"]

    contentItem: ColumnLayout {
        spacing: 0

        RowLayout {
            id: header
            Layout.fillWidth: true
            Layout.leftMargin: 16
            Layout.rightMargin: 8
            Layout.minimumHeight: 50
            implicitHeight: 50
            Text {
                Layout.fillWidth: true
                text: qsTranslate("Main", "Settings")
                font.family: Theme.font; font.pixelSize: Theme.textLg; font.weight: Font.Bold
                color: Theme.text
            }
            IconButton {
                iconName: "x"
                tip: qsTr("Close")
                Accessible.name: tip
                focusPolicy: Qt.StrongFocus
                onClicked: dialog.close()
            }
        }

        Flickable {
            id: bodyScroll
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            contentWidth: width
            contentHeight: body.implicitHeight + 20
            boundsBehavior: Flickable.StopAtBounds
            ScrollBar.vertical: AppScrollBar {}

            ColumnLayout {
                id: body
                x: 16
                y: 8
                width: bodyScroll.width - 36
                spacing: 8

                Text {
                    text: qsTranslate("Main", "Interface scale")
                    font.family: Theme.font; font.pixelSize: Theme.textBase; font.weight: Font.DemiBold
                    color: Theme.text
                }
                SettingsComboBox {
                    objectName: "interfaceScaleSelector"
                    Accessible.name: qsTranslate("Main", "Interface scale")
                    model: backend.uiScaleOptions.map(scale => qsTranslate("Main", "%1%").arg(scale))
                    currentIndex: backend.uiScaleOptions.indexOf(backend.uiScale)
                    onActivated: (index) => backend.setUiScale(backend.uiScaleOptions[index])
                }

                Text {
                    text: qsTranslate("Main", "Appearance")
                    font.family: Theme.font; font.pixelSize: Theme.textBase; font.weight: Font.DemiBold
                    color: Theme.text
                }
                SettingsComboBox {
                    objectName: "themePicker"
                    Accessible.name: qsTranslate("Main", "Appearance")
                    model: [qsTranslate("Main", "Match system"), qsTranslate("Main", "Light"), qsTranslate("Main", "Dark")]
                    currentIndex: dialog.themeModes.indexOf(backend.themeMode)
                    onActivated: (index) => backend.setThemeMode(dialog.themeModes[index])
                }

                Text {
                    text: qsTr("Language")
                    font.family: Theme.font; font.pixelSize: Theme.textBase; font.weight: Font.DemiBold
                    color: Theme.text
                }
                SettingsComboBox {
                    objectName: "languagePicker"
                    Accessible.name: qsTr("Language")
                    model: backend.languages.map(language => language.label)
                    currentIndex: backend.languages.findIndex(language => language.value === backend.language)
                    onActivated: (index) => backend.setLanguage(backend.languages[index].value)
                }

                Rectangle {
                    Layout.fillWidth: true
                    Layout.topMargin: 10
                    height: 1
                    color: Theme.border
                }
                Text {
                    Layout.topMargin: 18
                    text: qsTr("Updates")
                    font.family: Theme.font; font.pixelSize: Theme.textBase; font.weight: Font.DemiBold
                    color: Theme.text
                }
                RowLayout {
                    Layout.topMargin: 10
                    Layout.fillWidth: true
                    spacing: 10
                    CheckDot {
                        objectName: "autoUpdateCheck"
                        checked: dialog.u.enabled
                        tone: Theme.accent
                        onToggled: dialog.u.setEnabled(!dialog.u.enabled)
                    }
                    Text {
                        Layout.fillWidth: true
                        wrapMode: Text.WordWrap
                        text: qsTr("Check for updates when Dupster starts")
                        font.family: Theme.font; font.pixelSize: Theme.textBase
                        color: Theme.text
                        MouseArea { anchors.fill: parent; onClicked: dialog.u.setEnabled(!dialog.u.enabled) }
                    }
                }
                ColumnLayout {
                    Layout.topMargin: 12
                    Layout.fillWidth: true
                    spacing: 10
                    Text {
                        objectName: "updateStatus"
                        Layout.fillWidth: true
                        text: {
                            switch (dialog.u.state) {
                            case "checking": return qsTr("Checking …")
                            case "current": return qsTr("You have the latest version.")
                            case "check_failed": return qsTr("Could not check for updates. Please try again later.")
                            case "available": return qsTr("Dupster %1 is available.").arg(dialog.u.latestVersion)
                            case "installing": return qsTr("Downloading the update …")
                            default: return qsTr("Only the version number is checked on GitHub. Nothing else is sent.")
                            }
                        }
                        wrapMode: Text.WordWrap
                        font.family: Theme.font; font.pixelSize: Theme.textMd
                        color: dialog.u.state === "available" ? Theme.success : Theme.textMuted
                    }
                    Flow {
                        Layout.fillWidth: true
                        layoutDirection: Qt.RightToLeft
                        spacing: 8
                        AppButton {
                            objectName: "checkUpdatesButton"
                            variant: dialog.u.state === "available" ? "primary" : "soft"
                            enabled: dialog.u.state !== "checking" && dialog.u.state !== "installing"
                            iconName: dialog.u.state === "available" ? "download" : "refresh-cw"
                            text: dialog.u.state === "available"
                                  ? (dialog.u.canSelfUpdate ? qsTr("Update now") : qsTr("Get the update"))
                                  : qsTr("Check now")
                            onClicked: dialog.u.state === "available" ? dialog.u.install() : dialog.u.check(true)
                        }
                        AppButton {
                            objectName: "updateErrorDetails"
                            visible: dialog.u.state === "check_failed" && dialog.u.checkError.length > 0
                            text: qsTr("Details")
                            variant: "ghost"
                            onClicked: dialog.errorDetailsRequested(
                                qsTr("Could not check for updates. Please try again later."), dialog.u.checkError)
                        }
                    }
                }
                Rectangle {
                    Layout.fillWidth: true
                    Layout.topMargin: 10
                    height: 1
                    color: Theme.border
                }
                RowLayout {
                    spacing: 14
                    Image {
                        source: logoUrl
                        sourceSize: Qt.size(112, 120)
                        Layout.preferredWidth: 56; Layout.preferredHeight: 60
                        smooth: true; mipmap: true
                    }
                    ColumnLayout {
                        spacing: 2
                        Text {
                            text: "Dupster"
                            font.family: Theme.font; font.pixelSize: Theme.textXl; font.weight: Font.Bold
                            color: Theme.text
                        }
                        Text {
                            objectName: "aboutVersion"
                            text: qsTr("Version %1").arg(backend.appVersion)
                            font.family: Theme.font; font.pixelSize: Theme.textMd
                            color: Theme.textMuted
                        }
                    }
                }
                Text {
                    Layout.fillWidth: true
                    Layout.topMargin: 16
                    text: qsTr("Find duplicate files and free up space, safely. Free and open source.")
                    wrapMode: Text.WordWrap
                    font.family: Theme.font; font.pixelSize: Theme.textBase
                    lineHeight: 1.25
                    color: Theme.textMuted
                }
                Flow {
                    Layout.topMargin: 18
                    Layout.fillWidth: true
                    spacing: 10
                    AppButton {
                        objectName: "aboutRepoButton"
                        variant: "secondary"
                        iconName: "github"
                        text: qsTr("GitHub")
                        onClicked: backend.openRepo()
                    }
                    AppButton {
                        objectName: "aboutDonateButton"
                        variant: "secondary"
                        iconName: "heart"
                        text: qsTr("Support Dupster")
                        onClicked: backend.openDonate()
                    }
                }

                Rectangle {
                    Layout.fillWidth: true
                    implicitHeight: Math.max(48, authorText.implicitHeight + 24)
                    color: Theme.surfaceAlt
                    radius: Theme.radiusXl
                    Rectangle { width: parent.width; height: Theme.radiusXl; color: parent.color }
                    Rectangle { width: parent.width; height: 1; color: Theme.border }
                    Text {
                        id: authorText
                        objectName: "aboutAuthorLink"
                        anchors.centerIn: parent
                        width: parent.width - 40
                        horizontalAlignment: Text.AlignHCenter
                        wrapMode: Text.WordWrap
                        text: qsTr("An independent project by <a href=\"author\">Karim Zouine</a>, developed in his spare time.")
                        textFormat: Text.StyledText
                        linkColor: Theme.accent
                        font.family: Theme.font; font.pixelSize: Theme.textMd
                        color: Theme.textMuted
                        onLinkActivated: backend.openAuthor()
                        HoverHandler { cursorShape: parent.hoveredLink ? Qt.PointingHandCursor : Qt.ArrowCursor }
                    }
                }
            }
        }
    }
}
