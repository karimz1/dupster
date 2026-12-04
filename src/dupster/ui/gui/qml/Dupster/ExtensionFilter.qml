import QtQuick
import QtQuick.Controls.Basic

ComboBox {
    id: filter
    objectName: "extensionFilter"

    readonly property bool custom: backend.filterKind === "custom"
    readonly property color foreground: custom ? Theme.accent : Theme.text
    function extensionLabel(extension) {
        return extension || qsTr("No extension")
    }

    visible: backend.groups.extensions.length > 0 || custom
    model: [{ value: "all", label: qsTr("All extensions") }].concat(
        backend.groups.extensions.map(extension => ({ value: extension, label: extensionLabel(extension) })))
    textRole: "label"
    valueRole: "value"
    currentIndex: indexOfValue(backend.filterExtension)
    displayText: custom ? qsTr("Custom · %1").arg(extensionLabel(backend.filterExtension)) : qsTr("Extensions")
    onActivated: (index) => backend.setFilterExtension(valueAt(index))

    implicitWidth: Math.min(220, implicitContentWidth + leftPadding + rightPadding)
    implicitHeight: 34
    leftPadding: 13
    rightPadding: 30
    font.family: Theme.font
    font.pixelSize: Theme.textMd
    font.weight: Font.Medium
    hoverEnabled: true
    Accessible.name: displayText

    HoverHandler { cursorShape: Qt.PointingHandCursor }
    contentItem: Text {
        text: filter.displayText
        font: filter.font
        color: filter.foreground
        elide: Text.ElideRight
        verticalAlignment: Text.AlignVCenter
    }
    indicator: Icon {
        x: filter.width - width - 10
        y: (filter.height - height) / 2
        name: "chevron-down"
        size: 15
        color: filter.foreground
    }
    background: Rectangle {
        radius: 17
        color: filter.custom ? Theme.accentSoft : (filter.hovered ? Theme.surfaceHover : Theme.surface)
        border.color: filter.custom || filter.visualFocus ? Theme.accent : Theme.border
    }

    delegate: ItemDelegate {
        id: option
        required property int index
        required property var modelData
        objectName: "extensionOption_" + modelData.value
        width: filter.popup.availableWidth
        height: 36
        text: modelData.label
        highlighted: index === filter.highlightedIndex
        hoverEnabled: true
        contentItem: Text {
            text: option.text
            font: filter.font
            color: option.index === filter.currentIndex ? Theme.accent : Theme.text
            elide: Text.ElideRight
            verticalAlignment: Text.AlignVCenter
        }
        background: Rectangle {
            radius: 8
            color: option.highlighted || option.hovered ? Theme.surfaceHover : "transparent"
        }
    }

    popup: Popup {
        y: filter.height + 6
        width: Math.max(filter.width, 180)
        height: Math.min(filter.count * 36 + topPadding + bottomPadding, 260)
        padding: 6
        margins: 8
        background: Card { radius: 14; shadowStrength: 1.4 }
        contentItem: ListView {
            clip: true
            model: filter.popup.visible ? filter.delegateModel : null
            currentIndex: filter.highlightedIndex
            ScrollBar.vertical: AppScrollBar { }
        }
    }
}
