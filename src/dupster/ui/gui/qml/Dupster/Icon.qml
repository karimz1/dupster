import QtQuick

Item {
    id: icon
    property string name: "file"
    property color color: Theme.text
    property int size: 20
    implicitWidth: size
    implicitHeight: size
    width: size
    height: size

    Image {
        anchors.fill: parent
        sourceSize: Qt.size(icon.size * 2, icon.size * 2)
        source: "image://icons/" + icon.name + "?" + Theme.hex(icon.color)
        smooth: true
        mipmap: true
        cache: true
    }
}
