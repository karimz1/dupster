# Changelog

All notable changes to Dupster will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.2.1]

### Added
- Desktop app: open technical details when an update check, installation, scan, or file removal fails. The error dialog also links to GitHub Issues.

## [1.2.0]

### Added
- Windows desktop app: install updates from inside Dupster when it was installed with the NSIS setup. Dupster checks the download before starting the installer.
- Desktop app: read the new version's release notes from the update banner.
- GitHub releases: find the desktop and terminal downloads in separate platform tables.

### Changed
- Desktop app: adjust interface scaling live in Settings and use the revised Review layout.

## [1.0.0] - 2026-12-04

First major stable release of Dupster.

### Added
- Desktop app: multi-select extension filter in Review while keeping scroll position when marking or filtering files.
- Desktop app: scrollable details dialog for skipped cleanup items and clearer Trash cleanup notifications.
- Documentation & community files: `CODE_OF_CONDUCT.md`, `SECURITY.md`, and split `docs/` pages (`cli-and-tui.md`, `screenshots.md`, `faq.md`).

### Changed
- Desktop app: improved layout responsiveness on smaller and narrower windows so action bars, previews, and dialogs remain accessible.
- Windows packaging: added `-Installer` support to `build.ps1` and website/download metadata (`dupster.karimzouine.com`).

### Fixed
- Desktop app: `dupster gui --self-test` exits cleanly via `app.exit(...)` without leaving a stray Qt Quit event that broke subsequent `QEventLoop` waits.

## [0.3.0] - 2026-12-04

Includes the desktop file extension filter introduced in 0.2.1. In Review, choose an extension from the duplicate scan results to narrow the results and the files selected for the Trash.

## [0.2.0] - 2026-12-03

First stable release of the Dupster desktop app for Windows, macOS and Linux.

This includes everything from the 0.2.0 release candidates, plus the changes below.

### Added
- Desktop app: the steps at the top (Choose folder, Scan, Review, Done) are clickable, also with the keyboard (Tab, Enter, Alt+1..4) and screen readers. Steps you cannot go to yet are disabled.
- Desktop app: Review shows the filters of the scan as chips (folder, file type, size, hidden files). "Change filters" opens the same options as the start screen and scans again; it asks first when files were picked by hand.
- Desktop app: "Also remove folders left empty" when moving to the Trash (off by default, remembered). Only folders with nothing left in them (`.DS_Store`, `Thumbs.db` and `desktop.ini` aside) inside the scanned folder go, never the scanned folder itself or system folders. "Free up space now" deletes them too. The TUI has `--remove-empty-folders`.
- Desktop app: "Undo" on the done screen puts the copies (and removed folders) back from the Trash, skipping and reporting anything whose name is taken or that is no longer in the Trash. Not offered after "Free up space now".
- Desktop app: "What was removed" lists every removed file with its size, the kept copy, the SHA-256, the time and what happened, and saves it as a web page, plain text or JSON. Removals are also kept in a local history.

### Changed
- Desktop app: the Start button sits in an action bar that is always visible, plus one on the "ready to scan" card; scrollbars are always visible when there is more to see. The start screen fits without scrolling at 1024x768.
- Windows installer: crisp artwork on high-DPI screens. The welcome/finish sidebar and the header come in an exact size for 100, 125, 150, 175, 200 and 250 % display scale (drawn from the vector logo, only ever scaled down), the installer is per-monitor DPI aware and picks the set for its screen, and the icon has DIB frames from 16 to 128 px plus a 256 px PNG.
- Desktop app: opens maximized (not full screen) and remembers whether you left it maximized and its size.
- Desktop app: "Scan another folder" is now "Start a new search".
- Desktop app: the "A tool by Karim Zouine" footer is gone; About says "An independent project by Karim Zouine, developed in his spare time."

### Removed
- Desktop app: the dry run option. The core `dry_run` stays for scripts.

