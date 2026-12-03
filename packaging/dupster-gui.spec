# PyInstaller spec for the Dupster desktop app. Run it through tools/build_gui.py.
# -*- mode: python -*-
import os
import re
import sys
from pathlib import Path

ROOT = Path(SPECPATH).resolve().parent  # noqa: F821 (SPECPATH is set by PyInstaller)
GUI = ROOT / "src" / "dupster" / "ui" / "gui"
ICONS = ROOT / "packaging" / "icons"
ONEFILE = os.environ.get("DUPSTER_ONEFILE") == "1"
NAME = os.environ.get("DUPSTER_NAME", "Dupster")
VERSION = os.environ.get("DUPSTER_VERSION", "0.0.0")
VERSION_FILE = os.environ.get("DUPSTER_VERSION_FILE") or None
# macOS wants a plain number for the bundle version ("0.2.0", not "0.2.0-rc.1").
SHORT_VERSION = (re.match(r"\d+\.\d+\.\d+", VERSION) or re.match(".*", "0.0.0")).group(0)

datas = [
    (str(GUI / "qml"), "dupster/ui/gui/qml"),
    (str(GUI / "assets"), "dupster/ui/gui/assets"),
    (str(GUI / "i18n"), "dupster/ui/gui/i18n"),
]

# Qt ships many QML modules and styles Dupster never loads. Leaving them out
# saves tens of megabytes without changing what the app can do.
UNUSED = re.compile(
    r"[\\/](qml[\\/](Qt3D|QtQuick3D|QtWebEngine|QtWebView|QtWebChannel|QtMultimedia|QtCharts"
    r"|QtGraphs|QtDataVisualization|QtLocation|QtPositioning|QtSensors|QtScxml|QtRemoteObjects"
    r"|QtTest|QtTextToSpeech|QtSpatialAudio|QtQuickUltralite|QtInsightTracker|QtNetworkAuth)"
    r"|qml[\\/]QtQuick[\\/](VirtualKeyboard|Scene3D|Scene2D|Pdf|Particles|Timeline|NativeStyle"
    r"|LocalStorage)|qml[\\/]QtQml[\\/]DesignSupport"
    r"|qml[\\/]QtQuick[\\/]Controls[\\/](Material|Universal|Imagine|FluentWinUI3|Fusion|iOS|macOS"
    r"|Windows|Native)"
    r"|qml[\\/]QtQuick[\\/]Dialogs[\\/]quickimpl[\\/]qml[\\/]\+"
    r"|qml[\\/]Qt[\\/]labs[\\/](StyleKit|platform|wavefrontmesh|animation|synchronizer|sharedimage)"
    r"|qml[\\/]QtWayland[\\/]Compositor"
    r"|translations[\\/](?!qt(base|declarative)?_(de|en|zh_CN)\.qm)"
    r"|plugins[\\/]platformthemes[\\/][^\\/]*gtk3|plugins[\\/](sqldrivers|designer|qmltooling|position"
    r"|sensors|webview|multimedia|virtualkeyboard|canbus|scxmldatamodel|renderers|sceneparsers"
    r"|geometryloaders|texttospeech))",
    re.IGNORECASE,
)
UNUSED_LIBS = re.compile(
    r"(Qt6?(Pdf|Quick3D|3D|WebEngine|Multimedia|Charts|Graphs|DataVisualization|Location"
    r"|Positioning|Sensors|Scxml|RemoteObjects|VirtualKeyboard|Designer|Help|Test|QuickTest"
    r"|ShaderTools|SpatialAudio|TextToSpeech|Sql|Bluetooth|Nfc|SerialPort|Lottie|Widgets"
    r"|QuickControls2(Material|Universal|Imagine|FluentWinUI3|Fusion|Native|IOS|MacOS|Windows)"
    r"|LabsStyleKit|LabsPlatform|LabsWavefrontMesh|LabsAnimation|LabsSynchronizer|LabsSharedImage"
    r"|WaylandCompositor|QuickParticles|QuickTimeline|QmlDesignSupport|QmlLocalStorage)[A-Za-z]*)",
)


# Linux: take the C++ runtime from the system. A bundled older libstdc++
# stops newer Mesa OpenGL drivers from loading ("Could not initialize GLX").
SYSTEM_LIBS = re.compile(r"^lib(stdc\+\+|gcc_s)\.so") if sys.platform.startswith("linux") else None


def keep(entry):
    dest, src = entry[0], entry[1]
    if SYSTEM_LIBS is not None and SYSTEM_LIBS.match(os.path.basename(dest)):
        return False
    path = f"{dest} {src}"
    if UNUSED.search(path):
        return False
    name = os.path.basename(dest)
    if UNUSED_LIBS.match(re.sub(r"^lib", "", name)):
        return False
    # macOS: Qt libraries are frameworks, drop the whole folder.
    framework = re.search(r"[\\/](Qt[A-Za-z0-9]*)\.framework[\\/]", dest)
    return not (framework and UNUSED_LIBS.match(framework.group(1)))


a = Analysis(  # noqa: F821
    [str(ROOT / "tools" / "gui_entry.py")],
    pathex=[str(ROOT / "src")],
    datas=datas,
    hiddenimports=[
        "pillow_heif",
        "PySide6.QtSvg",
        "PySide6.QtQuickControls2",
        "dupster.ui.gui.app",
    ],
    excludes=[
        "tkinter",
        "textual",
        "rich",
        "PySide6.QtWidgets",
        "PySide6.QtTest",
        "PySide6.QtSql",
        "PySide6.QtPdf",
        "PySide6.Qt3DCore",
        "pytest",
        "pytestqt",
    ],
    noarchive=False,
)
a.datas = [e for e in a.datas if keep(e)]
a.binaries = [e for e in a.binaries if keep(e)]
pyz = PYZ(a.pure)  # noqa: F821

icon = None
if sys.platform == "win32":
    icon = str(ICONS / "dupster.ico")
elif sys.platform == "darwin":
    icon = str(ICONS / "dupster.icns")

exe_options = dict(
    name=NAME,
    debug=False,
    strip=False,
    upx=False,
    console=False,
    icon=icon,
    version=VERSION_FILE,
    # Finder passes a -psn argument and macOS needs argv emulation off for Qt.
    argv_emulation=False,
)

if ONEFILE:
    exe = EXE(pyz, a.scripts, a.binaries, a.datas, [], runtime_tmpdir=None, **exe_options)  # noqa: F821
else:
    exe = EXE(pyz, a.scripts, [], exclude_binaries=True, **exe_options)  # noqa: F821
    coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name=NAME)  # noqa: F821
    if sys.platform == "darwin":
        app = BUNDLE(  # noqa: F821
            coll,
            name=f"{NAME}.app",
            icon=icon,
            bundle_identifier="com.karimzouine.dupster",
            version=SHORT_VERSION,
            info_plist={
                "CFBundleName": "Dupster",
                "CFBundleDisplayName": "Dupster",
                "CFBundleShortVersionString": SHORT_VERSION,
                "CFBundleVersion": SHORT_VERSION,
                "DupsterVersion": VERSION,
                "NSHighResolutionCapable": True,
                "LSMinimumSystemVersion": "14.0",
                "NSHumanReadableCopyright": "© Karim Zouine",
                "LSApplicationCategoryType": "public.app-category.utilities",
                "CFBundleDevelopmentRegion": "en",
                "CFBundleLocalizations": ["en", "de", "zh_CN"],
            },
        )
