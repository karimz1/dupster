<div align="center">

[English](README.md) | **Deutsch** | [中文](README.zh-CN.md)

# Dupster

**Kostenloser Open-Source-Duplikat-Finder für Dateien und Fotos unter Windows, macOS und Linux.**

<img src="images/dupster-logo.svg" alt="Dupster-Logo für Duplikat-Finder" width="320"/>

[![Latest release](https://img.shields.io/github/v/release/karimz1/dupster?label=release)](https://github.com/karimz1/dupster/releases/latest)
[![CI](https://github.com/karimz1/dupster/actions/workflows/ci.yml/badge.svg)](https://github.com/karimz1/dupster/actions/workflows/ci.yml)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![Downloads](https://img.shields.io/github/downloads/karimz1/dupster/total?label=downloads)](https://github.com/karimz1/dupster/releases)
[![Plattformen](https://img.shields.io/badge/Windows%20%7C%20macOS%20%7C%20Linux-Desktop%20%26%20CLI-0ea5e9)](https://dupster.karimzouine.com/download)

<img src="docs/images/results-list-german.webp" alt="Dupster-Desktop-App auf Deutsch: Duplikatgruppen mit Vorschau, freigebbarem Speicherplatz und Papierkorb-Aktion" width="100%"/>

</div>

Dupster findet exakt identische Dateien und Fotos anhand ihres Inhalts per **SHA-256** (nicht nach Dateinamen). Doppelte Dateien lassen sich in der Vorschau vergleichen, zuerst sicher in den **Papierkorb** verschieben (inkl. **Rückgängig**) und erst nach Bestätigung endgültig löschen. Verfügbar als Desktop-App sowie als Terminal-UI (TUI) und CLI.

## Download

**Einfacher Download:** **[dupster.karimzouine.com/download](https://dupster.karimzouine.com/download)** (übersichtliche Auswahl nach System & Version) — oder direkt eine Datei aus dem [aktuellen Release](https://github.com/karimz1/dupster/releases/latest) laden (Python, Qt und Schriften sind bereits enthalten).

| System | Download | Hinweise |
| --- | --- | --- |
| **Windows 10/11** (Installer) | [x64](https://github.com/karimz1/dupster/releases/latest/download/dupster-setup-windows-amd64.exe) · [ARM64](https://github.com/karimz1/dupster/releases/latest/download/dupster-setup-windows-arm64.exe) | Für aktuellen Benutzer oder alle; inkl. Startmenü- und Explorer-Kontextmenü. |
| **Windows 10/11** (Portabel) | [x64](https://github.com/karimz1/dupster/releases/latest/download/dupster-gui-windows-amd64.exe) · [ARM64](https://github.com/karimz1/dupster/releases/latest/download/dupster-gui-windows-arm64.exe) | Einzelne EXE-Datei, keine Installation nötig. |
| **macOS 14+** | [Apple Silicon](https://github.com/karimz1/dupster/releases/latest/download/dupster-gui-darwin-arm64.dmg) · [Intel](https://github.com/karimz1/dupster/releases/latest/download/dupster-gui-darwin-amd64.dmg) | `.dmg` öffnen und Dupster in *Programme* ziehen. |
| **Linux** | [x64](https://github.com/karimz1/dupster/releases/latest/download/dupster-gui-linux-amd64.AppImage) · [ARM64](https://github.com/karimz1/dupster/releases/latest/download/dupster-gui-linux-arm64.AppImage) | `chmod +x` setzen und AppImage starten. |

> Die Apps sind noch nicht code-signiert (Windows: **Weitere Informationen → Trotzdem ausführen**; macOS: Rechtsklick → **Öffnen**). Jedes Release enthält eine `SHA256SUMS.txt`. Systemvoraussetzungen, `pip`-Installation sowie Hinweise zu Wayland/FUSE/VMs stehen in der [FAQ (Englisch)](docs/faq.md#system-requirements--troubleshooting).

## Desktop-App

1. **Ordner wählen** — Ordner per Drag-and-drop ablegen, einen letzten Scan öffnen oder im Windows-Explorer per Rechtsklick starten. Optional nach Medientyp (Fotos, Videos, Musik, Dokumente) und Mindestgröße filtern.
2. **Suchen** — Live-Fortschritt mit mehrstufigem Hashing (Größe → Inode → 4-KB-Teilstücke → vollständiges SHA-256) und parallelen Lesezugriffen auf SSD/NVMe.
3. **Prüfen** — Liste, Miniatur-Raster oder Vergleich nebeneinander (Fotos inkl. HEIC/AVIF/PSD/RAW/TIFF sowie Text-/Code-Ansicht). Die Auto-Auswahl behält wahlweise die älteste, neueste oder kürzeste Pfadkopie.
4. **Aufräumen** — Kopien landen zuerst im Papierkorb, mit **Rückgängig**, exportierbarem Bericht (HTML, TXT, JSON), optionalem Entfernen leerer Ordner und ausdrücklicher Bestätigung vor dem endgültigen Löschen.

- Verfügbar auf **Deutsch**, **English** und **简体中文**, im **hellen** und **dunklen** Design.
- Läuft komplett lokal: außer der optionalen Update-Prüfung (unter **Info** abschaltbar) verlässt nichts deinen Rechner.

| | |
| --- | --- |
| <img src="docs/images/compare-photo.webp" alt="Dupster-Vergleichsansicht für doppelte Fotos mit SHA-256-Prüfsumme"/> | <img src="docs/images/results-grid.webp" alt="Dupster-Miniaturansicht für doppelte Fotos"/> |

Alle Ansichten, Dunkelmodus, Installer-Optionen und Sprachen gibt es in der **[Screenshot-Übersicht](docs/screenshots.md)**.

## Terminal-UI (TUI) & CLI

Für Terminal und SSH bringt Dupster dieselbe Engine als interaktive Textual-TUI und CLI mit.

<p align="center">
  <img src="images/demo.gif" alt="Dupster Terminal-UI beim Durchsuchen eines Ordners und Navigieren durch Duplikate" width="100%"/>
</p>

```bash
# Homebrew (macOS / Linux)
brew tap karimz1/tap && brew install karimz1/tap/dupster-cli

# Oder per Python 3.15+
pip install "dupster-cli[gui]"

# TUI starten oder direkt als JSON exportieren
dupster ~/Downloads
dupster ~/Downloads --export-json duplicates.json
```

Details zu eigenständigen CLI-Binaries, Flags (`--verify`, `--workers`, `--min-size`, `--follow-symlinks`), Tastenkürzeln und Themes stehen im **[Terminal- & CLI-Guide (Englisch)](docs/cli-and-tui.md)**.

## Dokumentation

- **[Terminal-UI & CLI-Guide](docs/cli-and-tui.md)** — Installation, CLI-Flags, TUI-Tasten, JSON-Export, Themes *(Englisch)*
- **[Screenshots](docs/screenshots.md)** — Alle Desktop-Ansichten, Vorschauformate, Dunkelmodus *(Englisch)*
- **[FAQ, Systemvoraussetzungen & Benchmarks](docs/faq.md)** — Papierkorb & Rückgängig, Fehlerbehebung, Scanner-Benchmarks *(Englisch)*
- **[Entwicklungsanleitung](DEVELOPMENT.md)** — `uv`-Setup, Tests, NSIS-/PyInstaller-Builds, Übersetzungen *(Englisch)*
- **[Changelog](CHANGELOG.md)** — Versionshistorie *(Englisch)*

## Community & Unterstützung

- **[Mitmachen (Contributing)](CONTRIBUTING.md)** · **[Verhaltenskodex](CODE_OF_CONDUCT.md)** · **[Sicherheitsrichtlinie](SECURITY.md)**
- Gelistet auf [![AwesomeTUI.com](https://img.shields.io/badge/AwesomeTUI.com-Listed-8A2BE2.svg)](https://awesometui.com/dupster) [![awesome-tuis](https://img.shields.io/badge/awesomeTUIs-Github-8A2BE2.svg)](https://github.com/rothgar/awesome-tuis) [![Featured on LinuxLinks](https://img.shields.io/badge/Featured%20on-LinuxLinks-2EA44F.svg)](https://www.linuxlinks.com/dupster-duplicate-file-finder/) [![Featured on PitchHut](https://img.shields.io/badge/Featured%20on-PitchHut-2EA44F.svg)](https://www.pitchhut.com/project/dupster-duplicate-file-finder) [![Dupster auf AlternativeTo](https://alternativeto.net/static/badges/badge-compact-dark.svg)](https://alternativeto.net/software/dupster/about/?utm_source=badge&utm_medium=referral)

Entwickelt von [Karim Zouine](https://github.com/karimz1). Wenn dir Dupster geholfen hat, freue ich mich über einen GitHub-Stern oder Unterstützung über [GitHub Sponsors](https://github.com/sponsors/karimz1), [PayPal](https://www.paypal.com/paypalme/KarimZouine972) oder [Buy Me a Coffee](https://buymeacoffee.com/karimz1).

Veröffentlicht unter der [Apache-2.0-Lizenz](LICENSE).
