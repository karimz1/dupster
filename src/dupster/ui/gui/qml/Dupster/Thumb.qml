import QtQuick
import QtQuick.Effects

// Rounded thumbnail: the picture for images, a tinted file-type tile otherwise.
Item {
    id: thumb
    property string url: ""
    property bool isImage: false
    property string kind: "other"
    property int radius: 10
    property int iconSize: Math.max(16, Math.min(width, height) * 0.36)
    property bool fit: false
    readonly property bool loaded: img.status === Image.Ready

    Rectangle {
        anchors.fill: parent
        radius: thumb.radius
        color: Theme.surfaceAlt
        visible: !thumb.isImage || !thumb.loaded
    }
    Rectangle {
        anchors.fill: parent
        radius: thumb.radius
        color: Theme.kindSoft(thumb.kind)
        visible: !thumb.isImage || !thumb.loaded
        Icon {
            anchors.centerIn: parent
            name: Theme.kindIcon(thumb.kind)
            size: thumb.iconSize
            color: Theme.kindColor(thumb.kind)
        }
    }

    Image {
        id: img
        anchors.fill: parent
        visible: false
        // Avoid requesting thumbnails from paths that are being moved to the Trash.
        source: thumb.isImage && backend.page === "results" && !backend.removing ? thumb.url : ""
        asynchronous: true
        cache: true
        fillMode: thumb.fit ? Image.PreserveAspectFit : Image.PreserveAspectCrop
        sourceSize.width: Math.min(1600, Math.ceil(thumb.width * 2))
        sourceSize.height: Math.min(1600, Math.ceil(thumb.height * 2))
        smooth: true
        mipmap: true
    }
    Item {
        id: mask
        anchors.fill: parent
        layer.enabled: true
        visible: false
        Rectangle {
            anchors.centerIn: parent
            width: thumb.fit ? img.paintedWidth : parent.width
            height: thumb.fit ? img.paintedHeight : parent.height
            radius: thumb.radius
            color: "black"
        }
    }
    MultiEffect {
        anchors.fill: parent
        source: img
        visible: thumb.isImage && thumb.loaded
        maskEnabled: true
        maskSource: mask
        maskThresholdMin: 0.5
        maskSpreadAtMin: 1.0
        opacity: thumb.loaded ? 1 : 0
        Behavior on opacity { NumberAnimation { duration: Theme.normal } }
    }
}
