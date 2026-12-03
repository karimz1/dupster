"""Dupster desktop app: a guided, beginner friendly GUI on the same core as the TUI.

Built with PySide6 and Qt Quick, drawn with Dupster's own theme so it looks and
works the same on Windows, macOS and Linux. Optional, install it with::

    pip install "dupster-cli[gui]"
"""

from typing import Optional

INSTALL_HINT = 'The desktop app needs PySide6. Install it with: pip install "dupster-cli[gui]"'


def gui_available() -> bool:
    try:
        import PySide6.QtQuick  # noqa: F401
    except ImportError:
        return False
    return True


def run(folder: Optional[str] = None, argv: Optional[list] = None, self_test: bool = False) -> int:
    """Start the desktop app and block until its window closes."""
    from dupster.ui.gui.app import run_app

    return run_app(folder=folder, argv=argv, self_test=self_test)
