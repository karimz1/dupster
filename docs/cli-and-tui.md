# Dupster Terminal UI (TUI) & CLI Guide

Dupster ships the same staged SHA-256 duplicate scanner as an interactive Textual TUI and command-line tool for Linux, macOS, Windows, and headless servers.

<p align="center">
  <img src="../images/demo.gif" alt="Dupster terminal UI scanning a folder and browsing duplicate groups" width="100%">
</p>

## Installation

### Homebrew (macOS / Linux)

```bash
brew tap karimz1/tap
brew install karimz1/tap/dupster-cli
```

If you previously installed from `karimz1/dupster`, switch taps once:

```bash
brew tap karimz1/tap
brew uninstall karimz1/dupster/dupster-cli
brew install karimz1/tap/dupster-cli
```

### Standalone Binaries (No Python Required)

Get the matching build at **[dupster.karimzouine.com/download](https://dupster.karimzouine.com/download)** or from the [latest GitHub release](https://github.com/karimz1/dupster/releases/latest) (single-file executables with Python bundled):

| Platform | x86-64 (Intel / AMD) | ARM64 |
| --- | --- | --- |
| Linux | `dupster-linux-amd64` | `dupster-linux-arm64` |
| macOS | `dupster-darwin-amd64` | `dupster-darwin-arm64` |
| Windows | `dupster-windows-amd64.exe` | `dupster-windows-arm64.exe` |

Each release includes `SHA256SUMS.txt` to verify downloads.

Because the binaries are not code-signed yet:
- **macOS:** clear the quarantine flag once (`xattr -d com.apple.quarantine ./dupster-darwin-arm64`) or allow the binary in **System Settings → Privacy & Security**.
- **Windows:** SmartScreen may warn once — select **More info → Run anyway**. Double-clicking the `.exe` prompts for a folder path (press `q` on an empty prompt to quit).

### pip / From Source

Requires Python 3.15 or newer:

```bash
pip install dupster-cli
# or with the desktop GUI:
pip install "dupster-cli[gui]"
```

From source:

```bash
git clone https://github.com/karimz1/dupster.git
cd dupster
pip install .
```

## CLI Usage

```bash
# Launch the interactive TUI on a folder
dupster ~/Downloads

# Also verify SHA-256 matches byte-for-byte
dupster ~/Pictures --verify

# Force single-worker sequential reads (useful on HDDs or NAS)
dupster /mnt/backup --workers 1

# Ignore files smaller than 1 MB
dupster ~/src --min-size 1048576

# Follow symbolic links (skipped by default)
dupster ~/src --follow-symlinks

# Delete empty folders left behind after cleanup (never the scan root)
dupster ~/Downloads --remove-empty-folders

# Scan and export JSON without launching the TUI
dupster ~/Downloads --export-json duplicates.json

# Launch the desktop GUI from CLI
dupster gui ~/Pictures
```

Run `dupster --help` for the full option list.

On Windows standalone binaries (PowerShell):

```powershell
.\dupster-windows-amd64.exe "$env:USERPROFILE\Downloads"
.\dupster-windows-amd64.exe --help
```

On Linux/macOS standalone binaries:

```bash
chmod +x dupster-linux-amd64
./dupster-linux-amd64 ~/Downloads
```

## TUI Keyboard Shortcuts

| Key | Action |
| --- | --- |
| `h` / `l` or `←` / `→` | Switch between duplicate groups and files |
| `g` / `G` | Jump to top / bottom of the active list |
| `v` | Toggle compact vs. detailed rows |
| `o` | Open selected file |
| `c` | Copy selected file's full path |
| `i` | Pick one file to keep and preview deleting duplicates in the selected group |
| `d` | Preview deleting duplicates across all groups (keeps one file per group) |
| `e` | Export completed scan results to JSON |
| `s` | Scan again |
| `t` | Change theme (saved to `~/.config/dupster/config.json`) |
| `ctrl+p` | Open command palette |
| `?` | Toggle the help and shortcuts panel |
| `q` | Quit |

> **Terminal recommendation:** Dupster works in any modern terminal; GPU-accelerated terminals such as [Ghostty](https://ghostty.org/) render the Textual TUI especially smoothly.

## Notes

- **Trash vs. permanent delete:** The desktop app moves duplicates to the OS Trash / Recycle Bin first. The terminal TUI deletes files permanently after confirmation.
- **Symlinks & hardlinks:** Symlinks are skipped by default (`--follow-symlinks` enables them). Hardlinked files point to the same data on disk, so deleting one does not free extra space.
- **Drive scheduling:** SSDs and NVMe drives are read concurrently; spinning disks default to a single ordered reader. Override with `--workers` or `DUPSTER_DEVICE_TYPE=hdd`.
- **Alternatives:** For massive non-interactive batch pipelines, also check [fclones](https://github.com/pkolaczk/fclones), [fdupes](https://github.com/adrianlopezroche/fdupes), and [rdfind](https://github.com/pauldreik/rdfind).

---

[Back to README](../README.md)
