"""Languages for the desktop app: English, German and Simplified Chinese.

Strings live in Qt's .ts files under ``i18n/`` (edit them with Qt Linguist or
``tools/i18n.py``); the compiled .qm files ship with the app. The language
follows the system unless the user picks one in About, and it can change
while the app runs.
"""

from pathlib import Path
from typing import Optional

from PySide6.QtCore import QCoreApplication, QDateTime, QLocale, QObject, QTranslator

I18N_DIR = Path(__file__).resolve().parent / "i18n"
LANGUAGES = [
    ("en", "English"),
    ("de", "Deutsch"),
    ("zh_CN", "简体中文"),
]
CODES = [code for code, _ in LANGUAGES]
SETTING = "language"


def resolve(choice: str, ui_languages: Optional[list] = None) -> str:
    """Map "system" (or a stored code) to one of the shipped languages; English is the fallback."""
    if choice in CODES:
        return choice
    for tag in ui_languages if ui_languages is not None else QLocale.system().uiLanguages():
        tag = tag.replace("_", "-").lower()
        if tag.startswith("de"):
            return "de"
        if tag.startswith("zh"):
            return "zh_CN"
        if tag.startswith("en"):
            return "en"
    return "en"


def qm_path(code: str) -> Path:
    return I18N_DIR / f"dupster_{code}.qm"


class Language(QObject):
    """Owns the installed QTranslator and the matching QLocale."""

    def __init__(self, parent: Optional[QObject] = None):
        super().__init__(parent)
        self._translator: Optional[QTranslator] = None
        self.code = "en"
        self.locale = QLocale(QLocale.Language.English, QLocale.Country.UnitedStates)

    def apply(self, code: str) -> bool:
        app = QCoreApplication.instance()
        if self._translator is not None and app is not None:
            app.removeTranslator(self._translator)
            self._translator = None
        translator = QTranslator(self)
        if translator.load(str(qm_path(code))) and app is not None:
            app.installTranslator(translator)
            self._translator = translator
        self.code = code
        self.locale = QLocale(code)
        QLocale.setDefault(self.locale)  # %Ln and Qt's own formatting follow the language
        return self._translator is not None

    # ------------------------------------------------------------ formatting
    def size(self, n: float) -> str:
        return self.locale.formattedDataSize(
            int(n), 1, QLocale.DataSizeFormat.DataSizeTraditionalFormat
        )

    def count(self, n: int) -> str:
        return self.locale.toString(int(n))

    def number(self, x: float, decimals: int = 1) -> str:
        return self.locale.toString(float(x), "f", decimals)

    def datetime(self, ts: float, fmt: str) -> str:
        if not ts:
            return "—"
        return self.locale.toString(QDateTime.fromSecsSinceEpoch(int(ts)), fmt)
