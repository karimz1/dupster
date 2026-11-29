#!/usr/bin/env python3
"""Build a standalone Dupster executable with PyInstaller.

    uv pip install pyinstaller
    python tools/build_binary.py

The executable lands in ``dist/`` and is named ``dupster-<os>-<arch>`` (with
``.exe`` on Windows), for example ``dupster-linux-amd64`` or
``dupster-darwin-arm64``. The same script runs locally and in the release
workflow, so a local build matches what gets published.

    python tools/build_binary.py --smoke-only   # test an existing build
    python tools/build_binary.py --name-only    # print the artifact name
"""

import argparse
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
ENTRY = ROOT / "tools" / "pyinstaller_entry.py"
DIST = ROOT / "dist"
WORK = ROOT / "build" / "pyinstaller"

_OS_NAMES = {"linux": "linux", "darwin": "darwin", "win32": "windows"}
_ARCH_NAMES = {
    "x86_64": "amd64",
    "amd64": "amd64",
    "aarch64": "arm64",
    "arm64": "arm64",
}


def target_name() -> str:
    """Return the release asset name for the machine running this script."""
    os_name = _OS_NAMES.get(sys.platform)
    arch = _ARCH_NAMES.get(platform.machine().lower())
    if os_name is None or arch is None:
        raise SystemExit(f"Unsupported platform: {sys.platform} / {platform.machine()}")
    name = f"dupster-{os_name}-{arch}"
    return f"{name}.exe" if os_name == "windows" else name


def read_version() -> str:
    init = (SRC / "dupster" / "__init__.py").read_text(encoding="utf-8")
    for line in init.splitlines():
        if line.startswith("__version__"):
            return line.split("=", 1)[1].strip().strip("\"'")
    raise SystemExit("Could not read __version__ from src/dupster/__init__.py")


def build() -> Path:
    name = target_name()
    # PyInstaller appends .exe on Windows itself.
    pyi_name = name.removesuffix(".exe")
    command = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--onefile",
        "--console",
        "--name",
        pyi_name,
        "--paths",
        str(SRC),
        # Textual imports widgets lazily, which PyInstaller cannot see.
        "--collect-all",
        "textual",
        "--collect-all",
        "rich",
        "--distpath",
        str(DIST),
        "--workpath",
        str(WORK),
        "--specpath",
        str(WORK),
        str(ENTRY),
    ]
    print("+", " ".join(command), flush=True)
    subprocess.run(command, check=True)
    binary = DIST / name
    if not binary.is_file():
        raise SystemExit(f"Build finished but {binary} does not exist")
    return binary


def run(binary: Path, *args: str) -> str:
    print(f"+ {binary.name} {' '.join(args)}", flush=True)
    result = subprocess.run(
        [str(binary), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=120,
    )
    output = result.stdout + result.stderr
    print(output, flush=True)
    if result.returncode != 0:
        raise SystemExit(f"{binary.name} {' '.join(args)} exited with {result.returncode}")
    return output


def smoke_test(binary: Path) -> None:
    """Check the frozen binary starts and reports the expected version."""
    help_output = run(binary, "--help")
    if "Dupster" not in help_output:
        raise SystemExit("--help output does not mention Dupster")
    version_output = run(binary, "--version")
    expected = read_version()
    if expected not in version_output:
        raise SystemExit(f"--version printed {version_output!r}, expected {expected}")
    print(f"Smoke test passed for {binary.name} (version {expected})", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--smoke-only", action="store_true", help="skip the build, test dist/")
    parser.add_argument("--name-only", action="store_true", help="print the asset name and exit")
    args = parser.parse_args()

    if args.name_only:
        print(target_name())
        return
    if args.smoke_only:
        binary = DIST / target_name()
        if not binary.is_file():
            raise SystemExit(f"{binary} not found, build it first")
    else:
        binary = build()
    smoke_test(binary)


if __name__ == "__main__":
    main()
