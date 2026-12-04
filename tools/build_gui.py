#!/usr/bin/env python3
"""Build the self-contained Dupster desktop app for the machine you run it on.

    uv sync --extra gui && uv pip install pyinstaller
    python tools/build_gui.py              # build, package and smoke test
    python tools/build_gui.py --smoke-only # test what is already in dist/gui
    python tools/build_gui.py --names      # print the file names this target produces

Everything the app needs is bundled: Python, Qt with its QML modules and
plugins, Pillow, pillow-heif, the Inter font and a Chinese fallback font.

Outputs in dist/gui/ (ARCH is amd64 or arm64):

    Windows  dupster-gui-windows-ARCH.exe     portable, a single file
             dupster-setup-windows-ARCH.exe   installer (needs NSIS's makensis)
    macOS    dupster-gui-darwin-ARCH.dmg      Dupster.app on a disk image
    Linux    dupster-gui-linux-ARCH.AppImage  a single file, chmod +x and run
"""

import argparse
import os
import shutil
import stat
import subprocess
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import build_binary  # noqa: E402

ROOT = build_binary.ROOT
SPEC = ROOT / "packaging" / "dupster-gui.spec"
ICONS = ROOT / "packaging" / "icons"
NSIS_SCRIPT = ROOT / "packaging" / "windows" / "dupster.nsi"
DIST = ROOT / "dist" / "gui"
WORK = ROOT / "build" / "gui"
APPIMAGETOOL = "https://github.com/AppImage/appimagetool/releases/download/continuous/appimagetool-{arch}.AppImage"


def target() -> tuple:
    name = build_binary.target_name().removesuffix(".exe")  # dupster-<os>-<arch>
    _, os_name, arch = name.split("-")
    return os_name, arch


def names() -> list:
    os_name, arch = target()
    if os_name == "windows":
        return [f"dupster-gui-windows-{arch}.exe", f"dupster-setup-windows-{arch}.exe"]
    if os_name == "darwin":
        return [f"dupster-gui-darwin-{arch}.dmg"]
    return [f"dupster-gui-linux-{arch}.AppImage"]


def pyinstaller(onefile: bool, distpath: Path, extra_env: dict = None) -> None:
    env = dict(os.environ)
    env.update(
        DUPSTER_ONEFILE="1" if onefile else "0",
        DUPSTER_NAME="Dupster",
        DUPSTER_VERSION=build_binary.read_version(),
    )
    env.update(extra_env or {})
    command = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--distpath",
        str(distpath),
        "--workpath",
        str(WORK / ("onefile" if onefile else "onedir")),
        str(SPEC),
    ]
    print("+", " ".join(command), flush=True)
    subprocess.run(command, check=True, env=env)


def check_bundle_inputs() -> None:
    """Fail early when an optional piece would silently be missing from the build."""
    import PIL.features
    import pillow_heif  # noqa: F401

    for codec in ("jpg", "webp", "avif"):
        print(f"Pillow {codec}: {PIL.features.check(codec)}")
    i18n = ROOT / "src" / "dupster" / "ui" / "gui" / "i18n"
    if len(list(i18n.glob("*.qm"))) < 3:
        raise SystemExit("Compiled translations are missing, run: python tools/i18n.py release")


def numeric_version() -> str:
    import re

    match = re.match(r"(\d+)\.(\d+)\.(\d+)", build_binary.read_version())
    return ".".join([*match.groups(), "0"]) if match else "0.0.0.0"


