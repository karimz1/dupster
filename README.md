<div align="center">

**English** | [Deutsch](README.de.md) | [中文](README.zh-CN.md)

# dupster

**Free duplicate file finder for Windows, macOS and Linux: find and remove duplicate photos and files safely.**

<img src="images/dupster-logo.svg" alt="Dupster logo: two overlapping documents" width="360"/>

[![Latest release](https://img.shields.io/github/v/release/karimz1/dupster?label=release)](https://github.com/karimz1/dupster/releases/latest)
[![CI](https://github.com/karimz1/dupster/actions/workflows/ci.yml/badge.svg)](https://github.com/karimz1/dupster/actions/workflows/ci.yml)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![Downloads](https://img.shields.io/github/downloads/karimz1/dupster/total?label=downloads)](https://github.com/karimz1/dupster/releases)
[![Windows | macOS | Linux](https://img.shields.io/badge/Windows%20%7C%20macOS%20%7C%20Linux-desktop%20app-0ea5e9)](#download)
[![Donate with PayPal](https://img.shields.io/badge/Donate-PayPal-00457C.svg?logo=paypal)](https://www.paypal.com/paypalme/KarimZouine972)

<img src="docs/images/results-list.webp" alt="Dupster desktop app showing 24 groups of duplicate files with thumbnails, the space you can free and a Move to Trash button" width="100%"/>

</div>

## What it does

Dupster scans a folder, finds files that are exactly the same (checked by content with SHA-256, not by name), and shows them side by side so you can decide what to keep. Removed copies go to the Trash or Recycle Bin first, so nothing is lost by accident; when you are sure, one click frees the disk space. It is a normal desktop app with a guided four-step window. No account, no ads, no install needed. If you live in the terminal, the same engine also comes as a fast TUI and CLI.

## Features

- **Safe by design**: one copy of every file is always kept. Copies go to the Trash or Recycle Bin. **Undo** puts them back (and any empty folders you also removed). **What was removed** lists every file, with its kept copy and SHA-256, and can be saved as a web page, plain text or JSON. **Free up space** then deletes for good only the copies Dupster just moved there, after asking you — Undo is no longer offered after that.
- **Exact duplicates only**: files are compared by content (size, then partial hashes, then full SHA-256), so different files with the same name are never mixed up.
- **See before you delete**: list, thumbnail grid, or side-by-side compare with previews of photos (JPEG, PNG, HEIC/HEIF, AVIF, WebP, TIFF, PSD, GIF, BMP, ICO, SVG, camera RAW) and a text view for documents and code.
- **Auto-select** keeps the oldest, newest or shortest-path copy, or tick files yourself. Search, and filter by photos, videos, music and documents. Review shows the filters of the scan; change them to scan again.
- **English, Deutsch, 简体中文**: follows your system language, switch any time under About. Light and dark mode.
- **Recent folders**: reopen a folder you scanned before; remove one or clear the list (with undo).
- **Also remove folders left empty** (off by default, remembered): after a cleanup, folders that hold nothing else go to the Trash too, never the scanned folder itself.
- **Windows Explorer integration**: right-click a folder and choose **Find duplicates with Dupster**.
- **Update check**: tells you when a new release is out; the portable Windows exe and the Linux AppImage can update themselves (checked against the release's SHA256SUMS).
- **Fast**: staged reads skip most of the data, SSD/NVMe drives are read in parallel.
- Free and open source (Apache 2.0). Nothing leaves your computer except the optional update check.

## Download

Pick the file for your system from the [latest release](https://github.com/karimz1/dupster/releases/latest). Everything is inside (Python, Qt, fonts): **nothing else to install**.

| System | Download | How to start |
| --- | --- | --- |
| **Windows 10/11** (installer) | [x64](https://github.com/karimz1/dupster/releases/latest/download/dupster-setup-windows-amd64.exe) · [ARM64](https://github.com/karimz1/dupster/releases/latest/download/dupster-setup-windows-arm64.exe) | Run the setup. Installs just for you (no admin rights) or for everyone; adds a Start Menu entry and the Explorer folder menu. |
| **Windows 10/11** (portable) | [x64](https://github.com/karimz1/dupster/releases/latest/download/dupster-gui-windows-amd64.exe) · [ARM64](https://github.com/karimz1/dupster/releases/latest/download/dupster-gui-windows-arm64.exe) | A single file, just double-click it. |
| **macOS 14+** | [Apple Silicon](https://github.com/karimz1/dupster/releases/latest/download/dupster-gui-darwin-arm64.dmg) · [Intel](https://github.com/karimz1/dupster/releases/latest/download/dupster-gui-darwin-amd64.dmg) | Open the .dmg and drag Dupster to Applications. |
| **Linux** | [x64](https://github.com/karimz1/dupster/releases/latest/download/dupster-gui-linux-amd64.AppImage) · [ARM64](https://github.com/karimz1/dupster/releases/latest/download/dupster-gui-linux-arm64.AppImage) | `chmod +x` the AppImage and run it. |

The apps are not code signed yet, so your system asks once: on Windows choose **More info → Run anyway**, on macOS right-click the app and choose **Open**. Each release has a `SHA256SUMS.txt` to verify downloads.

<details>
<summary>System requirements and troubleshooting</summary>

Windows 10 or 11; macOS 14 Sonoma or newer; Linux with glibc 2.35+ on x64 (Ubuntu 22.04+, Debian 12+, Fedora 36+) or glibc 2.39+ on ARM64 (Ubuntu 24.04+), an X11 or Wayland desktop with OpenGL/EGL drivers (always there on a desktop install), and FUSE to start AppImages directly (otherwise run it with `--appimage-extract-and-run`). Without working OpenGL (some VMs and remote sessions), start it with `QT_QUICK_BACKEND=software`.

With Python 3.15+ you can also install it with pip: `pip install "dupster-cli[gui]"`, then `dupster gui ~/Pictures`.

</details>

<p align="center">
  <img src="docs/images/installer-components.png" alt="Dupster Windows installer: choose Start Menu shortcut, desktop shortcut and the Explorer folder menu entry" width="460"/>
</p>

## How it works

1. **Choose a folder**: drop it on the window, pick one of your usual places or a recent folder, or right-click a folder in Explorer. Optionally only photos, videos, music or documents, and skip small files.
2. **Scan**: live progress; cancel any time.
3. **Review**: every group of identical files, with previews. Auto-select picks what to keep, or you choose.
4. **Clean up**: the copies go to the Trash or Recycle Bin. **Undo** puts them back, or **What was removed** shows a report you can export. Then **Free up space now** empties just those copies and shows how much space you got back.

Under the hood Dupster groups files by size, collapses hardlinks, compares the first, middle and last 4 KB, and only then computes a full SHA-256 for files that still match, so most files are never read in full.

## Screenshots

| | |
| --- | --- |
| <img src="docs/images/start.webp" alt="Start screen: drop a folder, usual places like Pictures and Downloads, and recent folders"/> | <img src="docs/images/scanning.webp" alt="Scanning a folder with live progress"/> |
| **Start**: drop a folder or reopen a recent one | **Scan**: live progress |
| <img src="docs/images/results-grid.webp" alt="Duplicate photos shown as a thumbnail grid"/> | <img src="docs/images/compare-photo.webp" alt="Compare view: two identical photos side by side with their SHA-256 fingerprint"/> |
| **Grid**: duplicate photos at a glance | **Compare**: side by side with the SHA-256 fingerprint |
| <img src="docs/images/compare-psd.webp" alt="Compare view previewing a Photoshop PSD file"/> | <img src="docs/images/compare-text.webp" alt="Compare view showing the text of two identical documents"/> |
| **Previews**: PSD, TIFF, HEIC, RAW and more | **Text compare** for documents and code |
| <img src="docs/images/done-trash.webp" alt="Done screen: copies moved to the Trash, with Undo, What was removed, and Free up space now"/> | <img src="docs/images/free-up-space-confirm.webp" alt="Confirmation before deleting the trashed copies for good"/> |
| **Done**: copies are in the Trash — Undo or export a report | **Free up space**: confirm once |
| <img src="docs/images/space-freed.webp" alt="Done screen: 404 MB freed, one copy of every file still in place"/> | <img src="docs/images/results-list-dark.webp" alt="Duplicate list in dark mode"/> |
| **Space freed** | **Dark mode** |
| <img src="docs/images/results-list-german.webp" alt="Dupster in German: Duplikate in der Listenansicht"/> | <img src="docs/images/results-list-chinese.webp" alt="Dupster in Simplified Chinese: duplicate list"/> |
| **Deutsch** | **简体中文** |

## FAQ

**Is Dupster free?**
Yes. It is free and open source under the Apache 2.0 license, with no ads, accounts or limits. If it saved you some space, you can [buy me a coffee via PayPal](https://www.paypal.com/paypalme/KarimZouine972).

**Is it safe? Does it delete files permanently?**
The desktop app never deletes right away: removed copies go to the Trash or Recycle Bin, and one copy of every file is always kept. **Undo** on the done screen puts them back (it skips and reports a file whose name is taken or that is no longer in the Trash). Only if you choose **Free up space now** (and confirm) are those copies deleted for good; Undo is then no longer offered. You can optionally also send folders left empty to the Trash. System folders are never touched. The desktop app has no dry-run option; the terminal and scripts still do. The terminal TUI deletes permanently after its own confirmation step.

**Which operating systems are supported?**
Windows 10 and 11 (x64 and ARM64), macOS 14 or newer (Apple Silicon and Intel), and Linux (x64 and ARM64) as an AppImage. The terminal version also runs on servers.

**Does it actually free disk space?**
Yes, once the copies leave the Trash. Dupster's **Free up space now** does exactly that for the copies it just moved, and shows the space you got back. Hardlinked copies share their data, so removing them frees nothing.

**How does it know two files are duplicates?**
By content, not by name or date: two files are a match only when their SHA-256 hashes are equal. You can add a byte-for-byte check in the terminal with `--verify`.

## For power users: terminal (TUI/CLI)

<p align="center">
  <img src="images/demo.gif" alt="Dupster terminal UI: scanning a folder and browsing duplicate groups with the keyboard" width="100%">
</p>

The same engine as a keyboard and mouse friendly terminal UI built with Textual, for macOS, Linux, Windows and servers. I built it because I wanted to actually see duplicate files before deleting them, without leaving the terminal or memorizing flags. Themes (Catppuccin Mocha by default), copy full paths, open files, JSON export, and SHA-256 proof for every group.

### Install the terminal version

**Homebrew** installs the matching release binary with Python bundled.

```bash
brew tap karimz1/tap
brew install karimz1/tap/dupster-cli
```

If you installed Dupster from the previous `karimz1/dupster` tap, switch once:

```bash
brew tap karimz1/tap
brew info karimz1/tap/dupster-cli
brew uninstall karimz1/dupster/dupster-cli
brew install karimz1/tap/dupster-cli
```

**Standalone terminal binary**

Every [release](https://github.com/karimz1/dupster/releases/latest) ships a single executable per platform that bundles its own Python runtime, so you do not need Python installed.

| Platform | x86-64 (Intel / AMD) | ARM64 |
| --- | --- | --- |
| Linux | `dupster-linux-amd64` | `dupster-linux-arm64` |
| macOS | `dupster-darwin-amd64` | `dupster-darwin-arm64` (Apple Silicon) |
| Windows | `dupster-windows-amd64.exe` | `dupster-windows-arm64.exe` |

Download the file that matches your system. Double-click the Windows EXE, enter a folder path, and press Enter to scan. Press `q` while the folder field is empty to quit immediately. You can also run the executable from the terminal using the examples below.

A `SHA256SUMS.txt` file is attached to each release if you want to verify the download.

The binaries are not code signed yet, so your OS may warn you the first time you run one:

- **macOS:** Gatekeeper blocks files downloaded in a browser. Run `xattr -d com.apple.quarantine ./dupster-darwin-arm64` once, or allow it under System Settings > Privacy & Security.
- **Windows:** SmartScreen may show "Windows protected your PC". Choose **More info**, then **Run anyway**. Windows is new in the standalone binaries, so please report anything odd.

**From source**

Requires Python 3.15 or newer.

```bash
git clone https://github.com/karimz1/dupster.git
cd dupster
pip install .
```

#### Terminal usage

**Windows standalone (PowerShell)**

```powershell
.\dupster-windows-amd64.exe "$env:USERPROFILE\Downloads"
.\dupster-windows-amd64.exe --help
```

**Linux and macOS standalone**

Use the downloaded filename in place of `dupster-linux-amd64` if yours differs.

```bash
chmod +x dupster-linux-amd64
./dupster-linux-amd64 ~/Downloads
./dupster-linux-amd64 --help
```

**Installed CLI**

```bash
dupster ~/Downloads
dupster ~/Pictures --verify
dupster /mnt/backup --workers 1
dupster ~/src --min-size 1048576
dupster ~/src --follow-symlinks
dupster --help
```

#### TUI controls

- `s`: scan again.
- `?`: show or hide the right-side help and keys panel.
- `h` / `l` or left / right arrows: move between duplicate groups and files.
- `g`: jump to the top of the active list.
- `G`: jump to the bottom of the active list.
- `ctrl+p`: search commands.
- `t`: change theme.
- `v`: toggle between the default compact rows and detailed rows for duplicate groups and files.
- `o`: open selected file.
- `c`: copy selected file's full path.
- `e`: export the completed scan as JSON. You can also find **Export Results as JSON** with `ctrl+p`.
- `i`: choose one file to keep, then preview deleting duplicates in the selected group.
- `d`: preview deleting duplicates across all groups, keeping one file per group.
- `q`: quit.

The footer stays compact by default with the most useful controls. Press `?` to open the right-side help and keys panel. The footer also shows the version and a clickable `karimz1/dupster` GitHub button when there is enough terminal space.

#### Export scan results

Run a scan and save the results without opening the TUI:

```bash
dupster ~/Downloads --export-json duplicates.json
```

In the TUI, press `e` after a scan, enter a destination path, and press Enter. Both methods create the same report with the scan root, file and group counts, SHA-256 hashes, group sizes in bytes, and absolute file paths. Pick a new filename if the destination already exists.

#### Themes

Dupster supports Textual themes and starts with Catppuccin Mocha. Press `t` to open the theme picker. Moving through the list previews each theme across the full TUI after a short pause, so browsing stays smooth. Press Enter to keep the theme, or Escape to restore the previous one.

Your selected theme is saved in `~/.config/dupster/config.json`.

#### Recommended Terminal

> [!TIP]
> Dupster works in any modern terminal, but the TUI feels best in a GPU-accelerated terminal emulator. I personally use and recommend [Ghostty](https://ghostty.org/) for a fast, crisp, and modern terminal experience.

#### Performance Since 0.0.8

Version `0.0.8` made Dupster much faster by avoiding full reads for files that cannot be duplicates. The staged scanner checks size, inode, partial hashes, and only then full SHA-256. Benchmarks verify that the new scanner returns the same duplicate groups as the old full-read approach.

| Corpus | Files | Before `0.0.8` | Since `0.0.8` | Speedup | Bytes read |
| -------- | ------- | ---------------- | --------------- | --------- | ------------ |
| `~/Downloads`, mostly large installers and media | 167 | 5.59 s | **0.07 s** | **79.9x** | 8.3 GB to 13.9 MB |
| Generated mixed tree | 8,003 | 6.06 s | **0.67 s** | **9.1x** | 4.5 GB to 647.3 MB |
| pnpm project tree, worst case | 81,377 | 15.14 s | **5.64 s** | **2.7x** | 1.8 GB to 986 MB |

On the generated benchmark, Dupster reads 7.2x less file data and a warm in-session rescan takes 0.30 s.

You can test the performance claim locally:

```bash
uv run tools/benchmark.py --generate temp/bench --files 8000
```

#### Notes

- The TUI deletes files permanently after its confirmation step. The desktop app moves them to the Trash.
- Symlinks are skipped by default. Use `--follow-symlinks` if you need them.
- Hardlinked files can appear as duplicate groups, but deleting them does not free extra disk space.
- SSD and NVMe drives get concurrent reads; spinning disks a single ordered reader. Override with `--workers` or `DUPSTER_DEVICE_TYPE=hdd`.
- For huge non-interactive batch jobs, also compare tools like [fclones](https://github.com/pkolaczk/fclones), [fdupes](https://github.com/adrianlopezroche/fdupes), and [rdfind](https://github.com/pauldreik/rdfind).

## Featured on

[![AwesomeTUI.com](https://img.shields.io/badge/AwesomeTUI.com-Listed-8A2BE2.svg)](https://awesometui.com/dupster)
[![awesome-tuis](https://img.shields.io/badge/awesomeTUIs-Github-8A2BE2.svg)](https://github.com/rothgar/awesome-tuis)
[![Featured on LinuxLinks](https://img.shields.io/badge/Featured%20on-LinuxLinks-2EA44F.svg)](https://www.linuxlinks.com/dupster-duplicate-file-finder/)
[![Featured on PitchHut](https://img.shields.io/badge/Featured%20on-PitchHut-2EA44F.svg)](https://www.pitchhut.com/project/dupster-duplicate-file-finder)
[![Dupster | AlternativeTo](https://alternativeto.net/static/badges/badge-compact-dark.svg)](https://alternativeto.net/software/dupster/about/?utm_source=badge&utm_medium=referral)

## Development

Development and builds require Python 3.15 or newer. The repository and GitHub Actions use the exact version pinned in [`.python-version`](.python-version). If it's missing locally, `uv sync` can download it.

```bash
uv sync --extra dev
uv run pytest -v
uv sync --extra dev --extra gui --extra gui-test   # desktop app and its UI tests
QT_QPA_PLATFORM=offscreen uv run pytest tests/gui -v
uv run tools/generate_gui_demo.py temp/demo-home     # needs Pillow
xvfb-run -a uv run tools/gui_screenshots.py temp/demo-home temp/screenshots
uv run tools/i18n.py update && uv run tools/i18n.py release   # after changing UI text
uv pip install pyinstaller && uv run tools/build_gui.py       # desktop app for this OS
uv run tools/benchmark.py ~/Downloads
uv run tools/benchmark.py --generate temp/bench --files 8000
```

The scanner tests compare the staged pipeline against a brute-force reference over generated adversarial trees.

To build a standalone executable, use Python 3.15 or newer with PyInstaller. The finished executable bundles Python.

On Windows, run this from the repository root in PowerShell with `uv` installed:

```powershell
.\build.ps1
```

The script sets up the pinned Python version, installs PyInstaller, and builds and smoke-tests the EXE in `dist\`.

If your PowerShell execution policy blocks the script, run it with a policy override for this invocation:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\build.ps1
```

On Linux and macOS, run this from the repository root with `uv` installed:

```bash
bash build.sh
```

The result is written to `dist/` as `dupster-<os>-<arch>`. The [Standalone Binaries](.github/workflows/standalone-binaries.yml) workflow uses these same scripts to build all six targets on release tags. Run it manually from the Actions tab to try the packaging.

## Support and author

Made by [Karim Zouine](https://github.com/karimz1). If Dupster helped you, [donate via PayPal](https://www.paypal.com/paypalme/KarimZouine972), [sponsor on GitHub](https://github.com/sponsors/karimz1) or [buy me a coffee](https://buymeacoffee.com/karimz1), and star the repo. Thanks to everyone trying, packaging, starring, and sharing Dupster.

**License:** [Apache 2.0](LICENSE)
