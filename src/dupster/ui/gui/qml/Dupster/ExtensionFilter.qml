import QtQuick
import QtQuick.Controls.Basic

Button {
    id: filter
    objectName: "extensionFilter"
    property bool compact: false

    readonly property var selection: backend.filterExtensions
    readonly property var available: backend.groups.extensions
    readonly property bool custom: backend.filterKind === "custom"
    readonly property color foreground: custom ? Theme.accent : Theme.text
    readonly property string displayText: custom && selection.length > 0
        ? qsTr("Custom · %1").arg(selection.map(extensionLabel).join(", "))
        : qsTr("Extensions")
    function extensionLabel(extension) {
        return extension || qsTr("No extension")
    }

    visible: available.length > 0
    text: displayText
    onClicked: {
        if (menu.visible) menu.close()
        else menu.open()
    }

    implicitWidth: compact ? 34 : Math.min(220, implicitContentWidth + leftPadding + rightPadding)
    implicitHeight: 34
    leftPadding: 13
    rightPadding: 30
    font.family: Theme.font
    font.pixelSize: Theme.textMd
    font.weight: Font.Medium
    hoverEnabled: true
    Accessible.name: displayText
    ToolTip.visible: compact && hovered
    ToolTip.text: displayText

    HoverHandler { cursorShape: Qt.PointingHandCursor }
    contentItem: Text {
        visible: !filter.compact
        text: filter.displayText
        font: filter.font
        color: filter.foreground
        elide: Text.ElideRight
        verticalAlignment: Text.AlignVCenter
    }
    Icon {
        x: filter.compact ? (filter.width - width) / 2 : filter.width - width - 10
        y: (filter.height - height) / 2
        name: filter.compact ? "file-text" : "chevron-down"
        size: 15
        color: filter.foreground
    }
    background: Rectangle {
        radius: 17
        color: filter.custom ? Theme.accentSoft : (filter.hovered ? Theme.surfaceHover : Theme.surface)
        border.color: filter.custom || filter.visualFocus ? Theme.accent : Theme.border
    }

    Popup {
        id: menu
        property bool opensAbove: false
        property real maxMenuHeight: 260
        onAboutToShow: {
            const overlay = Overlay.overlay
            if (!overlay) return
            const top = filter.mapToItem(overlay, 0, 0).y
            const above = Math.max(0, top - margins - 6)
            const below = Math.max(0, overlay.height - top - filter.height - margins - 6)
            const preferred = Math.min(options.count * 36 + topPadding + bottomPadding, 260)
            opensAbove = below < preferred && above > below
            maxMenuHeight = opensAbove ? above : below
        }
        y: opensAbove ? -height - 6 : filter.height + 6
        width: Math.max(filter.width, 180)
        height: Math.min(options.count * 36 + topPadding + bottomPadding, 260, maxMenuHeight)
        padding: 6
        margins: 8
        focus: true
        closePolicy: Popup.CloseOnEscape | Popup.CloseOnPressOutsideParent
        background: Card { radius: 14; shadowStrength: 1.4 }
        contentItem: ListView {
            id: options
            clip: true
            focus: true
            model: ["all"].concat(filter.available)
            ScrollBar.vertical: AppScrollBar { }
            Keys.onReturnPressed: if (currentItem) currentItem.clicked()
            Keys.onSpacePressed: if (currentItem) currentItem.clicked()

            delegate: CheckDelegate {
                id: option
                required property string modelData
                readonly property bool isAll: modelData === "all"
                objectName: "extensionOption_" + modelData
                width: options.width
                height: 36
                leftPadding: 10
                rightPadding: 36
                text: isAll ? qsTr("All extensions") : filter.extensionLabel(modelData)
                checked: isAll ? filter.selection.length === filter.available.length : filter.selection.includes(modelData)
                nextCheckState: () => checkState
                highlighted: ListView.isCurrentItem && options.activeFocus
                hoverEnabled: true
                onClicked: {
                    if (isAll) backend.toggleAllFilterExtensions()
                    else backend.toggleFilterExtension(modelData)
                }

                contentItem: Text {
                    text: option.text
                    font: filter.font
                    color: option.checked ? Theme.accent : Theme.text
                    elide: Text.ElideRight
                    verticalAlignment: Text.AlignVCenter
                }
                indicator: Rectangle {
                    x: option.width - width - 10
                    y: (option.height - height) / 2
                    width: 18; height: 18; radius: 5
                    color: option.checked ? Theme.accent : Theme.surface
                    border.color: option.checked ? Theme.accent : Theme.borderStrong
                    Icon {
                        anchors.centerIn: parent
                        visible: option.checked
                        name: "check"
                        size: 13
                        color: Theme.textOnAccent
                    }
                }
                background: Rectangle {
                    radius: 8
                    color: option.highlighted || option.hovered || option.visualFocus ? Theme.surfaceHover : "transparent"
                }
            }
        }
    }
}
