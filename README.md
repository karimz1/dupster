<div align="center">

# Dupster - The lazy way to find duplicates in your Terminal

<img src="images/dupster-logo.svg" alt="Dupster logo" width="500"/>

**Dupster is a fast open source duplicate file finder with a modern terminal UI for macOS and Linux.**

Use it to scan folders, review duplicate files, copy full file paths, open files, and safely preview cleanup from the command line. Made from a lazy terminal guy, that got sick of remembering all commands.

<p>
  <a href="images/demo.gif">
    <img src="images/demo.gif" alt="dupster tui demo" width="100%">
  </a>
</p>

[![CI](https://github.com/karimz1/dupster/actions/workflows/ci.yml/badge.svg)](https://github.com/karimz1/dupster/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)
[![Standalone binaries for Windows, macOS, and Linux](https://img.shields.io/badge/Binaries-Windows%20%7C%20macOS%20%7C%20Linux-blue)](https://github.com/karimz1/dupster/releases/latest)
[![Release](https://img.shields.io/github/v/release/karimz1/dupster)](https://github.com/karimz1/dupster/releases)
[![Homebrew](https://img.shields.io/badge/Homebrew-official%20tap-orange.svg)](https://github.com/karimz1/homebrew-tap)
[![Sponsor](https://img.shields.io/badge/Sponsor-GitHub-pink.svg)](https://github.com/sponsors/karimz1)

<p>
  <a href="https://buymeacoffee.com/karimz1">
    <img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me a Coffee" height="56" />
  </a>
</p>

<p>Dupster got Listed / Featured on</p>

[![AwesomeTUI.com](https://img.shields.io/badge/AwesomeTUI.com-Listed-8A2BE2.svg?style=for-the-badge)](https://awesometui.com/dupster)
[![awesome-tuis](https://img.shields.io/badge/awesomeTUIs-Github-8A2BE2.svg?style=for-the-badge)](https://github.com/rothgar/awesome-tuis)
[![Featured on LinuxLinks](https://img.shields.io/badge/Featured%20on-LinuxLinks-2EA44F.svg?style=for-the-badge)](https://www.linuxlinks.com/dupster-duplicate-file-finder/)
[![Featured on PitchHut](https://img.shields.io/badge/Featured%20on-PitchHut-2EA44F.svg?style=for-the-badge)](https://www.pitchhut.com/project/dupster-duplicate-file-finder)

[![Dupster | AlternativeTo](https://alternativeto.net/static/badges/badge-compact-dark.svg)](https://alternativeto.net/software/dupster/about/?utm_source=badge&utm_medium=referral)

</div>

------

### Why I Built This

I built Dupster because I wanted to actually see duplicate files before deleting them, without leaving the terminal. It is for people who like the speed of a CLI but still want the visual confidence of a small desktop app when cleaning real folders, servers, drives, media libraries, and backups.

I also wanted a duplicate file finder that does not make you memorize flags just to do the basic thing safely.

------

### Features

- Fast duplicate file detection with staged reads.
- Modern keyboard and mouse friendly TUI built with Textual.
- Theme support, with Catppuccin Mocha as the default.
- Smooth terminal rendering with throttled progress updates.
- Safe delete previews before removing duplicate files.
- Copy full file paths for use in another terminal tab or editor.
- SHA-256 proof for files that are truly identical.
- Works well for disk cleanup on macOS, Linux, servers, project folders, media folders, and backups.

------

### Install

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

**Standalone binary**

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

### Terminal usage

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

### Desktop app (preview)

Not a terminal person? The desktop app is a guided window on the same engine as the TUI. It looks and works the same on Windows, macOS and Linux, in light and dark mode, in English, German (Deutsch) and Simplified Chinese (简体中文).

**Download, nothing to install.** Every release has the desktop app with Python, Qt and the fonts inside:

| Platform | File | How to start it |
| --- | --- | --- |
| Windows | `dupster-setup-windows-amd64.exe` / `-arm64.exe` | Installer: Start Menu entry, optional desktop shortcut, "Find duplicates with Dupster" when you right-click a folder in Explorer. Installs just for you (no admin rights) or for everyone. |
| Windows | `dupster-gui-windows-amd64.exe` / `-arm64.exe` | Portable: a single file, double-click it. |
| macOS | `dupster-gui-darwin-arm64.dmg` (Apple Silicon) / `-amd64.dmg` (Intel) | Open it and drag Dupster to Applications. |
| Linux | `dupster-gui-linux-amd64.AppImage` / `-arm64.AppImage` | `chmod +x` the file and run it. |

What your system needs: Windows 10 or 11; macOS 14 Sonoma or newer; Linux with glibc 2.35+ (x86-64, e.g. Ubuntu 22.04+, Debian 12+, Fedora 36+) or glibc 2.39+ (ARM64, e.g. Ubuntu 24.04+), an X11 or Wayland desktop with OpenGL/EGL drivers (always there on a desktop install), and FUSE to start AppImages directly (otherwise run it with `--appimage-extract-and-run`). Without working OpenGL (some VMs and remote sessions), start it with `QT_QUICK_BACKEND=software`. The builds are not code signed yet, so Windows SmartScreen and macOS Gatekeeper ask once (macOS: right-click the app, then **Open**).

**Or with pip:**

```bash
pip install "dupster-cli[gui]"
dupster gui ~/Pictures
```

1. **Choose a folder**: drop it on the window, pick one of your usual places, or reopen a recent folder. You can limit the scan to photos, videos, music or documents and skip small files.
2. **Scan**: live progress while Dupster finds and compares files. Cancel at any time.
3. **Review**: every duplicate group as a list, a thumbnail grid, or side by side. Search, filter by type, and let Auto-select pick what to keep (oldest, newest or shortest path), or tick files yourself. One copy of every file is always kept.
4. **Clean up**: removed copies go to the Trash or Recycle Bin, so you can restore them. A dry run shows what would happen without touching anything. The space is freed once the Trash is emptied: the done screen offers **Free up space now**, which deletes for good only the copies Dupster just moved there (after a "this can't be undone" confirmation) and shows how much space you got back. If Dupster cannot find them in the Trash, it opens the Trash for you instead.

Compare shows each group's SHA-256 "digital fingerprint" and previews of photos (JPEG, PNG, HEIC/HEIF, AVIF, WebP, TIFF, PSD, GIF, BMP, ICO, SVG and the built-in preview of camera RAW files) and of text and code files. Files without a preview just show their details.

The app checks GitHub for a newer release when it starts (only the version number is fetched, and you can turn it off under About). Standalone builds can update themselves after checking the release's SHA256SUMS.txt; pip and Homebrew installs get a link to the release page.

The language follows your system and can be changed under About. Recent folders are kept in a small database in your user data folder (remove one with the x, or clear them all; Clear can be undone).

The pip install needs PySide6 6.12 or newer (on Linux ARM64 that means glibc 2.39+).

### TUI controls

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

### Export scan results

Run a scan and save the results without opening the TUI:

```bash
dupster ~/Downloads --export-json duplicates.json
```

In the TUI, press `e` after a scan, enter a destination path, and press Enter. Both methods create the same report with the scan root, file and group counts, SHA-256 hashes, group sizes in bytes, and absolute file paths. Pick a new filename if the destination already exists.

------

### Themes

Dupster supports Textual themes and starts with Catppuccin Mocha. Press `t` to open the theme picker. Moving through the list previews each theme across the full TUI after a short pause, so browsing stays smooth. Press Enter to keep the theme, or Escape to restore the previous one.

Your selected theme is saved in `~/.config/dupster/config.json`.

------

### Recommended Terminal

> [!TIP]
> Dupster works in any modern terminal, but the TUI feels best in a GPU-accelerated terminal emulator. I personally use and recommend [Ghostty](https://ghostty.org/) for a fast, crisp, and modern terminal experience.

------

### Performance Since 0.0.8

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

------

### How It Works

Dupster is a Python duplicate finder that reduces disk I/O before doing expensive proof work:

1. Group files by size.
2. Collapse hardlinked files by inode.
3. Hash the first 4 KB.
4. Hash the middle and last 4 KB.
5. Full SHA-256 only for files that still match.
6. Optional byte-for-byte verification with `--verify`.

SSD and NVMe drives get concurrent reads. Spinning disks get a single ordered reader to reduce seek overhead. You can override this with `--workers` or `DUPSTER_DEVICE_TYPE=hdd`.

------

### Notes

- The TUI deletes files permanently after its confirmation step. The desktop app moves them to the Trash.
- Symlinks are skipped by default. Use `--follow-symlinks` if you need them.
- Hardlinked files can appear as duplicate groups, but deleting them does not free extra disk space.
- Hashes are cached for the current session only.
- Terminal rendering depends on the emulator. Dupster keeps the UI responsive by avoiding unnecessary redraws.
- For huge non-interactive batch jobs, also compare tools like [fclones](https://github.com/pkolaczk/fclones), [fdupes](https://github.com/adrianlopezroche/fdupes), and [rdfind](https://github.com/pauldreik/rdfind).

------

### Development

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

Thanks to everyone trying, packaging, starring, and sharing Dupster.

**Author:** [Karim Zouine](https://github.com/karimz1)

**License:** Apache 2.0
