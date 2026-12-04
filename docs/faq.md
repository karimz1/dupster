# FAQ, Requirements & Performance

## Frequently Asked Questions

### Is Dupster free?
Yes. Dupster is open source under the [Apache 2.0 license](../LICENSE) — no ads, no accounts, and no scan limits.

### Does Dupster delete files permanently?
The **desktop app** never deletes immediately. Removed copies are moved to your Trash / Recycle Bin first, and one copy of every file is always kept. On the **Done** screen you can:
- **Undo** the move to put files (and any empty folders you chose to remove) back. Files whose destination name is already taken or that were removed from Trash are skipped and reported.
- **Export a report** of what was removed (HTML, plain text, or JSON) including each kept copy and SHA-256 hash.
- Choose **Free up space now** (with confirmation) to permanently delete only the copies Dupster just moved to Trash. Undo is disabled after that.

System directories are never touched. The **terminal TUI** deletes permanently after its own confirmation step.

### How does Dupster decide two files are duplicates?
Strictly by file content, never by filename or modification date. Two files match only when their sizes and SHA-256 hashes match. In the CLI/TUI, `--verify` adds a final byte-for-byte comparison.

### Does removing duplicates always free disk space?
Yes, once files leave the Trash / Recycle Bin. Note that hardlinked files already share the same underlying disk blocks, so removing a hardlink does not free additional space.

### What data leaves my computer?
None. All scanning and hashing happen locally. The only optional network request is checking GitHub Releases for a newer version, which can be disabled under **About**. Desktop self-updates (Windows portable `.exe` and Linux `.AppImage`) verify downloaded binaries against the release's `SHA256SUMS.txt`.

---

## System Requirements & Troubleshooting

- **Windows:** Windows 10 or 11 (x64 or ARM64).
- **macOS:** macOS 14 Sonoma or newer (Apple Silicon or Intel).
- **Linux:** x64 with glibc 2.35+ (Ubuntu 22.04+, Debian 12+, Fedora 36+) or ARM64 with glibc 2.39+ (Ubuntu 24.04+), an X11 or Wayland desktop with OpenGL/EGL drivers, and FUSE to run AppImages directly.

**Troubleshooting:**
- **AppImage without FUSE:** run `./dupster-gui-*.AppImage --appimage-extract-and-run`.
- **VMs or remote sessions without working OpenGL:** start with `QT_QUICK_BACKEND=software`.
- **Unsigned app warnings:** on Windows click **More info → Run anyway**; on macOS right-click the app and choose **Open**.

---

## How the Staged Scanner Works & Benchmarks

Instead of hashing every file in full, Dupster filters candidates in stages:

1. Group files by exact byte size (unique sizes are skipped immediately).
2. Collapse hardlinks sharing the same device and inode.
3. Hash the first, middle, and last 4 KB of remaining candidates.
4. Compute full SHA-256 only for files whose partial hashes still match.

On SSD/NVMe drives, reads run concurrently; on spinning HDDs, reads are serialized in inode order to reduce seeking.

Benchmarks comparing the staged pipeline (introduced in `0.0.8`) against full-file reads on the same corpora:

| Corpus | Files | Before `0.0.8` | Staged Scanner | Speedup | Bytes Read |
| --- | --- | --- | --- | --- | --- |
| `~/Downloads` (installers & media) | 167 | 5.59 s | **0.07 s** | **79.9x** | 8.3 GB → 13.9 MB |
| Generated mixed tree | 8,003 | 6.06 s | **0.67 s** | **9.1x** | 4.5 GB → 647.3 MB |
| `pnpm` project tree (worst case) | 81,377 | 15.14 s | **5.64 s** | **2.7x** | 1.8 GB → 986 MB |

See [DEVELOPMENT.md](../DEVELOPMENT.md#scanner-benchmarks) to run the benchmark locally.

---

[Back to README](../README.md)
