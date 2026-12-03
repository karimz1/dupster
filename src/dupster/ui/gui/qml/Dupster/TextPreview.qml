import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts

// A light, read-only look at the start of a text or code file.
Rectangle {
    id: box
    property string path: ""
    readonly property var info: path !== "" ? backend.textPreview(path) : ({})
    radius: 10
    color: Theme.surface
    border.width: 1
    border.color: Theme.border
    clip: true

    ScrollView {
        id: scroller
        anchors.fill: parent
        anchors.margins: 1
        anchors.bottomMargin: more.visible ? more.height : 1
        contentWidth: availableWidth
        TextArea {
            objectName: "textPreviewArea"
            readOnly: true
            selectByMouse: true
            wrapMode: TextEdit.WrapAnywhere
            text: box.info.text || ""
            font.family: "monospace"
            font.pixelSize: Theme.textSm
            color: Theme.text
            leftPadding: 12; rightPadding: 12; topPadding: 10; bottomPadding: 10
            background: null
        }
    }
    Rectangle {
        id: more
        visible: !!box.info.truncated
        anchors.bottom: parent.bottom
        width: parent.width
        height: 26
        color: Theme.surfaceAlt
        radius: 10
        Text {
            anchors.centerIn: parent
            text: qsTr("Showing the beginning of the file")
            font.family: Theme.font; font.pixelSize: Theme.textXs
            color: Theme.textMuted
        }
    }
}
