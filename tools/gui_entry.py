"""Entry point of the packaged Dupster desktop app (exe, .app, AppImage).

    Dupster [FOLDER]            open the window, optionally with FOLDER chosen
    Dupster gui [FOLDER]        the same (used by the Explorer context menu)
    Dupster --version           print the version and quit
    Dupster --check-update-connection  check the GitHub release API and asset download
    Dupster --self-test         open the window, check it works, quit
"""

import os
import sys


def _attach_stdio() -> None:
    """Windowed Windows builds have no console: reuse the caller's pipes or console."""
    if sys.platform != "win32" or (sys.stdout is not None and sys.stderr is not None):
        return
    import ctypes
    import msvcrt

    kernel32 = ctypes.windll.kernel32
    kernel32.GetStdHandle.restype = ctypes.c_void_p
    streams = {}
    for name, handle_id in (("stdout", -11), ("stderr", -12)):
        handle = kernel32.GetStdHandle(handle_id)
        if handle not in (None, 0, ctypes.c_void_p(-1).value):
            try:
                fd = msvcrt.open_osfhandle(handle, os.O_WRONLY)
                streams[name] = open(fd, "w", encoding="utf-8", buffering=1)
            except OSError:
                pass
    if len(streams) < 2 and kernel32.AttachConsole(-1):  # started from cmd / PowerShell
        console = open("CONOUT$", "w", encoding="utf-8", buffering=1)
        streams.setdefault("stdout", console)
        streams.setdefault("stderr", console)
    sys.stdout = streams.get("stdout") or sys.stdout or open(os.devnull, "w")
    sys.stderr = streams.get("stderr") or sys.stderr or open(os.devnull, "w")


def _package_kind() -> str:
    """How this build was shipped, so the updater fetches the matching file."""
    if os.environ.get("APPIMAGE"):
        return "appimage"
    if sys.platform == "darwin":
        return "app"
    bundle = os.path.normcase(getattr(sys, "_MEIPASS", ""))
    home = os.path.normcase(os.path.dirname(sys.executable))
    if sys.platform == "win32" and bundle and bundle not in (home, os.path.join(home, "_internal")):
        return "portable"  # one-file builds unpack to a temporary folder
    return "installed" if sys.platform == "win32" else "folder"


def main() -> int:
    _attach_stdio()
    os.environ.setdefault("DUPSTER_PACKAGE", _package_kind())
    args = sys.argv[1:]
    if args[:1] == ["gui"]:
        args = args[1:]
    if args and args[0] in ("--version", "-V"):
        from dupster import __version__

        print(f"Dupster {__version__}")
        return 0
    if args and args[0] == "--check-update-connection":
        from dupster.application import updates

        try:
            # Use the published release even when this build has a higher version.
            release = updates.check_for_update("0.0.0")
            if release is None or updates.CHECKSUMS_ASSET not in release.assets:
                raise updates.UpdateError("No published stable release with checksums")
            checksums = updates.http_fetch(release.assets[updates.CHECKSUMS_ASSET])
            if not updates.parse_checksums(checksums.decode("utf-8")):
                raise updates.UpdateError("The release checksum file is empty or invalid")
        except (ImportError, OSError, ValueError, updates.UpdateError) as exc:
            print(f"Update endpoint TLS check failed: {exc}", file=sys.stderr)
            return 1
        print("Update endpoint TLS check passed")
        return 0
    if args and args[0] in ("--help", "-h"):
        print(__doc__.strip())
        return 0
    self_test = "--self-test" in args
    args = [a for a in args if a != "--self-test"]
    # macOS passes -psn_… when started from Finder on older systems.
    folder = next((a for a in args if not a.startswith("-psn_")), None)

    from dupster.ui.gui.app import run_app

    return run_app(folder=folder, argv=sys.argv[:1], self_test=self_test)


if __name__ == "__main__":
    sys.exit(main())