## [0.2.0-rc.2] - 2026-12-03

Release candidate for testing the desktop app downloads.

Since rc.1: the release only carries the apps and SHA256SUMS.txt (rc.1 also
got the clean-machine test screenshots attached), and the README presents the
desktop app first.

### Added
- Desktop app preview: `dupster gui [FOLDER]` (install with `pip install "dupster-cli[gui]"`). A guided, beginner friendly window built with PySide6 and Qt Quick that looks the same on every OS, with light and dark mode:
  - Start screen with a drop zone, popular places, recent folders, file type and minimum size options.
  - Live scan progress with cancel.
  - Results as a list, a thumbnail grid, or side by side, with summary cards, search, type filters, sorting and a preview pane.
  - Auto-select rules: keep the oldest, the newest, or the shortest path.
  - Move to Trash (Recycle Bin on Windows) with a confirmation and a dry run, plus a plain reminder to empty the Trash to free the space, with an "Open Trash" button.
  - Previews for JPEG, PNG, HEIC/HEIF, AVIF, WebP, TIFF, PSD, GIF, BMP, ICO, SVG and camera RAW, generated off the UI thread and cached; text and code files show their content side by side; files without a preview show no preview box.
  - The SHA-256 "digital fingerprint" of each group, with a copy button.
  - An About dialog with the version, a GitHub link, a Support (donate) button and a "A tool by Karim Zouine" footer.
  - Update check against GitHub Releases (stable releases only, off the UI thread, silent on errors, can be turned off). Standalone builds update themselves after verifying SHA256SUMS.txt; other installs open the release page.
- Free up space in two steps: after moving copies to the Trash, "Free up space now" permanently deletes only those copies (found again via their Trash location and checked by size and modification time), behind a "can't be undone" confirmation, and shows the space freed. Falls back to "Open Trash" when the copies cannot be found.
- The desktop app speaks English, German and Simplified Chinese: it follows the system language, can be switched under About and remembers the choice. Plurals, sizes, numbers and dates follow the language. Chinese text uses a bundled font (a subset of Noto Sans CJK SC).
- Start screen: recent folders are stored in SQLite (newest first, no duplicates, missing folders marked, a broken database is set aside and started fresh), the list scrolls, single entries can be removed, and "Clear" can be undone. The layout adapts to narrow windows.
- Self-contained desktop app downloads: a portable exe and an NSIS installer for Windows (amd64 and arm64; per-user or all-users, Start Menu and optional desktop shortcut, Add/Remove Programs entry, Explorer "Find duplicates with Dupster" folder menu, English/German/Chinese), a .dmg for macOS and an AppImage for Linux, with Python, Qt, Pillow, pillow-heif and fonts bundled. `--version` and `--self-test` for packaging checks.
- CI builds every app for every pull request, tests the downloads on clean runners (including a silent install and uninstall on Windows), uploads them as artifacts for 3 days and lists them in the run summary. A new push cancels the previous run; release tags always finish.
- A shared cleanup service: one place that removes files, validates every plan first, and never removes the last copy of a file, a protected system file, a file that changed since the scan, or a path that is the same file as its keeper.
- `include` filter for the scanner, used for file type scans.

### Changed
- The TUI deletes through the shared cleanup service. It still deletes permanently, but now refuses unsafe plans.

## [0.2.0-rc.1] - 2026-12-03

First release candidate of the desktop app; superseded by 0.2.0-rc.2.

## [0.1.0] - 2026-11-29

### Added
- Export duplicate groups as JSON with `--export-json` or by pressing `e` after a scan in the TUI.
- Standalone Windows executables include the Dupster icon, version information, and a folder prompt.
- `build.ps1` for Windows and `build.sh` for macOS and Linux build and smoke-test the same executables as GitHub Actions.