def build_windows(arch: str, *, require_installer: bool = False) -> list:
    makensis = shutil.which("makensis")
    if makensis is None:
        for variable in ("ProgramFiles(x86)", "ProgramFiles"):
            if directory := os.environ.get(variable):
                candidate = Path(directory) / "NSIS" / "makensis.exe"
                if candidate.is_file():
                    makensis = str(candidate)
                    break
    if require_installer and makensis is None:
        raise SystemExit("makensis not found. Install NSIS 3 or add its directory to PATH.")

    portable_name, setup_name = names()
    version_file = build_binary.windows_version_file(
        original_filename="Dupster.exe", description="Dupster – Duplicate File Finder"
    )
    env = {"DUPSTER_VERSION_FILE": str(version_file)}
    pyinstaller(True, WORK / "portable", env)
    DIST.mkdir(parents=True, exist_ok=True)
    portable = DIST / portable_name
    shutil.copy2(WORK / "portable" / "Dupster.exe", portable)
    pyinstaller(False, WORK / "installed", env)
    outputs = [portable]
    if makensis is None:
        print("makensis not found: skipping the installer (install NSIS to build it)")
        return outputs
    setup = DIST / setup_name
    command = [
        makensis,
        "/V3",
        f"/DVERSION={build_binary.read_version()}",
        f"/DVERSION_NUMERIC={numeric_version()}",
        f"/DARCH={arch}",
        f"/DSOURCE={WORK / 'installed' / 'Dupster'}",
        f"/DOUTFILE={setup}",
        str(NSIS_SCRIPT),
    ]
    print("+", " ".join(command), flush=True)
    subprocess.run(command, check=True)
    if not setup.is_file():
        raise SystemExit(f"NSIS finished but {setup} does not exist")
    outputs.append(setup)
    return outputs


def build_macos(arch: str) -> list:
    pyinstaller(False, WORK / "mac")
    app = WORK / "mac" / "Dupster.app"
    if not app.is_dir():
        raise SystemExit(f"{app} was not built")
    # Ad-hoc signature so Apple Silicon starts it; there is no Developer ID here.
    subprocess.run(["codesign", "--force", "--deep", "--sign", "-", str(app)], check=True)
    stage = WORK / "dmg"
    shutil.rmtree(stage, ignore_errors=True)
    stage.mkdir(parents=True)
    subprocess.run(["ditto", str(app), str(stage / "Dupster.app")], check=True)
    (stage / "Applications").symlink_to("/Applications")
    DIST.mkdir(parents=True, exist_ok=True)
    dmg = DIST / names()[0]
    dmg.unlink(missing_ok=True)
    subprocess.run(
        ["hdiutil", "create", "-volname", "Dupster", "-srcfolder", str(stage), "-ov"]
        + ["-format", "UDZO", str(dmg)],
        check=True,
    )
    return [dmg]


def _appimagetool(arch: str) -> Path:
    machine = {"amd64": "x86_64", "arm64": "aarch64"}[arch]
    tool = WORK / f"appimagetool-{machine}.AppImage"
    if not tool.exists():
        tool.parent.mkdir(parents=True, exist_ok=True)
        url = APPIMAGETOOL.format(arch=machine)
        print(f"Downloading {url}", flush=True)
        with urllib.request.urlopen(url, timeout=120) as response, open(tool, "wb") as out:
            shutil.copyfileobj(response, out)
        tool.chmod(tool.stat().st_mode | stat.S_IEXEC)
    return tool


