#!/usr/bin/env python3
"""Update and compile the desktop app's translations.

    python tools/i18n.py update    # collect new strings into the .ts files
    python tools/i18n.py release   # compile .ts -> .qm (shipped with the app)
    python tools/i18n.py check     # fail when a string is missing a translation

Translate the .ts files in src/dupster/ui/gui/i18n/ with Qt Linguist
(pyside6-linguist) or any text editor.
"""

import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUI = ROOT / "src" / "dupster" / "ui" / "gui"
I18N = GUI / "i18n"
LANGS = ["en", "de", "zh_CN"]
# Plural forms per language, as Qt counts them.
NUMERUS = {"en": 2, "de": 2, "zh_CN": 1}


def _tool(name: str) -> str:
    exe = shutil.which(f"pyside6-{name}") or shutil.which(name)
    if exe is None:
        candidate = Path(sys.executable).with_name(f"pyside6-{name}")
        exe = str(candidate) if candidate.exists() else None
    if exe is None:
        raise SystemExit(f"pyside6-{name} not found; install the gui extra")
    return exe


def sources() -> list:
    files = [GUI / "qml" / "Main.qml", *sorted((GUI / "qml" / "Dupster").glob("*.qml"))]
    files += sorted(GUI.glob("*.py"))
    return [str(f.relative_to(GUI)) for f in files]


def update() -> None:
    for lang in LANGS:
        ts = I18N / f"dupster_{lang}.ts"
        subprocess.run(
            [_tool("lupdate"), "-locations", "none", "-no-obsolete", "-target-language", lang]
            + sources()
            + ["-ts", str(ts.relative_to(GUI))],
            cwd=GUI,
            check=True,
        )


def release() -> None:
    for lang in LANGS:
        ts = I18N / f"dupster_{lang}.ts"
        subprocess.run(
            [_tool("lrelease"), "-silent", str(ts), "-qm", str(ts.with_suffix(".qm"))], check=True
        )


def problems(lang: str) -> list:
    """Messages that are untranslated or have the wrong number of plural forms."""
    out = []
    tree = ET.parse(I18N / f"dupster_{lang}.ts")
    for ctx in tree.getroot().iter("context"):
        name = ctx.findtext("name")
        for msg in ctx.iter("message"):
            src = msg.findtext("source")
            tr = msg.find("translation")
            if tr is None or tr.get("type") in ("unfinished", "obsolete", "vanished"):
                out.append(f"{name}: {src!r} is not translated")
                continue
            if msg.get("numerus") == "yes":
                forms = [f.text or "" for f in tr.findall("numerusform")]
                if len(forms) != NUMERUS[lang] or not all(forms):
                    out.append(f"{name}: {src!r} needs {NUMERUS[lang]} plural forms")
            elif not (tr.text or "").strip():
                out.append(f"{name}: {src!r} has an empty translation")
    return out


def check() -> int:
    bad = [f"[{lang}] {p}" for lang in LANGS for p in problems(lang)]
    print("\n".join(bad) or "All strings are translated.")
    return 1 if bad else 0


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else "check"
    if command == "update":
        update()
    elif command == "release":
        release()
    else:
        sys.exit(check())
