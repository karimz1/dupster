import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts

Popup {
    id: dialog
    parent: Overlay.overlay
    anchors.centerIn: parent
    width: Math.min(600, parent.width - 24)
    height: Math.min(400, parent.height - 24)
    padding: 18
    modal: true
    focus: true
    property string summary: ""
    property string details: ""
    readonly property string unexpectedError: qsTr("An unexpected error occurred.")

    function openFor(message, technicalDetails) {
        summary = message || unexpectedError
        details = technicalDetails
        open()
    }

    onAboutToShow: detailsScroll.contentItem.contentY = 0
    Overlay.modal: Rectangle { color: Theme.overlay }
    background: Card { radius: Theme.radiusXl }

    contentItem: ColumnLayout {
        spacing: 12
        RowLayout {
            Layout.fillWidth: true
            Text {
                Layout.fillWidth: true
                text: qsTr("Error details")
                font.family: Theme.font; font.pixelSize: Theme.textBase
                font.weight: Font.DemiBold
                color: Theme.text
            }
            IconButton {
                iconName: "x"
                tip: qsTr("Close")
                onClicked: dialog.close()
            }
        }
        Text {
            Layout.fillWidth: true
            text: dialog.summary
            textFormat: Text.PlainText
            wrapMode: Text.Wrap
            font.family: Theme.font; font.pixelSize: Theme.textBase
            color: Theme.text
        }
        ScrollView {
            id: detailsScroll
            Layout.fillWidth: true
            Layout.fillHeight: true
            contentWidth: availableWidth
            TextArea {
                objectName: "errorDetailsText"
                text: dialog.details
                textFormat: TextEdit.PlainText
                readOnly: true
                selectByMouse: true
                wrapMode: TextEdit.Wrap
                font.family: Theme.font; font.pixelSize: Theme.textMd
                color: Theme.text
                background: Rectangle { color: Theme.surfaceAlt; radius: 8 }
            }
        }
        AppButton {
            objectName: "errorIssuesButton"
            Layout.alignment: Qt.AlignRight
            text: qsTr("Open GitHub Issues")
            variant: "ghost"
            trailingIcon: "external-link"
            onClicked: backend.openIssues()
        }
    }
}
