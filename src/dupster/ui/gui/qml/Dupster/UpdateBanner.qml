import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts

// Slim, dismissible strip shown when GitHub has a newer stable release.
Rectangle {
    id: banner
    readonly property var u: backend.updater
    visible: u.bannerVisible
    implicitHeight: visible ? 52 : 0
    radius: 14
    color: Theme.surface
    border.width: 1
    border.color: Qt.rgba(Theme.success.r, Theme.success.g, Theme.success.b, 0.35)

    RowLayout {
        anchors.fill: parent
        anchors.leftMargin: 10
        anchors.rightMargin: 8
        spacing: 12
        Rectangle {
            width: 34; height: 34; radius: 10
            color: Theme.successSoft
            Icon { anchors.centerIn: parent; name: "circle-arrow-up"; size: 18; color: Theme.success }
        }
        Text {
            objectName: "updateBannerText"
            text: banner.u.state === "installing"
                  ? qsTr("Downloading Dupster %1 …").arg(banner.u.latestVersion)
                  : qsTr("Update available: Dupster %1").arg(banner.u.latestVersion)
            font.family: Theme.font; font.pixelSize: Theme.textBase; font.weight: Font.DemiBold
            color: Theme.text
        }
        Text {
            text: qsTr("You have %1.").arg(banner.u.currentVersion)
            font.family: Theme.font; font.pixelSize: Theme.textMd
            color: Theme.textMuted
            Layout.fillWidth: true
            elide: Text.ElideRight
        }
        AppButton {
            objectName: "updateNotesButton"
            variant: "ghost"
            text: qsTr("What's new")
            implicitHeight: 36
            onClicked: {
                if (banner.u.releaseNotes)
                    releaseNotes.open()
                else
                    banner.u.openReleasePage()
            }
        }
        AppButton {
            objectName: "updateInstallButton"
            variant: "primary"
            implicitHeight: 36
            enabled: banner.u.state !== "installing"
            iconName: banner.u.canSelfUpdate ? "download" : "external-link"
            text: banner.u.canSelfUpdate ? qsTr("Update now") : qsTr("Get the update")
            onClicked: banner.u.install()
        }
        IconButton {
            objectName: "updateDismissButton"
            iconName: "x"
            tip: qsTr("Not now")
            implicitWidth: 34; implicitHeight: 34
            onClicked: banner.u.dismiss()
        }
    }

    Popup {
        id: releaseNotes
        objectName: "updateNotesDialog"
        parent: Overlay.overlay
        anchors.centerIn: parent
        width: Math.min(640, parent.width - 24)
        height: Math.min(480, parent.height - 24)
        modal: true
        focus: true
        onAboutToShow: notesScroll.contentItem.contentY = 0
        Overlay.modal: Rectangle { color: Theme.overlay }
        background: Card { radius: Theme.radiusXl }

        contentItem: ColumnLayout {
            spacing: 12
            RowLayout {
                Layout.fillWidth: true
                Text {
                    Layout.fillWidth: true
                    text: qsTr("What's new") + " · Dupster " + banner.u.latestVersion
                    elide: Text.ElideRight
                    font.family: Theme.font; font.pixelSize: Theme.textBase
                    font.weight: Font.DemiBold
                    color: Theme.text
                }
                IconButton {
                    iconName: "x"
                    tip: qsTr("Close")
                    onClicked: releaseNotes.close()
                }
            }
            ScrollView {
                id: notesScroll
                Layout.fillWidth: true
                Layout.fillHeight: true
                contentWidth: availableWidth
                TextArea {
                    objectName: "updateNotesText"
                    text: banner.u.releaseNotes
                    textFormat: TextEdit.PlainText
                    readOnly: true
                    selectByMouse: true
                    wrapMode: TextEdit.Wrap
                    font.family: Theme.font; font.pixelSize: Theme.textBase
                    color: Theme.text
                }
            }
            AppButton {
                Layout.alignment: Qt.AlignRight
                text: "GitHub"
                trailingIcon: "external-link"
                variant: "ghost"
                onClicked: banner.u.openReleasePage()
            }
        }
    }
}
