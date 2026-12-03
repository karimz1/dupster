<div align="center">

[English](README.md) | **Deutsch** | [中文](README.zh-CN.md)

# dupster

**Kostenloser Duplikat-Finder für Windows, macOS und Linux: doppelte Fotos und Dateien finden und sicher entfernen.**

<img src="images/dupster-logo.svg" alt="Dupster-Logo: zwei überlappende Dokumente" width="360"/>

[![Latest release](https://img.shields.io/github/v/release/karimz1/dupster?label=release)](https://github.com/karimz1/dupster/releases/latest)
[![CI](https://github.com/karimz1/dupster/actions/workflows/ci.yml/badge.svg)](https://github.com/karimz1/dupster/actions/workflows/ci.yml)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![Downloads](https://img.shields.io/github/downloads/karimz1/dupster/total?label=downloads)](https://github.com/karimz1/dupster/releases)
[![Windows | macOS | Linux](https://img.shields.io/badge/Windows%20%7C%20macOS%20%7C%20Linux-desktop%20app-0ea5e9)](#download)
[![Donate with PayPal](https://img.shields.io/badge/Donate-PayPal-00457C.svg?logo=paypal)](https://www.paypal.com/paypalme/KarimZouine972)

<img src="docs/images/results-list-german.webp" alt="Dupster-Desktop-App auf Deutsch: 24 Gruppen doppelter Dateien mit Miniaturansichten, dem freigebbaren Speicherplatz und der Schaltfläche In den Papierkorb" width="100%"/>

</div>

## Was Dupster macht

Dupster durchsucht einen Ordner, findet Dateien, die wirklich identisch sind (per Inhalt mit SHA-256 geprüft, nicht nach Namen), und zeigt sie nebeneinander, damit du entscheiden kannst, was bleiben soll. Entfernte Kopien wandern zuerst in den Papierkorb, damit nichts versehentlich verloren geht; wenn du sicher bist, gibt ein Klick den Speicherplatz frei. Es ist eine normale Desktop-App mit einem geführten Fenster in vier Schritten. Kein Konto, keine Werbung, nichts extra zu installieren. Wer lieber im Terminal arbeitet, bekommt dieselbe Engine auch als schnelle TUI und CLI.

## Funktionen

- **Sicher durch Design**: Von jeder Datei bleibt immer eine Kopie erhalten. Kopien wandern in den Papierkorb. **Rückgängig** holt sie zurück (und leer gewordene Ordner, die du ebenfalls entfernt hast). **Was entfernt wurde** listet jede Datei mit der behaltenen Kopie und dem SHA-256 und lässt sich als Webseite, Textdatei oder JSON speichern. **Platz freigeben** löscht dann endgültig nur die Kopien, die Dupster gerade in den Papierkorb gelegt hat, und fragt vorher nach — danach ist Rückgängig nicht mehr möglich.
- **Nur exakte Duplikate**: Dateien werden nach Inhalt verglichen (Größe, dann Teil-Hashes, dann vollständiges SHA-256). Gleichnamige, aber unterschiedliche Dateien werden nie vermischt.
- **Ansehen, bevor du löschst**: Liste, Miniatur-Raster oder Vergleich nebeneinander, mit Vorschau für Fotos (JPEG, PNG, HEIC/HEIF, AVIF, WebP, TIFF, PSD, GIF, BMP, ICO, SVG, Kamera-RAW) und einer Textansicht für Dokumente und Code.
- **Automatisch auswählen** behält die älteste, neueste oder den kürzesten Pfad, oder du hakst selbst ab. Suche und filtere nach Fotos, Videos, Musik und Dokumenten. Unter Prüfen siehst du die Filter der Suche und kannst sie ändern, um erneut zu suchen.
- **English, Deutsch, 简体中文**: folgt der Systemsprache, jederzeit unter Info umschaltbar. Heller und dunkler Modus.
- **Zuletzt verwendete Ordner**: einen zuvor durchsuchten Ordner wieder öffnen, einzelne Einträge entfernen oder die Liste leeren (mit Rückgängig).
- **Auch leer gewordene Ordner entfernen** (standardmäßig aus, wird gespeichert): nach dem Aufräumen wandern Ordner, die sonst nichts mehr enthalten, ebenfalls in den Papierkorb — nie der durchsuchte Ordner selbst.
- **Windows-Explorer-Integration**: Rechtsklick auf einen Ordner und **Duplikate finden mit Dupster**.
- **Update-Prüfung**: benachrichtigt dich, wenn eine neue Version erscheint; die portable Windows-EXE und das Linux-AppImage können sich selbst aktualisieren (Prüfung gegen die SHA256SUMS der Veröffentlichung).
- **Schnell**: gestufte Reads überspringen den Großteil der Daten, SSD- und NVMe-Laufwerke werden parallel gelesen.
- Kostenlos und Open Source (Apache 2.0). Es verlässt deinen Rechner nichts außer der optionalen Update-Prüfung.

## Download

Wähle die Datei für dein System in der [aktuellen Veröffentlichung](https://github.com/karimz1/dupster/releases/latest). Alles ist enthalten (Python, Qt, Schriften): **nichts weiter zu installieren**.

| System | Download | Start |
| --- | --- | --- |
| **Windows 10/11** (Installer) | [x64](https://github.com/karimz1/dupster/releases/latest/download/dupster-setup-windows-amd64.exe) · [ARM64](https://github.com/karimz1/dupster/releases/latest/download/dupster-setup-windows-arm64.exe) | Setup starten. Installation nur für dich (ohne Administratorrechte) oder für alle; Eintrag im Startmenü und im Explorer-Ordnermenü. |
| **Windows 10/11** (portabel) | [x64](https://github.com/karimz1/dupster/releases/latest/download/dupster-gui-windows-amd64.exe) · [ARM64](https://github.com/karimz1/dupster/releases/latest/download/dupster-gui-windows-arm64.exe) | Eine einzelne Datei, einfach doppelklicken. |
| **macOS 14+** | [Apple Silicon](https://github.com/karimz1/dupster/releases/latest/download/dupster-gui-darwin-arm64.dmg) · [Intel](https://github.com/karimz1/dupster/releases/latest/download/dupster-gui-darwin-amd64.dmg) | Die .dmg öffnen und Dupster nach Programme ziehen. |
| **Linux** | [x64](https://github.com/karimz1/dupster/releases/latest/download/dupster-gui-linux-amd64.AppImage) · [ARM64](https://github.com/karimz1/dupster/releases/latest/download/dupster-gui-linux-arm64.AppImage) | `chmod +x` auf das AppImage anwenden und starten. |

Die Apps sind noch nicht code-signiert, deshalb fragt das System einmal nach: unter Windows **Weitere Informationen → Trotzdem ausführen**, unter macOS die App mit der rechten Maustaste anklicken und **Öffnen** wählen. Jede Veröffentlichung enthält eine `SHA256SUMS.txt` zum Prüfen der Downloads.

<details>
<summary>Systemvoraussetzungen und Fehlerbehebung</summary>

Windows 10 oder 11; macOS 14 Sonoma oder neuer; Linux mit glibc 2.35+ auf x64 (Ubuntu 22.04+, Debian 12+, Fedora 36+) oder glibc 2.39+ auf ARM64 (Ubuntu 24.04+), ein X11- oder Wayland-Desktop mit OpenGL/EGL-Treibern (auf einer Desktop-Installation immer vorhanden) und FUSE, um AppImages direkt zu starten (sonst mit `--appimage-extract-and-run` ausführen). Ohne funktionierendes OpenGL (manche VMs und Remote-Sitzungen) mit `QT_QUICK_BACKEND=software` starten.

Mit Python 3.15+ kannst du Dupster auch per pip installieren: `pip install "dupster-cli[gui]"`, danach `dupster gui ~/Pictures`.

</details>

<p align="center">
  <img src="docs/images/installer-components.png" alt="Dupster-Installer für Windows: Startmenü-Verknüpfung, Desktop-Verknüpfung und Explorer-Ordnermenü auswählen" width="460"/>
</p>

## So funktioniert es

1. **Ordner wählen**: auf das Fenster ziehen, einen üblichen Ort oder einen zuletzt verwendeten Ordner wählen oder im Explorer mit der rechten Maustaste auf einen Ordner klicken. Optional nur Fotos, Videos, Musik oder Dokumente, und kleine Dateien überspringen.
2. **Suchen**: Fortschritt live, jederzeit abbrechen.
3. **Prüfen**: jede Gruppe identischer Dateien, mit Vorschau. Die Auto-Auswahl bestimmt, was bleibt, oder du wählst selbst.
4. **Aufräumen**: die Kopien wandern in den Papierkorb. **Rückgängig** holt sie zurück, oder **Was entfernt wurde** zeigt einen exportierbaren Bericht. Danach leert **Jetzt Platz freigeben** nur diese Kopien und zeigt, wie viel Speicherplatz zurückkommt.

Unter der Haube gruppiert Dupster Dateien nach Größe, fasst Hardlinks zusammen, vergleicht die ersten, mittleren und letzten 4 KB und berechnet erst dann ein vollständiges SHA-256 für Dateien, die noch übereinstimmen — die meisten Dateien werden nie vollständig gelesen.

## Screenshots

| | |
| --- | --- |
| <img src="docs/images/start.webp" alt="Startseite: Ordner ablegen, übliche Orte wie Bilder und Downloads und zuletzt verwendete Ordner"/> | <img src="docs/images/scanning.webp" alt="Ordner wird mit Live-Fortschritt durchsucht"/> |
| **Start**: Ordner ablegen oder zuletzt verwendeten öffnen | **Suchen**: Fortschritt live |
| <img src="docs/images/results-grid.webp" alt="Doppelte Fotos als Miniatur-Raster"/> | <img src="docs/images/compare-photo.webp" alt="Vergleichsansicht: zwei identische Fotos nebeneinander mit SHA-256-Fingerabdruck"/> |
| **Raster**: doppelte Fotos auf einen Blick | **Vergleich**: nebeneinander mit SHA-256-Fingerabdruck |
| <img src="docs/images/compare-psd.webp" alt="Vergleichsansicht mit Vorschau einer Photoshop-PSD-Datei"/> | <img src="docs/images/compare-text.webp" alt="Vergleichsansicht mit dem Text zweier identischer Dokumente"/> |
| **Vorschau**: PSD, TIFF, HEIC, RAW und mehr | **Textvergleich** für Dokumente und Code |
| <img src="docs/images/done-trash.webp" alt="Abschlussseite: Kopien im Papierkorb, mit Rückgängig, Was entfernt wurde und Jetzt Platz freigeben"/> | <img src="docs/images/free-up-space-confirm.webp" alt="Bestätigung, bevor die Kopien im Papierkorb endgültig gelöscht werden"/> |
| **Fertig**: Kopien liegen im Papierkorb — rückgängig machen oder Bericht exportieren | **Platz freigeben**: einmal bestätigen |
| <img src="docs/images/space-freed.webp" alt="Abschlussseite: 404 MB freigegeben, von jeder Datei bleibt eine Kopie"/> | <img src="docs/images/results-list-dark.webp" alt="Duplikatliste im Dunkelmodus"/> |
| **Platz freigegeben** | **Dunkelmodus** |
| <img src="docs/images/results-list.webp" alt="Dupster auf Englisch: Duplikate in der Listenansicht"/> | <img src="docs/images/results-list-chinese.webp" alt="Dupster auf Vereinfachtem Chinesisch: Duplikatliste"/> |
| **English** | **简体中文** |

## Häufige Fragen

**Ist Dupster kostenlos?**
Ja. Dupster ist kostenlos und Open Source unter der Apache-2.0-Lizenz, ohne Werbung, Konten oder Limits. Wenn es dir Speicherplatz gespart hat, kannst du mir [einen Kaffee über PayPal spendieren](https://www.paypal.com/paypalme/KarimZouine972).

**Ist es sicher? Werden Dateien endgültig gelöscht?**
Die Desktop-App löscht nie sofort: entfernte Kopien wandern in den Papierkorb, und von jeder Datei bleibt eine Kopie erhalten. **Rückgängig** auf der Abschlussseite holt sie zurück (eine Datei, deren Name schon vergeben ist oder die nicht mehr im Papierkorb liegt, wird übersprungen und gemeldet). Nur wenn du **Jetzt Platz freigeben** wählst und bestätigst, werden diese Kopien endgültig gelöscht; Rückgängig ist danach nicht mehr möglich. Optional kannst du auch leer gewordene Ordner in den Papierkorb legen. Systemordner werden nie angefasst. In der Desktop-App gibt es keinen Probelauf; Terminal und Skripte haben weiterhin einen. Die Terminal-Oberfläche löscht nach einer eigenen Bestätigung endgültig.

**Welche Betriebssysteme werden unterstützt?**
Windows 10 und 11 (x64 und ARM64), macOS 14 oder neuer (Apple Silicon und Intel) und Linux (x64 und ARM64) als AppImage. Die Terminal-Version läuft auch auf Servern.

**Gibt Dupster wirklich Speicherplatz frei?**
Ja, sobald die Kopien den Papierkorb verlassen. **Jetzt Platz freigeben** macht genau das für die Kopien, die Dupster gerade verschoben hat, und zeigt den zurückgewonnenen Speicherplatz. Hardlinks teilen ihre Daten, das Entfernen gibt also keinen zusätzlichen Platz frei.

**Woran erkennt Dupster zwei Duplikate?**
Am Inhalt, nicht am Namen oder Datum: zwei Dateien sind nur dann ein Treffer, wenn ihre SHA-256-Prüfsummen gleich sind. Im Terminal kannst du mit `--verify` zusätzlich byteweise vergleichen.

## Für Fortgeschrittene: Terminal (TUI/CLI)

<p align="center">
  <img src="images/demo.gif" alt="Dupster-Terminal-Oberfläche: einen Ordner durchsuchen und Duplikatgruppen mit der Tastatur durchgehen" width="100%">
</p>

Dieselbe Engine als tastatur- und mausfreundliche Terminal-Oberfläche, gebaut mit Textual, für macOS, Linux, Windows und Server. Ich habe sie gebaut, weil ich doppelte Dateien wirklich sehen wollte, bevor ich sie lösche — ohne das Terminal zu verlassen oder Flags auswendig zu lernen. Themes (standardmäßig Catppuccin Mocha), vollständige Pfade kopieren, Dateien öffnen, JSON-Export und SHA-256-Nachweis für jede Gruppe.

### Terminal-Version installieren

**Homebrew** installiert das passende Release-Binary inkl. Python.

```bash
brew tap karimz1/tap
brew install karimz1/tap/dupster-cli
```

Wenn du Dupster zuvor aus dem Tap `karimz1/dupster` installiert hast, einmal umstellen:

```bash
brew tap karimz1/tap
brew info karimz1/tap/dupster-cli
brew uninstall karimz1/dupster/dupster-cli
brew install karimz1/tap/dupster-cli
```

**Eigenständiges Terminal-Binary**

Jede [Veröffentlichung](https://github.com/karimz1/dupster/releases/latest) enthält eine einzelne ausführbare Datei pro Plattform mit eigenem Python, du brauchst also kein Python zu installieren.

| Plattform | x86-64 (Intel / AMD) | ARM64 |
| --- | --- | --- |
| Linux | `dupster-linux-amd64` | `dupster-linux-arm64` |
| macOS | `dupster-darwin-amd64` | `dupster-darwin-arm64` (Apple Silicon) |
| Windows | `dupster-windows-amd64.exe` | `dupster-windows-arm64.exe` |

Lade die Datei herunter, die zu deinem System passt. Unter Windows die EXE doppelklicken, einen Ordnerpfad eingeben und Enter drücken, um zu suchen. `q` beendet sofort, solange das Ordnerfeld leer ist. Du kannst die Datei auch mit den Beispielen unten im Terminal starten.

Eine `SHA256SUMS.txt` liegt jeder Veröffentlichung bei, wenn du den Download prüfen möchtest.

Die Binaries sind noch nicht code-signiert, das Betriebssystem kann beim ersten Start warnen:

- **macOS:** Gatekeeper blockiert im Browser heruntergeladene Dateien. Einmal `xattr -d com.apple.quarantine ./dupster-darwin-arm64` ausführen oder unter Systemeinstellungen > Datenschutz & Sicherheit zulassen.
- **Windows:** SmartScreen kann „Windows hat den PC geschützt“ anzeigen. **Weitere Informationen** und dann **Trotzdem ausführen** wählen. Windows ist bei den eigenständigen Binaries noch neu, bitte ungewöhnliches Verhalten melden.

**Aus dem Quellcode**

Erfordert Python 3.15 oder neuer.

```bash
git clone https://github.com/karimz1/dupster.git
cd dupster
pip install .
```

#### Nutzung im Terminal

**Windows eigenständig (PowerShell)**

```powershell
.\dupster-windows-amd64.exe "$env:USERPROFILE\Downloads"
.\dupster-windows-amd64.exe --help
```

**Linux und macOS eigenständig**

Verwende den heruntergeladenen Dateinamen anstelle von `dupster-linux-amd64`, falls er abweicht.

```bash
chmod +x dupster-linux-amd64
./dupster-linux-amd64 ~/Downloads
./dupster-linux-amd64 --help
```

**Installierte CLI**

```bash
dupster ~/Downloads
dupster ~/Pictures --verify
dupster /mnt/backup --workers 1
dupster ~/src --min-size 1048576
dupster ~/src --follow-symlinks
dupster --help
```

#### TUI-Tasten

- `s`: erneut suchen.
- `?`: Hilfe- und Tastenleiste rechts ein- oder ausblenden.
- `h` / `l` oder Pfeil links / rechts: zwischen Duplikatgruppen und Dateien wechseln.
- `g`: an den Anfang der aktiven Liste springen.
- `G`: an das Ende der aktiven Liste springen.
- `ctrl+p`: Befehle suchen.
- `t`: Theme wechseln.
- `v`: zwischen kompakten und ausführlichen Zeilen für Gruppen und Dateien umschalten.
- `o`: ausgewählte Datei öffnen.
- `c`: vollständigen Pfad der ausgewählten Datei kopieren.
- `e`: abgeschlossene Suche als JSON exportieren. **Export Results as JSON** findest du auch über `ctrl+p`.
- `i`: eine Datei zum Behalten wählen und das Löschen der Duplikate in der ausgewählten Gruppe prüfen.
- `d`: das Löschen der Duplikate in allen Gruppen prüfen, eine Datei pro Gruppe behalten.
- `q`: beenden.

Die Fußzeile bleibt standardmäßig kompakt mit den wichtigsten Tasten. `?` öffnet die Hilfe- und Tastenleiste rechts. Bei genug Platz zeigt die Fußzeile außerdem die Version und einen klickbaren GitHub-Button `karimz1/dupster`.

#### Suchergebnisse exportieren

Eine Suche ausführen und die Ergebnisse speichern, ohne die TUI zu öffnen:

```bash
dupster ~/Downloads --export-json duplicates.json
```

In der TUI nach einer Suche `e` drücken, einen Zielpfad eingeben und Enter. Beide Wege erzeugen denselben Bericht mit Suchwurzel, Datei- und Gruppenanzahl, SHA-256-Prüfsummen, Gruppengrößen in Bytes und absoluten Pfaden. Wähle einen neuen Dateinamen, wenn das Ziel schon existiert.

#### Themes

Dupster unterstützt Textual-Themes und startet mit Catppuccin Mocha. `t` öffnet die Theme-Auswahl. Beim Durchblättern siehst du nach einer kurzen Pause jedes Theme in der gesamten TUI, damit das Stöbern flüssig bleibt. Enter übernimmt das Theme, Escape stellt das vorherige wieder her.

Das gewählte Theme wird in `~/.config/dupster/config.json` gespeichert.

#### Empfohlenes Terminal

> [!TIP]
> Dupster läuft in jedem modernen Terminal, die TUI fühlt sich in einem GPU-beschleunigten Emulator aber am besten an. Ich selbst nutze und empfehle [Ghostty](https://ghostty.org/) für ein schnelles, klares und modernes Terminal.

#### Leistung seit 0.0.8

Version `0.0.8` hat Dupster deutlich beschleunigt, weil Dateien, die keine Duplikate sein können, nicht mehr vollständig gelesen werden. Der gestufte Scanner prüft Größe, Inode, Teil-Hashes und erst dann das vollständige SHA-256. Benchmarks bestätigen, dass der neue Scanner dieselben Duplikatgruppen liefert wie der frühere vollständige Vergleich.

| Korpus | Dateien | Vor `0.0.8` | Seit `0.0.8` | Faktor | Gelesene Bytes |
| -------- | ------- | ---------------- | --------------- | --------- | ------------ |
| `~/Downloads`, überwiegend große Installer und Medien | 167 | 5,59 s | **0,07 s** | **79,9×** | 8,3 GB auf 13,9 MB |
| Erzeugter gemischter Baum | 8.003 | 6,06 s | **0,67 s** | **9,1×** | 4,5 GB auf 647,3 MB |
| pnpm-Projektbaum, ungünstigster Fall | 81.377 | 15,14 s | **5,64 s** | **2,7×** | 1,8 GB auf 986 MB |

Im erzeugten Benchmark liest Dupster 7,2× weniger Dateidaten, ein warmer erneuter Scan in derselben Sitzung dauert 0,30 s.

Den Leistungsanspruch kannst du lokal prüfen:

```bash
uv run tools/benchmark.py --generate temp/bench --files 8000
```

#### Hinweise

- Die TUI löscht Dateien nach der Bestätigung endgültig. Die Desktop-App verschiebt sie in den Papierkorb.
- Symbolische Links werden standardmäßig übersprungen. Mit `--follow-symlinks` werden sie verfolgt.
- Hardlinks können als Duplikatgruppen erscheinen, das Löschen gibt aber keinen zusätzlichen Speicherplatz frei.
- SSD- und NVMe-Laufwerke werden parallel gelesen, mechanische Festplatten mit einem einzelnen, geordneten Leser. Überschreiben mit `--workers` oder `DUPSTER_DEVICE_TYPE=hdd`.
- Für sehr große, nicht interaktive Stapeljobs lohnt der Vergleich mit Werkzeugen wie [fclones](https://github.com/pkolaczk/fclones), [fdupes](https://github.com/adrianlopezroche/fdupes) und [rdfind](https://github.com/pauldreik/rdfind).

## Erwähnt auf

[![AwesomeTUI.com](https://img.shields.io/badge/AwesomeTUI.com-Listed-8A2BE2.svg)](https://awesometui.com/dupster)
[![awesome-tuis](https://img.shields.io/badge/awesomeTUIs-Github-8A2BE2.svg)](https://github.com/rothgar/awesome-tuis)
[![Featured on LinuxLinks](https://img.shields.io/badge/Featured%20on-LinuxLinks-2EA44F.svg)](https://www.linuxlinks.com/dupster-duplicate-file-finder/)
[![Featured on PitchHut](https://img.shields.io/badge/Featured%20on-PitchHut-2EA44F.svg)](https://www.pitchhut.com/project/dupster-duplicate-file-finder)
[![Dupster | AlternativeTo](https://alternativeto.net/static/badges/badge-compact-dark.svg)](https://alternativeto.net/software/dupster/about/?utm_source=badge&utm_medium=referral)

## Entwicklung

Entwicklung und Builds erfordern Python 3.15 oder neuer. Das Repository und GitHub Actions verwenden die genaue Version aus [`.python-version`](.python-version). Fehlt sie lokal, kann `uv sync` sie herunterladen.

```bash
uv sync --extra dev
uv run pytest -v
uv sync --extra dev --extra gui --extra gui-test   # Desktop-App und ihre UI-Tests
QT_QPA_PLATFORM=offscreen uv run pytest tests/gui -v
uv run tools/generate_gui_demo.py temp/demo-home     # braucht Pillow
xvfb-run -a uv run tools/gui_screenshots.py temp/demo-home temp/screenshots
uv run tools/i18n.py update && uv run tools/i18n.py release   # nach Änderungen am UI-Text
uv pip install pyinstaller && uv run tools/build_gui.py       # Desktop-App für dieses Betriebssystem
uv run tools/benchmark.py ~/Downloads
uv run tools/benchmark.py --generate temp/bench --files 8000
```

Die Scanner-Tests vergleichen die gestufte Pipeline mit einer Brute-Force-Referenz über erzeugte, absichtlich schwierige Verzeichnisbäume.

Für ein eigenständiges Executable Python 3.15 oder neuer mit PyInstaller verwenden. Das fertige Executable enthält Python.

Unter Windows im Stammverzeichnis des Repositories in PowerShell mit installiertem `uv` ausführen:

```powershell
.\build.ps1
```

Das Skript richtet die festgelegte Python-Version ein, installiert PyInstaller und baut und testet die EXE in `dist\`.

Wenn die PowerShell-Ausführungsrichtlinie das Skript blockiert, diesmal mit einer Richtlinieüberschreibung starten:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\build.ps1
```

Unter Linux und macOS im Stammverzeichnis des Repositories mit installiertem `uv` ausführen:

```bash
bash build.sh
```

Das Ergebnis liegt in `dist/` als `dupster-<os>-<arch>`. Der Workflow [Standalone Binaries](.github/workflows/standalone-binaries.yml) verwendet dieselben Skripte, um alle sechs Ziele bei Release-Tags zu bauen. Zum Testen der Paketierung kannst du ihn im Tab Actions manuell starten.

## Unterstützung und Autor

Erstellt von [Karim Zouine](https://github.com/karimz1). Wenn dir Dupster geholfen hat, [spende über PayPal](https://www.paypal.com/paypalme/KarimZouine972), [werde Sponsor auf GitHub](https://github.com/sponsors/karimz1) oder [spendiere mir einen Kaffee](https://buymeacoffee.com/karimz1), und gib dem Repo einen Stern. Danke an alle, die Dupster ausprobieren, paketieren, mit einem Stern versehen und weiterempfehlen.

**Lizenz:** [Apache 2.0](LICENSE)
