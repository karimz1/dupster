import hashlib
import json
import os
import runpy
import ssl
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, Mock

import pytest

from dupster.application import updates as up


def test_version_parsing_and_ordering():
    assert str(up.parse_version("v1.2.3")) == "1.2.3"
    assert up.parse_version("1.2") is None
    assert up.parse_version("banana") is None
    assert up.is_newer("v0.2.0", "0.1.0")
    assert up.is_newer("0.1.10", "0.1.9")
    assert up.is_newer("1.0.0", "1.0.0-rc.2")
    assert up.is_newer("1.0.0-rc.10", "1.0.0-rc.9")
    assert not up.is_newer("0.1.0", "0.1.0")
    assert not up.is_newer("0.0.9", "0.1.0")
    assert not up.is_newer("garbage", "0.1.0")


def _release(tag, prerelease=False, draft=False, assets=()):
    return {
        "tag_name": tag,
        "prerelease": prerelease,
        "draft": draft,
        "html_url": f"https://github.com/karimz1/dupster/releases/tag/{tag}",
        "assets": [{"name": n, "browser_download_url": f"https://dl/{tag}/{n}"} for n in assets],
    }


def test_latest_release_skips_prereleases_and_drafts():
    payload = [
        _release("v0.3.0-rc.1", prerelease=True),
        _release("v0.4.0", draft=True),
        _release("v0.2.0", assets=["dupster-linux-amd64"]),
        _release("v0.1.0"),
        _release("v0.5.0-beta"),  # marked stable by mistake but tagged as a pre-release
    ]
    latest = up.latest_release(payload)
    assert latest.tag == "v0.2.0"
    assert latest.assets == {"dupster-linux-amd64": "https://dl/v0.2.0/dupster-linux-amd64"}
    assert up.latest_release([]) is None


@pytest.mark.parametrize(
    "system,machine,expected",
    [
        ("win32", "AMD64", "dupster-windows-amd64.exe"),
        ("win32", "ARM64", "dupster-windows-arm64.exe"),
        ("darwin", "arm64", "dupster-darwin-arm64"),
        ("darwin", "x86_64", "dupster-darwin-amd64"),
        ("linux", "aarch64", "dupster-linux-arm64"),
        ("linux", "x86_64", "dupster-linux-amd64"),
        ("linux", "riscv64", None),
        ("freebsd14", "amd64", None),
    ],
)
def test_asset_name_matches_release_assets(system, machine, expected):
    assert up.asset_name(system, machine) == expected


def _sums(**files):
    return "".join(f"{hashlib.sha256(d).hexdigest()}  {n}\n" for n, d in files.items())


def test_checksum_verification():
    data = b"new binary"
    text = _sums(**{"dupster-linux-amd64": data, "dupster-darwin-arm64": b"x"})
    up.verify_checksum(data, "dupster-linux-amd64", text)
    with pytest.raises(up.UpdateError, match="mismatch"):
        up.verify_checksum(b"tampered", "dupster-linux-amd64", text)
    with pytest.raises(up.UpdateError, match="no entry"):
        up.verify_checksum(data, "dupster-windows-amd64.exe", text)
    assert up.parse_checksums("not a checksum line\n") == {}


def test_install_kind_detection():
    assert up.install_kind(frozen=True, executable="/opt/dupster-linux-amd64", env={}) is (
        up.InstallKind.STANDALONE
    )
    assert up.install_kind(frozen=False, executable="/usr/bin/python3", env={}) is (
        up.InstallKind.OTHER
    )
    assert up.install_kind(frozen=True, executable="x", env={"APPIMAGE": "/a/D.AppImage"}) is (
        up.InstallKind.APPIMAGE
    )
    assert up.can_self_update(up.InstallKind.STANDALONE, "win32")
    assert up.can_self_update(up.InstallKind.STANDALONE, "darwin")
    assert up.can_self_update(up.InstallKind.APPIMAGE, "linux")
    assert not up.can_self_update(up.InstallKind.OTHER, "darwin")


