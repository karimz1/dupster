import QtQuick
import QtQuick.Layouts

// What to look for: file type, minimum size and hidden files. Used on the
// start screen and in the "Change filters" dialog on the results screen.
ColumnLayout {
    id: options
    property string kind: "all"
    property int minSizeIndex: 0
    property bool skipHidden: true
    property bool compact: false
    signal kindPicked(string kind)
    signal minSizePicked(int index)
    signal skipHiddenPicked(bool skip)
    spacing: compact ? 8 : 12

    readonly property var kinds: [
        { value: "all", label: qsTr("Everything"), icon: "files", kind: "other" },
        { value: "image", label: qsTr("Photos"), icon: "image", kind: "image" },
        { value: "video", label: qsTr("Videos"), icon: "film", kind: "video" },
        { value: "audio", label: qsTr("Music"), icon: "music", kind: "audio" },
        { value: "document", label: qsTr("Documents"), icon: "file-text", kind: "document" }
    ]

    Text {
        text: qsTr("What should Dupster look for?")
        font.family: Theme.font; font.pixelSize: Theme.textBase; font.weight: Font.DemiBold
        color: Theme.text
    }
    RowLayout {
        Layout.fillWidth: true
        spacing: 8
        Repeater {
            model: options.kinds
            delegate: Rectangle {
                id: tile
                required property var modelData
                objectName: "kindTile_" + modelData.value
                readonly property bool selected: options.kind === modelData.value
                Layout.fillWidth: true
                implicitHeight: options.compact ? 62 : 76
                radius: 14
                color: selected ? Theme.accentSoft : (tileMa.containsMouse ? Theme.surfaceHover : Theme.surfaceAlt)
                border.width: selected || activeFocus ? 2 : 1
                border.color: selected || activeFocus ? Theme.accent : Theme.border
                Behavior on color { ColorAnimation { duration: Theme.fast } }
                activeFocusOnTab: true
                Accessible.role: Accessible.RadioButton
                Accessible.name: modelData.label
                Accessible.checkable: true
                Accessible.checked: selected
                Accessible.onPressAction: options.kindPicked(modelData.value)
                Keys.onSpacePressed: options.kindPicked(modelData.value)
                Keys.onReturnPressed: options.kindPicked(modelData.value)
                ColumnLayout {
                    anchors.centerIn: parent
                    spacing: options.compact ? 4 : 7
                    Icon {
                        Layout.alignment: Qt.AlignHCenter
                        name: tile.modelData.icon
                        size: options.compact ? 20 : 22
                        color: tile.selected ? Theme.accent : Theme.kindColor(tile.modelData.kind)
                    }
                    Text {
                        Layout.alignment: Qt.AlignHCenter
                        text: tile.modelData.label
                        font.family: Theme.font; font.pixelSize: Theme.textMd
                        font.weight: tile.selected ? Font.DemiBold : Font.Medium
                        color: Theme.text
                    }
                }
                MouseArea {
                    id: tileMa
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: options.kindPicked(tile.modelData.value)
                }
            }
        }
    }
    Text {
        text: qsTr("Skip files smaller than")
        font.family: Theme.font; font.pixelSize: Theme.textBase; font.weight: Font.DemiBold
        color: Theme.text
        Layout.topMargin: options.compact ? 2 : 6
    }
    Segmented {
        objectName: "minSize"
        compact: true
        value: String(options.minSizeIndex)
        model: [
            { value: "0", label: qsTr("Any size") },
            { value: "1", label: "100 KB" },
            { value: "2", label: "1 MB" },
            { value: "3", label: "10 MB" }
        ]
        onActivated: (v) => options.minSizePicked(parseInt(v))
    }
    RowLayout {
        Layout.topMargin: options.compact ? 2 : 6
        spacing: 10
        CheckDot {
            objectName: "skipHiddenCheck"
            checked: options.skipHidden
            tone: Theme.accent
            onToggled: options.skipHiddenPicked(!options.skipHidden)
            activeFocusOnTab: true
            Accessible.role: Accessible.CheckBox
            Accessible.name: qsTr("Skip hidden files and app data")
            Accessible.checkable: true
            Accessible.checked: checked
            Accessible.onToggleAction: options.skipHiddenPicked(!options.skipHidden)
            Keys.onSpacePressed: options.skipHiddenPicked(!options.skipHidden)
            border.color: activeFocus ? Theme.accent : (hovered ? Theme.textSubtle : Theme.borderStrong)
        }
        Text {
            text: qsTr("Skip hidden files and app data")
            font.family: Theme.font; font.pixelSize: Theme.textBase; font.weight: Font.Medium
            color: Theme.text
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            MouseArea {
                anchors.fill: parent
                cursorShape: Qt.PointingHandCursor
                onClicked: options.skipHiddenPicked(!options.skipHidden)
            }
        }
        Badge { text: qsTr("Recommended"); tone: Theme.success }
    }
}
