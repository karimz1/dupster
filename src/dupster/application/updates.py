"""Check GitHub Releases for a newer Dupster and update standalone builds.

Nothing here touches Qt, so the logic is shared and easy to test. Network
access goes through a small ``fetch`` callable that tests replace.
"""

import hashlib
import json
import ntpath
import os
import platform
import re
import ssl
import stat
import sys
import tempfile
import urllib.request
from dataclasses import dataclass, field
from enum import Enum
from typing import Callable, Optional
from urllib.parse import urlsplit

REPO = "karimz1/dupster"
REPO_URL = f"https://github.com/{REPO}"
RELEASES_URL = f"{REPO_URL}/releases"
RELEASES_API = f"https://api.github.com/repos/{REPO}/releases?per_page=20"
CHECKSUMS_ASSET = "SHA256SUMS.txt"
USER_AGENT = "dupster-update-check"

_OS_NAMES = {"linux": "linux", "darwin": "darwin", "win32": "windows"}
_ARCH_NAMES = {"x86_64": "amd64", "amd64": "amd64", "aarch64": "arm64", "arm64": "arm64"}
_VERSION = re.compile(r"^v?(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?$")

Fetch = Callable[[str], bytes]


class UpdateError(Exception):
    """An update could not be downloaded, verified or installed."""


class InstallKind(str, Enum):
    STANDALONE = "standalone"  # the terminal app binary from the releases page
    GUI_PORTABLE = "gui-portable"  # the portable desktop app .exe
    GUI_INSTALLER = "gui-installer"  # the desktop app installed through NSIS
    APPIMAGE = "appimage"  # the desktop app AppImage
    OTHER = "other"  # pip, pipx, Homebrew, .app, source checkout ...


# Set by the packaged desktop app (tools/gui_entry.py) to say how it was shipped.
PACKAGE_ENV = "DUPSTER_PACKAGE"


@dataclass(frozen=True)
class Version:
    major: int
    minor: int
    patch: int
    pre: tuple = ()

    @property
    def is_prerelease(self) -> bool:
        return bool(self.pre)

    def _key(self) -> tuple:
        # A release sorts after its pre-releases (1.0.0-rc.1 < 1.0.0).
        pre = tuple((0, int(p), "") if p.isdigit() else (1, 0, p) for p in self.pre)
        return (self.major, self.minor, self.patch, 0 if self.pre else 1, pre)

    def __lt__(self, other: "Version") -> bool:
        return self._key() < other._key()

    def __str__(self) -> str:
        core = f"{self.major}.{self.minor}.{self.patch}"
        return f"{core}-{'.'.join(self.pre)}" if self.pre else core


def parse_version(text: str) -> Optional[Version]:
    match = _VERSION.match((text or "").strip())
    if not match:
        return None
    major, minor, patch, pre = match.groups()
    return Version(int(major), int(minor), int(patch), tuple(pre.split(".")) if pre else ())


def is_newer(candidate: str, current: str) -> bool:
    new, cur = parse_version(candidate), parse_version(current)
    return bool(new and cur and cur < new)


@dataclass(frozen=True)
class Release:
    version: Version
    tag: str
    url: str
    assets: dict = field(default_factory=dict)  # name -> download URL
    notes: str = ""


def latest_release(payload: list) -> Optional[Release]:
    """Pick the newest published, non-pre-release entry from the API payload."""
    best: Optional[Release] = None
    for entry in payload or []:
        if not isinstance(entry, dict) or entry.get("draft") or entry.get("prerelease"):
            continue
        tag = str(entry.get("tag_name") or "")
        version = parse_version(tag)
        if version is None or version.is_prerelease:
            continue
        if best is None or best.version < version:
            assets = {
                str(a.get("name")): str(a.get("browser_download_url"))
                for a in entry.get("assets") or []
                if isinstance(a, dict) and a.get("name") and a.get("browser_download_url")
            }
            best = Release(
                version=version,
                tag=tag,
                url=str(entry.get("html_url") or f"{RELEASES_URL}/tag/{tag}"),
                assets=assets,
                notes=str(entry.get("body") or ""),
            )
    return best


