"""Shared validation for the saved interface scale."""

from PySide6.QtCore import QSettings

SETTING = "appearance/uiScale"
DEFAULT = 100
OPTIONS = range(75, 301, 5)


def saved_scale(settings: QSettings) -> int:
    try:
        scale = int(settings.value(SETTING, DEFAULT))
    except (TypeError, ValueError, OverflowError):
        return DEFAULT
    return scale if scale in OPTIONS else DEFAULT