def build_linux(arch: str) -> list:
    pyinstaller(False, WORK / "linux")
    appdir = WORK / "Dupster.AppDir"
    shutil.rmtree(appdir, ignore_errors=True)
    (appdir / "usr" / "lib").mkdir(parents=True)
    shutil.copytree(WORK / "linux" / "Dupster", appdir / "usr" / "lib" / "dupster", symlinks=True)
    apprun = appdir / "AppRun"
    apprun.write_text(
        '#!/bin/sh\nHERE="$(dirname "$(readlink -f "$0")")"\n'
        'exec "$HERE/usr/lib/dupster/Dupster" "$@"\n',
        encoding="utf-8",
    )
    apprun.chmod(0o755)
    shutil.copy2(ICONS / "dupster.png", appdir / "dupster.png")
    shutil.copy2(ICONS / "dupster.png", appdir / ".DirIcon")
    icon_dir = appdir / "usr" / "share" / "icons" / "hicolor" / "512x512" / "apps"
    icon_dir.mkdir(parents=True)
    shutil.copy2(ICONS / "dupster.png", icon_dir / "dupster.png")
    (appdir / "dupster.desktop").write_text(
        "[Desktop Entry]\nType=Application\nName=Dupster\n"
        "GenericName=Duplicate File Finder\nGenericName[de]=Doppelte Dateien finden\n"
        "GenericName[zh_CN]=重复文件查找器\n"
        "Comment=Find duplicate files and free up space, safely\n"
        "Comment[de]=Findet doppelte Dateien und schafft sicher Platz\n"
        "Comment[zh_CN]=安全地查找重复文件并释放空间\n"
        "Exec=Dupster %F\nIcon=dupster\nTerminal=false\n"
        "Categories=Utility;FileTools;\nKeywords=duplicate;files;cleanup;disk;space;\n",
        encoding="utf-8",
    )
    DIST.mkdir(parents=True, exist_ok=True)
    image = DIST / names()[0]
    env = dict(os.environ, ARCH={"amd64": "x86_64", "arm64": "aarch64"}[arch])
    env["APPIMAGE_EXTRACT_AND_RUN"] = "1"  # no FUSE needed on build machines
    subprocess.run(
        [str(_appimagetool(arch)), "--no-appstream", str(appdir), str(image)], check=True, env=env
    )
    return [image]


def smoke(path: Path) -> None:
    """--version and --self-test on the packaged app, the way users start it."""
    expected = build_binary.read_version()
    env = dict(os.environ, QT_QPA_PLATFORM=os.environ.get("QT_QPA_PLATFORM", "offscreen"))
    env["APPIMAGE_EXTRACT_AND_RUN"] = "1"
    if path.suffix == ".dmg":
        mount = WORK / "mnt"
        mount.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            ["hdiutil", "attach", "-nobrowse", "-mountpoint", str(mount), str(path)], check=True
        )
        try:
            smoke_exe(mount / "Dupster.app" / "Contents" / "MacOS" / "Dupster", expected, env)
        finally:
            subprocess.run(["hdiutil", "detach", str(mount)], check=False)
        return
    if path.name.startswith("dupster-setup-"):
        return  # installed and tested by packaging/windows/smoke-installer.ps1
    smoke_exe(path, expected, env)


def smoke_exe(exe: Path, expected: str, env: dict) -> None:
    for args, must in ((["--version"], expected), (["--self-test"], "self-test passed")):
        print(f"+ {exe.name} {' '.join(args)}", flush=True)
        result = subprocess.run(
            [str(exe), *args],
            capture_output=True,
            text=True,
            timeout=300,
            env=env,
            errors="replace",
        )
        output = result.stdout + result.stderr
        print(output, flush=True)
        if result.returncode != 0 or must not in output:
            raise SystemExit(f"{exe.name} {' '.join(args)} failed (exit {result.returncode})")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--smoke-only", action="store_true")
    parser.add_argument("--names", action="store_true")
    parser.add_argument("--require-installer", action="store_true", help="require NSIS on Windows")
    args = parser.parse_args()
    if args.names:
        print("\n".join(names()))
        return
    os_name, arch = target()
    if args.require_installer and (os_name != "windows" or args.smoke_only):
        parser.error("--require-installer requires a Windows build")
    if args.smoke_only:
        outputs = [DIST / n for n in names() if (DIST / n).exists()]
    else:
        check_bundle_inputs()
        if os_name == "windows":
            outputs = build_windows(arch, require_installer=args.require_installer)
        else:
            build = {"darwin": build_macos, "linux": build_linux}[os_name]
            outputs = build(arch)
    for output in outputs:
        smoke(output)
    for output in outputs:
        print(f"{output.name}: {output.stat().st_size / 1_000_000:.1f} MB")


if __name__ == "__main__":
    main()
