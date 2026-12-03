import QtQuick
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
            trailingIcon: "external-link"
            implicitHeight: 36
            onClicked: banner.u.openReleasePage()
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
}
