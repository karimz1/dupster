import QtQuick
import QtQuick.Layouts

Rectangle {
    id: toast
    property string message: ""
    property string tone: "info"
    property string action: ""      // backend slot an "Undo" button calls
    objectName: "toast"
    width: Math.min(620, row.implicitWidth + 40)
    height: 48
    radius: 14
    color: Theme.dark ? "#E9EDF5" : "#111827"
    opacity: 0
    visible: opacity > 0
    property bool shown: false
    transform: Translate { y: toast.shown ? 0 : 16; Behavior on y { NumberAnimation { duration: Theme.normal; easing.type: Easing.OutCubic } } }
    Behavior on opacity { NumberAnimation { duration: Theme.normal } }

    function show(text, kind, actionSlot) {
        message = text
        tone = kind || "info"
        action = actionSlot || ""
        shown = true
        opacity = 1
        timer.restart()
    }
    Timer {
        id: timer
        interval: toast.action !== "" ? 6000 : 3600
        onTriggered: { toast.shown = false; toast.opacity = 0 }
    }
    RowLayout {
        id: row
        anchors.centerIn: parent
        spacing: 10
        Icon {
            name: toast.tone === "error" ? "triangle-alert" : "info"
            size: 18
            color: toast.tone === "error" ? "#F87171" : Theme.accentStrong
        }
        Text {
            text: toast.message
            font.family: Theme.font
            font.pixelSize: Theme.textBase
            font.weight: Font.Medium
            color: Theme.dark ? "#111827" : "#F3F5F9"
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
                cursorShape: Qt.PointingHandCursor
                onClicked: {
                    if (toast.action !== "") backend[toast.action]()
                    toast.action = ""
                    toast.shown = false; toast.opacity = 0
                }
            }
        }
    }
}
