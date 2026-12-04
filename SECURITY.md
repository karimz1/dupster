# Security Policy

## Supported Versions

Security fixes are provided for the latest minor release series.

| Version | Supported |
| --- | --- |
| 0.3.x | Yes |
| < 0.3.0 | No |

## Reporting a Vulnerability

Please **do not** report security vulnerabilities through public GitHub issues.

Instead, report them privately using one of these channels:

- **GitHub Security Advisories:** [Open a private advisory](https://github.com/karimz1/dupster/security/advisories/new)
- **Email:** `mails.karimzouine@gmail.com`

Include as much detail as possible so the issue can be reproduced and fixed quickly:

- Affected version, platform, and installation method (installer, portable binary, DMG, AppImage, Homebrew, or pip)
- Steps to reproduce or a proof of concept
- Potential impact (for example: path traversal, unintended file deletion, symlink handling, or updater verification)

You can expect an acknowledgment within a few days and updates as a fix is prepared.

## Security Design Notes

- **Local-only scanning:** Dupster runs locally on your machine and does not upload file contents, names, or scan results anywhere.
- **Network usage:** The only network request is the optional GitHub release update check in the desktop app, which can be turned off in **About**.
- **Release verification:** Every GitHub release includes a `SHA256SUMS.txt` file. The desktop self-updater (Windows portable `.exe` and Linux `.AppImage`) verifies downloaded binaries against the release checksums before replacing anything.
- **Safe deletion defaults:** The desktop app moves duplicates to the OS Trash / Recycle Bin first and skips system directories. Permanent deletion requires explicit confirmation.
