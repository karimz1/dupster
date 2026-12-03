import QtQuick
import QtQuick.Layouts

Rectangle {
    id: toast
    property string message: ""
    property string tone: "info"
    width: Math.min(560, row.implicitWidth + 40)
    height: 48
    radius: 14
    color: Theme.dark ? "#E9EDF5" : "#111827"
    opacity: 0
    visible: opacity > 0
    property bool shown: false
    transform: Translate { y: toast.shown ? 0 : 16; Behavior on y { NumberAnimation { duration: Theme.normal; easing.type: Easing.OutCubic } } }
    Behavior on opacity { NumberAnimation { duration: Theme.normal } }

    function show(text, kind) {
        message = text
        tone = kind || "info"
        shown = true
        opacity = 1
        timer.restart()
    }
    Timer {
        id: timer
        interval: 3600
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
    }
}
