<div align="center">

**English** | [Deutsch](README.de.md) | [中文](README.zh-CN.md)

# Dupster

**Open-source duplicate file finder and photo deduplicator for Windows, macOS, and Linux.**

<img src="images/dupster-logo.svg" alt="Dupster duplicate file finder logo" width="320"/>

[![Latest release](https://img.shields.io/github/v/release/karimz1/dupster?label=release)](https://github.com/karimz1/dupster/releases/latest)
[![CI](https://github.com/karimz1/dupster/actions/workflows/ci.yml/badge.svg)](https://github.com/karimz1/dupster/actions/workflows/ci.yml)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![Downloads](https://img.shields.io/github/downloads/karimz1/dupster/total?label=downloads)](https://github.com/karimz1/dupster/releases)
[![Platforms](https://img.shields.io/badge/Windows%20%7C%20macOS%20%7C%20Linux-desktop%20%26%20CLI-0ea5e9)](https://dupster.karimzouine.com/download)

<img src="docs/images/results-list.webp" alt="Dupster desktop app showing duplicate file groups, thumbnails, reclaimable space, and Move to Trash button" width="100%"/>

</div>

Dupster finds exact duplicate files and photos by content using **SHA-256** (never by filename alone). Review matches with previews, move duplicates to the **Trash or Recycle Bin** with one-click **Undo**, and free disk space only when you are ready. Runs as a desktop app or as a terminal UI (TUI) and CLI.

## Download

**Easy download:** **[dupster.karimzouine.com/download](https://dupster.karimzouine.com/download)** (simple OS & build picker) — or grab a file directly from the [latest release](https://github.com/karimz1/dupster/releases/latest) (Python, Qt, and fonts are bundled).

| Platform | Download | Notes |
| --- | --- | --- |
| **Windows 10/11** (Installer) | [x64](https://github.com/karimz1/dupster/releases/latest/download/dupster-setup-windows-amd64.exe) · [ARM64](https://github.com/karimz1/dupster/releases/latest/download/dupster-setup-windows-arm64.exe) | Per-user or system-wide; adds Start Menu and Explorer right-click menu. |
| **Windows 10/11** (Portable) | [x64](https://github.com/karimz1/dupster/releases/latest/download/dupster-gui-windows-amd64.exe) · [ARM64](https://github.com/karimz1/dupster/releases/latest/download/dupster-gui-windows-arm64.exe) | Single executable, no install required. |
| **macOS 14+** | [Apple Silicon](https://github.com/karimz1/dupster/releases/latest/download/dupster-gui-darwin-arm64.dmg) · [Intel](https://github.com/karimz1/dupster/releases/latest/download/dupster-gui-darwin-amd64.dmg) | Open the `.dmg` and drag Dupster to Applications. |
| **Linux** | [x64](https://github.com/karimz1/dupster/releases/latest/download/dupster-gui-linux-amd64.AppImage) · [ARM64](https://github.com/karimz1/dupster/releases/latest/download/dupster-gui-linux-arm64.AppImage) | Run `chmod +x` and launch the AppImage. |

> Binaries are not code-signed yet (Windows: **More info → Run anyway**; macOS: right-click → **Open**). Every release includes `SHA256SUMS.txt`. See [System Requirements & Troubleshooting](docs/faq.md#system-requirements--troubleshooting) for Wayland/FUSE/VM tips or `pip` installation.

## Desktop App

1. **Choose a folder** — drag and drop a folder, pick a recent scan, or use the Windows Explorer context menu. Optionally filter by file type (photos, videos, music, documents) or minimum size.
2. **Scan** — live progress with staged hashing (size → inode → partial 4 KB hashes → full SHA-256) and parallel reads on SSD/NVMe.
3. **Review** — browse duplicates in list, thumbnail grid, or side-by-side compare view (photos including HEIC/AVIF/PSD/RAW/TIFF, plus text/code view). Auto-select keeps the oldest, newest, or shortest-path copy.
4. **Clean up** — removed copies go to Trash/Recycle Bin first, with **Undo**, exportable removal reports (HTML, TXT, JSON), optional empty-folder cleanup, and explicit confirmation before permanent deletion.

- Available in **English**, **Deutsch**, and **简体中文**, in **Light** and **Dark** mode.
- Local-only by design: nothing leaves your machine except the optional update check (disable anytime in **About**).

| | |
| --- | --- |
| <img src="docs/images/compare-photo.webp" alt="Dupster side-by-side photo comparison with SHA-256 hash"/> | <img src="docs/images/results-grid.webp" alt="Dupster duplicate photo thumbnail grid"/> |

See all views, dark mode, installer options, and localized screens in the **[Screenshot Tour](docs/screenshots.md)**.

## Terminal UI (TUI) & CLI

Prefer the terminal or working over SSH? Dupster includes a fast Textual TUI and scriptable CLI built on the same scanner.

<p align="center">
  <img src="images/demo.gif" alt="Dupster terminal UI scanning for duplicate files and navigating groups with keyboard shortcuts" width="100%"/>
</p>

```bash
# Homebrew (macOS / Linux)
brew tap karimz1/tap && brew install karimz1/tap/dupster-cli

# Or with Python 3.15+
pip install "dupster-cli[gui]"

# Run TUI or export JSON directly
dupster ~/Downloads
dupster ~/Downloads --export-json duplicates.json
```

Read the **[Terminal & CLI Guide](docs/cli-and-tui.md)** for standalone CLI downloads, flags (`--verify`, `--workers`, `--min-size`, `--follow-symlinks`), keyboard shortcuts, and themes.

## Documentation

- **[Terminal UI & CLI Guide](docs/cli-and-tui.md)** — installation, flags, shortcuts, JSON export, themes
- **[Screenshots](docs/screenshots.md)** — full desktop walkthrough, previews, dark mode, languages
- **[FAQ, Requirements & Benchmarks](docs/faq.md)** — Trash & Undo details, troubleshooting, staged scanner benchmarks
- **[Development Guide](DEVELOPMENT.md)** — `uv` setup, test suite, NSIS/PyInstaller builds, translations, benchmarks
- **[Changelog](CHANGELOG.md)** — release history

## Community & Support

- **[Contributing](CONTRIBUTING.md)** · **[Code of Conduct](CODE_OF_CONDUCT.md)** · **[Security Policy](SECURITY.md)**
- Listed on [![AwesomeTUI.com](https://img.shields.io/badge/AwesomeTUI.com-Listed-8A2BE2.svg)](https://awesometui.com/dupster) [![awesome-tuis](https://img.shields.io/badge/awesomeTUIs-Github-8A2BE2.svg)](https://github.com/rothgar/awesome-tuis) [![Featured on LinuxLinks](https://img.shields.io/badge/Featured%20on-LinuxLinks-2EA44F.svg)](https://www.linuxlinks.com/dupster-duplicate-file-finder/) [![Featured on PitchHut](https://img.shields.io/badge/Featured%20on-PitchHut-2EA44F.svg)](https://www.pitchhut.com/project/dupster-duplicate-file-finder) [![Dupster on AlternativeTo](https://alternativeto.net/static/badges/badge-compact-dark.svg)](https://alternativeto.net/software/dupster/about/?utm_source=badge&utm_medium=referral)
Featured on AreWeCleanYet: https://arewecleanyet.org/apps/dupster/
Built by [Karim Zouine](https://github.com/karimz1). If Dupster saved you disk space, consider starring the repository or supporting development via [GitHub Sponsors](https://github.com/sponsors/karimz1), [PayPal](https://www.paypal.com/paypalme/KarimZouine972), or [Buy Me a Coffee](https://buymeacoffee.com/karimz1).

Licensed under the [Apache 2.0 License](LICENSE).
