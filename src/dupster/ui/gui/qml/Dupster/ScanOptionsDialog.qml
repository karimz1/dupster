import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts

// Change the filters of the shown results and scan the same folder again.
Popup {
    id: dialog
    parent: Overlay.overlay
    anchors.centerIn: parent
    width: Math.min(620, parent ? parent.width - 48 : 620)
    modal: true
    focus: true
    padding: 0
    closePolicy: Popup.CloseOnEscape | Popup.CloseOnPressOutside
    signal applyRequested(string kind, int minSizeIndex, bool skipHidden)

    property string kind: "all"
    property int minSizeIndex: 0
    property bool skipHidden: true
    readonly property bool changed: kind !== backend.appliedSetup.kind
                                    || minSizeIndex !== backend.appliedSetup.minSizeIndex
                                    || skipHidden !== backend.appliedSetup.skipHidden

    onAboutToShow: {
        kind = backend.appliedSetup.kind || "all"
        minSizeIndex = backend.appliedSetup.minSizeIndex || 0
        skipHidden = backend.appliedSetup.skipHidden !== false
    }

    Overlay.modal: Rectangle { color: Theme.overlay }
    background: Card { radius: Theme.radiusXl; shadowStrength: 2.2 }

    contentItem: ColumnLayout {
        spacing: 0
        ColumnLayout {
            Layout.margins: 26
            spacing: 14
            RowLayout {
                spacing: 12
                Rectangle {
                    width: 44; height: 44; radius: 14
                    color: Theme.accentSoft
                    Icon { anchors.centerIn: parent; name: "sliders-horizontal"; size: 22; color: Theme.accent }
                }
                ColumnLayout {
                    spacing: 2
                    Layout.fillWidth: true
                    Text {
                        text: qsTr("Change filters")
                        font.family: Theme.font; font.pixelSize: Theme.textXl; font.weight: Font.Bold
                        color: Theme.text
                    }
                    Text {
                        Layout.fillWidth: true
                        text: qsTr("Dupster scans %1 again with these settings.").arg(backend.appliedSetup.folderDisplay || "")
                        font.family: Theme.font; font.pixelSize: Theme.textMd
                        color: Theme.textMuted
                        elide: Text.ElideMiddle
                    }
                }
            }
            ScanOptions {
                objectName: "dialogOptions"
                Layout.fillWidth: true
                kind: dialog.kind
                minSizeIndex: dialog.minSizeIndex
                skipHidden: dialog.skipHidden
                onKindPicked: (k) => dialog.kind = k
                onMinSizePicked: (i) => dialog.minSizeIndex = i
                onSkipHiddenPicked: (v) => dialog.skipHidden = v
            }
        }
        Rectangle {
            Layout.fillWidth: true
            implicitHeight: 72
            color: Theme.surfaceAlt
            radius: Theme.radiusXl
            Rectangle { width: parent.width; height: Theme.radiusXl; color: parent.color }
            Rectangle { width: parent.width; height: 1; color: Theme.border }
            RowLayout {
                anchors.fill: parent
                anchors.leftMargin: 26
                anchors.rightMargin: 20
                spacing: 10
                Item { Layout.fillWidth: true }
                AppButton {
                    objectName: "filtersCancelButton"
                    variant: "secondary"
                    text: qsTr("Cancel")
                    onClicked: dialog.close()
                }
                AppButton {
                    objectName: "filtersApplyButton"
                    enabled: dialog.changed
                    text: qsTr("Scan with these filters")
                    iconName: "rotate-ccw"
                    onClicked: {
                        dialog.close()
                        dialog.applyRequested(dialog.kind, dialog.minSizeIndex, dialog.skipHidden)
                    }
                }
            }
        }
    }
}