def test_desktop_app_packages_update_with_their_own_asset():
    def kind(package, **env):
        return up.install_kind(
            frozen=True, executable="Dupster", env={"DUPSTER_PACKAGE": package, **env}
        )

    portable = kind("portable")
    assert portable is up.InstallKind.GUI_PORTABLE
    assert up.update_asset(portable, "win32", "AMD64") == "dupster-gui-windows-amd64.exe"
    assert up.update_asset(portable, "win32", "ARM64") == "dupster-gui-windows-arm64.exe"
    assert up.can_self_update(portable, "win32")

    appimage = kind("appimage", APPIMAGE="/home/me/Dupster.AppImage")
    assert appimage is up.InstallKind.APPIMAGE
    assert up.update_asset(appimage, "linux", "aarch64") == "dupster-gui-linux-arm64.AppImage"

    # Unregistered folders and macOS apps use the release page.
    for package in ("installed", "app", "folder"):
        assert kind(package) is up.InstallKind.OTHER
    assert up.update_asset(up.InstallKind.OTHER, "darwin", "arm64") is None
    assert up.update_asset(up.InstallKind.STANDALONE, "darwin", "arm64") == "dupster-darwin-arm64"


@pytest.mark.parametrize("scope", [None, False, True])
def test_nsis_update_requires_a_registered_install(monkeypatch, scope):
    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setattr(up, "windows_install_scope", lambda executable: scope)
    kind = up.install_kind(frozen=True, env={up.PACKAGE_ENV: "installed"})
    if scope is None:
        assert kind is up.InstallKind.OTHER
        return
    assert kind is up.InstallKind.GUI_INSTALLER
    assert up.can_self_update(kind, "win32")
    assert up.update_asset(kind, "win32", "AMD64") == "dupster-setup-windows-amd64.exe"
    assert up.update_asset(kind, "win32", "ARM64") == "dupster-setup-windows-arm64.exe"


@pytest.mark.parametrize("bundle,expected", [("_internal", "installed"), ("_MEI12345", "portable")])
def test_windows_desktop_entry_detects_package_inside_temp(tmp_path, monkeypatch, bundle, expected):
    entry = runpy.run_path(str(Path(__file__).resolve().parents[1] / "tools" / "gui_entry.py"))
    monkeypatch.delenv("APPIMAGE", raising=False)
    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setattr(sys, "executable", str(tmp_path / "Dupster.exe"))
    monkeypatch.setattr(sys, "_MEIPASS", str(tmp_path / bundle), raising=False)
    assert entry["_package_kind"]() == expected


class FakeNet:
    def __init__(self, routes):
        self.routes = routes
        self.calls = []

    def __call__(self, url):
        self.calls.append(url)
        if url not in self.routes:
            raise OSError(f"no route {url}")
        return self.routes[url]