### Changed
- Homebrew uses `karimz1/tap/dupster-cli` and installs the matching release binary with Python bundled.
- GitHub releases go public after all six executables and their SHA-256 checksums upload successfully.
- Source installs and builds require Python 3.15 or newer. Local builds and CI use the patch version pinned in `.python-version`.

### Fixed
- The right-hand result list shows full absolute paths and wraps long paths.
- The scan summary displays its text without literal formatting tags.
- The package, CLI and executable all report the same version.

## [0.0.9]

### Added
- Standalone executables for Linux, macOS, and Windows on x86-64 and ARM64.
- Live file counts and an indeterminate progress bar while walking the scan folder.

### Fixed
- Rescanning keeps the UI responsive, and quitting cancels the scan. `Ctrl+C` exits with status 130.

## [0.0.8] - 2026-09-12

### Added
- Staged duplicate detection: files are grouped by size, then by inode, then by partial hashes, and only survivors get a full SHA-256
- Per-drive read scheduling, with a deep queue on SSD and a single inode-ordered reader on spinning disks
- `--workers`, `--min-size`, `--verify` and `--follow-symlinks` flags
- `--verify` confirms matches with a lockstep byte-for-byte comparison
- In-session hash cache, so the rescan after a delete is close to instant
- Scan summary in the UI showing files seen, bytes read and how much was skipped
- `tools/benchmark.py` for timing the scanner against the old approach
- Differential test suite comparing the pipeline against a brute-force reference
- New Dupster logo for the README and TUI branding
- Textual theme support with Catppuccin Mocha as the default
- Theme picker with debounced live previews across the full UI
- Saved theme preference in `~/.config/dupster/config.json`
- `c` shortcut and command palette action to copy the selected file's full path
- `?` shortcut and command palette action to show or hide the right-side help and keys panel
- Left and right arrow shortcuts for switching panes alongside `h` and `l`
- `g` and `G` shortcuts to jump to the top or bottom of the active list
- Clickable `karimz1/dupster` GitHub footer action

### Changed
- Symlinks are no longer reported as duplicates by default, use `--follow-symlinks` for the old behaviour
- Directory walking uses `os.scandir`, dropping a redundant stat syscall per file
- Duplicate group sizes come from the scan instead of being re-stated on every UI redraw
- Compact rows are now the default for duplicate groups and files
- Header and footer layout is tighter, calmer by default, and more responsive on small terminals
- Delete actions now use clearer group versus all-groups wording
- README is shorter, SEO friendly, and mentions the LinuxLinks feature
- CI and local development now use `uv` with `pyproject.toml` and `uv.lock` instead of duplicate requirements files

### Fixed
- Hardlinked files that were the only members of a size group are no longer missed
- Theme changes now apply to the full TUI background and controls
- Highlight and hover colors now better match the active theme
- Group delete flow now asks what to keep before deleting the other duplicates
- Destructive delete previews now confirm with `y` instead of Enter

## [0.0.7] - 2026-01-08

### Added
- Modern Python packaging with `pyproject.toml` and `setup.py`
- `--version` flag to display current version
- Professional README with badges, comparison table, and use cases
- Separated development dependency metadata for contributors
- Code quality tools: Black and Ruff configurations
- CHANGELOG for tracking releases
- CONTRIBUTING guidelines for contributors
- Comprehensive CI/CD with linting and multi-OS testing (Ubuntu + macOS)
- Automatic GitHub releases on tag push
- GitHub Sponsors badge

### Changed
- Requirements now have version constraints for reproducibility
- Improved Homebrew formula generation with modern Python 3.11
- Enhanced developer documentation in DEV_README.md
- Updated all "we" to "I" (solo project by Karim Zouine)

### Improved
- CI workflow with separate linting job
- Homebrew release workflow creates GitHub releases automatically
- All code formatted with Black

[0.0.8]: https://github.com/karimz1/dupster/releases/tag/v0.0.8
[0.0.7]: https://github.com/karimz1/dupster/releases/tag/v0.0.7
