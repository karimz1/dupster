import hashlib
import json

import pytest

pytest.importorskip("typer")
from typer.testing import CliRunner

from dupster.ui.cli import cli


def test_cli_help():
    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Dupster" in result.stdout
    assert "Star me on GitHub" in result.stdout
    assert "karimz1/dupster" in result.stdout
    assert "(https://github.com/karimz1/dupster)" not in result.stdout
    assert "—" not in result.stdout
    assert "Folder to scan" in result.stdout
    assert "Install completion" not in result.stdout
    assert "Show completion" not in result.stdout


def test_cli_version_uses_plain_brand():
    runner = CliRunner()
    result = runner.invoke(cli, ["--version"])
    assert result.exit_code == 0
    assert "Dupster" in result.stdout
    assert "https://github.com/karimz1/dupster" in result.stdout


def test_cli_exports_scan_to_new_json_file(tmp_path):
    root = tmp_path / "scan"
    root.mkdir()
    data = b"duplicate"
    for name in ("a.txt", "b.txt"):
        (root / name).write_bytes(data)
    destination = tmp_path / "duplicates.json"
    args = [str(root), "--export-json", str(destination)]
    runner = CliRunner()

    result = runner.invoke(cli, args)
    assert result.exit_code == 0, result.output
    report = json.loads(destination.read_text(encoding="utf-8"))
    assert report["scan_root"] == str(root)
    assert report["files_scanned"] == 2
    assert report["duplicate_group_count"] == 1
    assert report["groups"] == [
        {
            "index": 1,
            "sha256": hashlib.sha256(data).hexdigest(),
            "size_bytes": len(data),
            "paths": [str(root / "a.txt"), str(root / "b.txt")],
        }
    ]

    destination.write_text("existing file", encoding="utf-8")
    result = runner.invoke(cli, args)
    assert result.exit_code == 1
    assert destination.read_text(encoding="utf-8") == "existing file"