@pytest.mark.parametrize("asset_tls_failure", [False, True])
def test_packaged_update_check_uses_system_and_bundled_cas(monkeypatch, capsys, asset_tls_failure):
    entry = runpy.run_path(str(Path(__file__).resolve().parents[1] / "tools" / "gui_entry.py"))
    monkeypatch.setattr(sys, "argv", ["Dupster", "--check-update-connection"])
    monkeypatch.setitem(sys.modules, "certifi", SimpleNamespace(where=lambda: "bundled.pem"))
    monkeypatch.setenv(up.PACKAGE_ENV, "appimage")
    context = Mock()
    create_context = Mock(return_value=context)
    monkeypatch.setattr(ssl, "create_default_context", create_context)

    checksum_url = f"{up.REPO_URL}/releases/download/v9.0.0/{up.CHECKSUMS_ASSET}"
    published = _release("v9.0.0")
    published["assets"] = [{"name": up.CHECKSUMS_ASSET, "browser_download_url": checksum_url}]
    api_response = MagicMock()
    api_response.__enter__.return_value.geturl.return_value = up.RELEASES_API
    api_response.__enter__.return_value.read.return_value = json.dumps([published]).encode()
    asset_response = MagicMock()
    asset_response.__enter__.return_value.geturl.return_value = (
        "https://release-assets.githubusercontent.com/checksums"
    )
    asset_response.__enter__.return_value.read.return_value = _sums(dupster=b"binary").encode()
    asset_result = (
        ssl.SSLCertVerificationError("unable to get local issuer certificate")
        if asset_tls_failure
        else asset_response
    )
    urlopen = Mock(side_effect=[api_response, asset_result])
    monkeypatch.setattr(up.urllib.request, "urlopen", urlopen)

    assert entry["main"]() == int(asset_tls_failure)
    assert [call.args[0].full_url for call in urlopen.call_args_list] == [
        up.RELEASES_API,
        checksum_url,
    ]
    assert all(call.kwargs["context"] is context for call in urlopen.call_args_list)
    assert create_context.call_count == context.load_verify_locations.call_count == 2
    create_context.assert_called_with()
    context.load_verify_locations.assert_called_with(cafile="bundled.pem")
    output = capsys.readouterr()
    if asset_tls_failure:
        assert "unable to get local issuer certificate" in output.err
    else:
        assert "Update endpoint TLS check passed" in output.out


def test_check_and_download_with_fake_network():
    binary = b"\x7fELF new dupster"
    name = "dupster-linux-amd64"
    payload = [_release("v9.0.0", assets=[name, up.CHECKSUMS_ASSET]), _release("v0.1.0")]
    net = FakeNet(
        {
            up.RELEASES_API: json.dumps(payload).encode(),
            f"https://dl/v9.0.0/{name}": binary,
            f"https://dl/v9.0.0/{up.CHECKSUMS_ASSET}": _sums(**{name: binary}).encode(),
        }
    )
    release = up.check_for_update("0.1.0", fetch=net)
    assert release.tag == "v9.0.0"
    assert up.download_verified(release, name, fetch=net) == binary
    assert up.check_for_update("9.0.0", fetch=net) is None
    with pytest.raises(up.UpdateError):
        up.download_verified(release, "dupster-windows-amd64.exe", fetch=net)

    net.routes[f"https://dl/v9.0.0/{name}"] = b"evil"
    with pytest.raises(up.UpdateError, match="mismatch"):
        up.download_verified(release, name, fetch=net)


@pytest.mark.parametrize("system", ["linux", "darwin", "win32"])
def test_install_binary_replaces_the_target(tmp_path, system):
    target = tmp_path / "dupster-bin"
    target.write_bytes(b"old")
    os.chmod(target, 0o755)
    assert up.install_binary(b"new", str(target), system=system) == str(target)
    assert target.read_bytes() == b"new"
    assert os.access(target, os.X_OK)
    leftovers = {p.name for p in tmp_path.iterdir()} - {"dupster-bin"}
    if system == "win32":
        assert leftovers == {"dupster-bin.old"}
        up.cleanup_previous_update(str(target))
        assert not (tmp_path / "dupster-bin.old").exists()
    else:
        assert leftovers == set()


def test_windows_update_restores_target_if_final_replace_fails(tmp_path, monkeypatch):
    target = tmp_path / "Dupster.exe"
    target.write_bytes(b"old")
    replace = os.replace

    def replace_file(source, destination):
        if Path(source).name.startswith(".dupster-update-"):
            raise PermissionError("replacement blocked")
        replace(source, destination)

    monkeypatch.setattr(os, "replace", replace_file)
    with pytest.raises(up.UpdateError, match="replacement blocked"):
        up.install_binary(b"new", str(target), system="win32")
    assert target.read_bytes() == b"old"
    assert list(tmp_path.iterdir()) == [target]
