import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts

Button {
    id: control
    // "primary", "secondary", "ghost", "danger" or "soft"
    property string variant: "primary"
    property string iconName: ""
    property string trailingIcon: ""
    property bool large: false

    readonly property color fg: {
        if (!enabled) return Theme.textSubtle
        switch (variant) {
        case "primary": return Theme.textOnAccent
        case "danger": return "#FFFFFF"
        case "soft": return Theme.accent
        default: return Theme.text
        }
    }
    readonly property color base: {
        switch (variant) {
        case "primary": return enabled ? Theme.accent : Theme.surfaceHover
        case "danger": return enabled ? Theme.danger : Theme.surfaceHover
        case "secondary": return Theme.surface
        case "soft": return Theme.accentSoft
        default: return "transparent"
        }
    }
    readonly property color hoverColor: {
        switch (variant) {
        case "primary": return Theme.accentHover
        case "danger": return Theme.dangerHover
        case "soft": return Qt.darker(Theme.accentSoft, Theme.dark ? 0.8 : 1.04)
        default: return Theme.surfaceHover
        }
    }

    implicitHeight: large ? 48 : 40
    leftPadding: large ? 22 : 16
    rightPadding: large ? 22 : 16
    font.family: Theme.font
    font.pixelSize: large ? Theme.textLg : Theme.textBase
    font.weight: Font.DemiBold
    hoverEnabled: true
    focusPolicy: Qt.StrongFocus

    HoverHandler { cursorShape: Qt.PointingHandCursor }

    contentItem: RowLayout {
        spacing: 8
        Icon {
            visible: control.iconName !== ""
            name: control.iconName
            color: control.fg
            size: control.large ? 20 : 18
            Layout.alignment: Qt.AlignVCenter
        }
        Text {
            text: control.text
            visible: text !== ""
            font: control.font
            color: control.fg
            elide: Text.ElideRight
            Layout.alignment: Qt.AlignVCenter
            Layout.fillWidth: true
            horizontalAlignment: Text.AlignHCenter
        }
        Icon {
            visible: control.trailingIcon !== ""
            name: control.trailingIcon
            color: control.fg
            size: 16
            Layout.alignment: Qt.AlignVCenter
        }
    }

    background: Rectangle {
        radius: control.large ? 14 : 11
        color: control.down ? Qt.darker(control.hoverColor, 1.06)
             : (control.hovered && control.enabled ? control.hoverColor : control.base)
        border.width: control.variant === "secondary" ? 1 : 0
        border.color: control.hovered ? Theme.borderStrong : Theme.border
        scale: control.down ? 0.98 : 1.0
        Behavior on color { ColorAnimation { duration: Theme.fast } }
        Behavior on scale { NumberAnimation { duration: Theme.fast; easing.type: Easing.OutCubic } }
        Rectangle {
            anchors.fill: parent
            anchors.margins: -3
            radius: parent.radius + 3
            color: "transparent"
            border.width: 2
            border.color: Theme.accent
            opacity: control.visualFocus ? 0.6 : 0
        }
    }
}
