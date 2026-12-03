pragma Singleton
import QtQuick

QtObject {
    id: theme

    // "system", "light" or "dark". The backend persists the choice.
    property string mode: "system"
    readonly property bool dark: mode === "dark"
        || (mode === "system" && Qt.styleHints.colorScheme === Qt.ColorScheme.Dark)

    // Surfaces
    readonly property color bg: dark ? "#0B0E14" : "#F3F5F9"
    readonly property color bgGlow: dark ? "#10202A" : "#E6F4FB"
    readonly property color surface: dark ? "#131821" : "#FFFFFF"
    readonly property color surfaceAlt: dark ? "#181E29" : "#F7F9FC"
    readonly property color surfaceHover: dark ? "#1E2532" : "#EEF2F8"
    readonly property color surfaceSunken: dark ? "#0F131A" : "#EEF1F6"
    readonly property color border: dark ? "#232B39" : "#E3E8EF"
    readonly property color borderStrong: dark ? "#2F394A" : "#CDD5E0"
    readonly property color overlay: dark ? Qt.rgba(0, 0, 0, 0.62) : Qt.rgba(0.06, 0.09, 0.16, 0.42)
    readonly property color shadow: dark ? Qt.rgba(0, 0, 0, 0.55) : Qt.rgba(0.10, 0.16, 0.28, 0.13)

    // Text
    readonly property color text: dark ? "#E9EDF5" : "#111827"
    readonly property color textMuted: dark ? "#98A2B5" : "#556072"
    readonly property color textSubtle: dark ? "#667085" : "#8792A5"

    // Brand: the cyan to emerald of the Dupster logo
    readonly property color accent: dark ? "#38BDF8" : "#0284C7"
    readonly property color accentHover: dark ? "#5CCBFA" : "#0272AB"
    readonly property color accentStrong: "#0EA5E9"
    readonly property color accent2: "#34D399"
    readonly property color accentSoft: dark ? Qt.rgba(0.22, 0.74, 0.97, 0.14) : "#E3F3FC"
    readonly property color textOnAccent: dark ? "#04131D" : "#FFFFFF"

    readonly property color success: dark ? "#34D399" : "#059669"
    readonly property color successSoft: dark ? Qt.rgba(0.20, 0.83, 0.60, 0.14) : "#DDF7EC"
    readonly property color danger: dark ? "#F87171" : "#DC2626"
    readonly property color dangerHover: dark ? "#FA8A8A" : "#B91C1C"
    readonly property color dangerSoft: dark ? Qt.rgba(0.97, 0.44, 0.44, 0.14) : "#FDE7E7"
    readonly property color warning: dark ? "#FBBF24" : "#B45309"
    readonly property color warningSoft: dark ? Qt.rgba(0.98, 0.75, 0.14, 0.14) : "#FEF3C7"

    // Shape
    readonly property int radiusSm: 8
    readonly property int radiusMd: 12
    readonly property int radiusLg: 16
    readonly property int radiusXl: 22

    // Type scale (pixels)
    readonly property string font: "Inter"
    readonly property int textXs: 11
    readonly property int textSm: 12
    readonly property int textMd: 13
    readonly property int textBase: 14
    readonly property int textLg: 16
    readonly property int textXl: 20
    readonly property int text2xl: 26
    readonly property int text3xl: 34

    readonly property int fast: 140
    readonly property int normal: 220

    function kindColor(kind) {
        switch (kind) {
        case "image": return dark ? "#C084FC" : "#9333EA"
        case "video": return dark ? "#FB923C" : "#EA580C"
        case "audio": return dark ? "#22D3EE" : "#0891B2"
        case "document": return dark ? "#60A5FA" : "#2563EB"
        case "archive": return dark ? "#FBBF24" : "#D97706"
        default: return dark ? "#94A3B8" : "#64748B"
        }
    }
    function kindSoft(kind) {
        var c = Qt.color(kindColor(kind))
        return Qt.rgba(c.r, c.g, c.b, dark ? 0.16 : 0.11)
    }
    function kindIcon(kind) {
        switch (kind) {
        case "image": return "image"
        case "video": return "film"
        case "audio": return "music"
        case "document": return "file-text"
        case "archive": return "archive"
        default: return "file"
        }
    }
    function kindLabel(kind) {
        switch (kind) {
        case "image": return qsTr("Image")
        case "video": return qsTr("Video")
        case "audio": return qsTr("Music")
        case "document": return qsTr("Document")
        case "archive": return qsTr("Archive")
        default: return qsTr("File")
        }
    }
    function hex(c) {
        // Colour as "aarrggbb" without '#', for image://icons URLs.
        var s = c.toString()
        return s.length === 7 ? "ff" + s.substring(1) : s.substring(1)
    }
}
