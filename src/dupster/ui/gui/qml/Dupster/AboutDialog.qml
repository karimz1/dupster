import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts

Popup {
    id: dialog
    parent: Overlay.overlay
    anchors.centerIn: parent
    width: 500
    modal: true
    focus: true
    padding: 0
    closePolicy: Popup.CloseOnEscape | Popup.CloseOnPressOutside
    readonly property var u: backend.updater

    Overlay.modal: Rectangle { color: Theme.overlay }
    enter: Transition {
        ParallelAnimation {
            NumberAnimation { property: "opacity"; from: 0; to: 1; duration: Theme.normal }
            NumberAnimation { property: "scale"; from: 0.95; to: 1; duration: Theme.normal; easing.type: Easing.OutCubic }
        }
    }
    exit: Transition { NumberAnimation { property: "opacity"; to: 0; duration: Theme.fast } }
    background: Card { radius: Theme.radiusXl; shadowStrength: 2.2 }

    contentItem: ColumnLayout {
        spacing: 0
        ColumnLayout {
            Layout.fillWidth: true
            Layout.margins: 28
            spacing: 0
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
                Item { Layout.fillWidth: true }
                IconButton { iconName: "x"; tip: qsTr("Close"); onClicked: dialog.close() }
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
            RowLayout {
                Layout.topMargin: 18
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

            Rectangle { Layout.fillWidth: true; Layout.topMargin: 22; height: 1; color: Theme.border }

            Text {
                Layout.topMargin: 18
                text: qsTr("Language")
                font.family: Theme.font; font.pixelSize: Theme.textBase; font.weight: Font.DemiBold
                color: Theme.text
            }
            Segmented {
                objectName: "languagePicker"
                Layout.topMargin: 10
                compact: true
                value: backend.language
                model: backend.languages
                onActivated: (v) => backend.setLanguage(v)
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
                    text: qsTr("Check for updates when Dupster starts")
                    font.family: Theme.font; font.pixelSize: Theme.textBase
                    color: Theme.text
                    MouseArea { anchors.fill: parent; onClicked: dialog.u.setEnabled(!dialog.u.enabled) }
                }
            }
            RowLayout {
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
                        case "available": return qsTr("Dupster %1 is available.").arg(dialog.u.latestVersion)
                        case "installing": return qsTr("Downloading the update …")
                        default: return qsTr("Only the version number is checked on GitHub. Nothing else is sent.")
                        }
                    }
                    wrapMode: Text.WordWrap
                    font.family: Theme.font; font.pixelSize: Theme.textMd
                    color: dialog.u.state === "available" ? Theme.success : Theme.textMuted
                }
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