def asset_name(system: Optional[str] = None, machine: Optional[str] = None) -> Optional[str]:
    """Return the standalone asset name for a platform, as tools/build_binary.py names it."""
    os_name = _OS_NAMES.get(system if system is not None else sys.platform)
    arch = _ARCH_NAMES.get((machine if machine is not None else platform.machine()).lower())
    if os_name is None or arch is None:
        return None
    name = f"dupster-{os_name}-{arch}"
    return f"{name}.exe" if os_name == "windows" else name


def parse_checksums(text: str) -> dict:
    """Parse ``sha256sum`` output into ``{filename: hexdigest}``."""
    sums = {}
    for line in text.splitlines():
        parts = line.strip().split()
        if len(parts) == 2 and re.fullmatch(r"[0-9a-fA-F]{64}", parts[0]):
            sums[parts[1].lstrip("*")] = parts[0].lower()
    return sums


def sha256_of(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def verify_checksum(data: bytes, name: str, checksums_text: str) -> None:
    expected = parse_checksums(checksums_text).get(name)
    if expected is None:
        raise UpdateError(f"{CHECKSUMS_ASSET} has no entry for {name}")
    if sha256_of(data) != expected:
        raise UpdateError(f"Checksum mismatch for {name}")


def install_kind(
    frozen: Optional[bool] = None,
    executable: Optional[str] = None,
    env: Optional[dict] = None,
) -> InstallKind:
    env = os.environ if env is None else env
    frozen = bool(getattr(sys, "frozen", False)) if frozen is None else frozen
    executable = executable or sys.executable
    package = env.get(PACKAGE_ENV)
    if package is not None:
        if package == "appimage" and env.get("APPIMAGE"):
            return InstallKind.APPIMAGE
        if package == "portable" and frozen:
            return InstallKind.GUI_PORTABLE
        if package == "installed" and frozen and sys.platform == "win32":
            if windows_install_scope(executable) is not None:
                return InstallKind.GUI_INSTALLER
        return InstallKind.OTHER
    if env.get("APPIMAGE"):
        return InstallKind.APPIMAGE
    if frozen and os.path.basename(executable).lower().startswith("dupster"):
        return InstallKind.STANDALONE
    return InstallKind.OTHER


def windows_install_scope(executable: str) -> Optional[bool]:
    """Return the registered installation scope, or None for an unregistered exe."""
    import winreg

    access = winreg.KEY_READ | winreg.KEY_WOW64_64KEY
    executable = ntpath.normcase(ntpath.normpath(executable))
    for root, all_users in ((winreg.HKEY_CURRENT_USER, False), (winreg.HKEY_LOCAL_MACHINE, True)):
        try:
            with winreg.OpenKey(root, r"Software\Dupster", 0, access) as key:
                install_dir, kind = winreg.QueryValueEx(key, "InstallDir")
        except OSError:
            continue
        if kind == winreg.REG_SZ and executable == (
            ntpath.normcase(ntpath.join(ntpath.normpath(install_dir), "Dupster.exe"))
        ):
            return all_users
    return None


def can_self_update(kind: InstallKind, system: Optional[str] = None) -> bool:
    system = system if system is not None else sys.platform
    if kind is InstallKind.APPIMAGE:
        return system == "linux"
    if kind is InstallKind.STANDALONE:
        return system in ("win32", "darwin", "linux")
    if kind in (InstallKind.GUI_PORTABLE, InstallKind.GUI_INSTALLER):
        return system == "win32"
    return False


def update_asset(
    kind: InstallKind, system: Optional[str] = None, machine: Optional[str] = None
) -> Optional[str]:
    """The release asset that replaces this install, as the build scripts name them."""
    name = asset_name(system, machine)
    if name is None:
        return None
    base = name.removesuffix(".exe")  # dupster-<os>-<arch>
    if kind is InstallKind.STANDALONE:
        return name
    if kind is InstallKind.GUI_PORTABLE and base.startswith("dupster-windows-"):
        return base.replace("dupster-", "dupster-gui-", 1) + ".exe"
    if kind is InstallKind.GUI_INSTALLER and base.startswith("dupster-windows-"):
        return base.replace("dupster-", "dupster-setup-", 1) + ".exe"
    if kind is InstallKind.APPIMAGE and base.startswith("dupster-linux-"):
        return base.replace("dupster-", "dupster-gui-", 1) + ".AppImage"
    return None


def update_target(kind: InstallKind, env: Optional[dict] = None) -> str:
    """The file a self-update replaces."""
    env = os.environ if env is None else env
    if kind is InstallKind.APPIMAGE:
        return env["APPIMAGE"]
    return sys.executable


def http_fetch(url: str, timeout: float = 10.0) -> bytes:
    asset_prefix = f"{REPO_URL}/releases/download/"
    if url != RELEASES_API and not url.startswith(asset_prefix):
        raise UpdateError("Unexpected update download URL")
    request = urllib.request.Request(
        url, headers={"User-Agent": USER_AGENT, "Accept": "application/vnd.github+json"}
    )
    import certifi

    # Keep system trust and include public roots for bundled OpenSSL builds.
    context = ssl.create_default_context()
    context.load_verify_locations(cafile=certifi.where())
    with urllib.request.urlopen(
        request, timeout=timeout, context=context
    ) as response:  # noqa: S310
        location = urlsplit(response.geturl())
        if location.scheme != "https" or location.hostname not in (
            "api.github.com",
            "github.com",
            "release-assets.githubusercontent.com",
            "objects.githubusercontent.com",
        ):
            raise UpdateError("Unexpected update download redirect")
        return response.read()


def check_for_update(current: str, fetch: Fetch = http_fetch) -> Optional[Release]:
    """Return the latest stable release when it is newer than ``current``."""
    payload = json.loads(fetch(RELEASES_API).decode("utf-8"))
    release = latest_release(payload if isinstance(payload, list) else [payload])
    if release and is_newer(str(release.version), current):
        return release
    return None


def download_verified(release: Release, name: str, fetch: Fetch = http_fetch) -> bytes:
    """Download a release asset and check it against SHA256SUMS.txt."""
    if name not in release.assets:
        raise UpdateError(f"Release {release.tag} has no asset {name}")
    if CHECKSUMS_ASSET not in release.assets:
        raise UpdateError(f"Release {release.tag} has no {CHECKSUMS_ASSET}")
    checksums = fetch(release.assets[CHECKSUMS_ASSET]).decode("utf-8", "replace")
    data = fetch(release.assets[name])
    verify_checksum(data, name, checksums)
    return data


def install_binary(data: bytes, target: str, system: Optional[str] = None) -> str:
    """Replace ``target`` with ``data`` and return the path to restart.

    A running Windows executable cannot be overwritten, but it can be renamed,
    so the old file moves aside to ``<name>.old`` (cleaned up on next start).
    On macOS and Linux the new file is renamed over the old one atomically.
    """
    system = system if system is not None else sys.platform
    folder = os.path.dirname(os.path.abspath(target)) or "."
    fd, staged = tempfile.mkstemp(prefix=".dupster-update-", dir=folder)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        mode = os.stat(target).st_mode if os.path.exists(target) else 0o755
        os.chmod(staged, stat.S_IMODE(mode) | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
        if system == "win32":
            old = target + ".old"
            if os.path.exists(old):
                os.remove(old)
            backed_up = os.path.exists(target)
            if backed_up:
                os.replace(target, old)
            try:
                os.replace(staged, target)
            except OSError:
                if backed_up and not os.path.exists(target):
                    os.replace(old, target)
                raise
        else:
            os.replace(staged, target)
    except OSError as exc:
        if os.path.exists(staged):
            os.remove(staged)
        raise UpdateError(f"Could not replace {target}: {exc}") from exc
    return target


def cleanup_previous_update(target: Optional[str] = None) -> None:
    """Remove the ``.old`` file a Windows self-update leaves behind."""
    old = (target or sys.executable) + ".old"
    try:
        if os.path.exists(old):
            os.remove(old)
    except OSError:
        pass
