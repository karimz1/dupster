import QtQuick
import QtQuick.Layouts

Rectangle {
    id: toast
    property string message: ""
    property string tone: "info"
    property string action: ""      // backend slot an "Undo" button calls
    property var detailsAction: null
    readonly property color foreground: Theme.dark ? "#111827" : "#F3F5F9"
    objectName: "toast"
    width: Math.min(620, parent.width - 32, row.implicitWidth + 32)
    height: Math.max(48, row.implicitHeight + 16)
    radius: 14
    color: Theme.dark ? "#E9EDF5" : "#111827"
    opacity: 0
    visible: opacity > 0
    property bool shown: false
    transform: Translate { y: toast.shown ? 0 : 16; Behavior on y { NumberAnimation { duration: Theme.normal; easing.type: Easing.OutCubic } } }
    Behavior on opacity { NumberAnimation { duration: Theme.normal } }

    function show(text, kind, actionSlot, showDetails) {
        message = text
        tone = kind || "info"
        action = actionSlot || ""
        detailsAction = showDetails || null
        shown = true
        opacity = 1
        timer.restart()
    }
    function dismiss() {
        timer.stop()
        shown = false
        opacity = 0
    }
    Timer {
        id: timer
        interval: toast.action !== "" || toast.detailsAction || messageText.lineCount > 1 ? 12000 : 8000
        onTriggered: toast.dismiss()
    }
    RowLayout {
        id: row
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.verticalCenter: parent.verticalCenter
        anchors.leftMargin: 16
        anchors.rightMargin: 16
        spacing: 10
        Icon {
            name: toast.tone === "error" ? "triangle-alert" : "info"
            size: 18
            color: toast.tone === "error" ? "#F87171" : Theme.accentStrong
        }
        Text {
            id: messageText
            objectName: "toastMessage"
            Layout.fillWidth: true
            text: toast.message
            textFormat: Text.PlainText
            wrapMode: Text.Wrap
            font.family: Theme.font
            font.pixelSize: Theme.textBase
            font.weight: Font.Medium
            color: toast.foreground
        }
        Text {
            objectName: "toastUndo"
            visible: toast.action !== ""
            text: qsTr("Undo")
            font.family: Theme.font; font.pixelSize: Theme.textBase; font.weight: Font.Bold
            color: Theme.dark ? "#0284C7" : "#38BDF8"
            leftPadding: 6
            MouseArea {
                anchors.fill: parent
                anchors.margins: -8
                enabled: toast.shown
                cursorShape: Qt.PointingHandCursor
                onClicked: {
                    const slot = toast.action
                    toast.dismiss()
                    if (slot !== "") backend[slot]()
                }
            }
        }
        AppButton {
            objectName: "toastErrorDetails"
            visible: !!toast.detailsAction
            enabled: toast.shown
            text: qsTr("Details")
            variant: "soft"
            implicitHeight: 32
            onClicked: {
                const showDetails = toast.detailsAction
                toast.dismiss()
                showDetails()
            }
        }
        IconButton {
            objectName: "toastClose"
            implicitWidth: 32
            implicitHeight: 32
            iconColor: toast.foreground
            enabled: toast.shown
            tip: qsTr("Close notification")
            Accessible.name: tip
            onClicked: toast.dismiss()
        }
    }
}
