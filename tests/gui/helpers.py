"""Event-loop helpers for the desktop app tests."""

import time

from PySide6.QtCore import QCoreApplication, QEventLoop


def pump(ms: int = 50) -> None:
    end = time.monotonic() + ms / 1000
    while time.monotonic() < end:
        QCoreApplication.processEvents(QEventLoop.ProcessEventsFlag.AllEvents, 10)
        time.sleep(0.002)


def wait_for(cond, timeout: float = 20.0) -> None:
    end = time.monotonic() + timeout
    while not cond():
        if time.monotonic() > end:
            raise AssertionError("timed out waiting for the UI")
        pump(20)


def find(window, name: str, visible_only: bool = True):
    """Find a QML item by objectName anywhere in the window, popups included."""
    from PySide6.QtCore import QObject

    stack = [window.contentItem()]
    while stack:
        item = stack.pop()
        if item.objectName() == name and (not visible_only or item.isVisible()):
            return item
        stack.extend(reversed(item.childItems()))
    found = window.findChild(QObject, name)
    if found is not None and (not visible_only or found.property("visible")):
        return found
    return None


def find_all(window, name: str) -> list:
    out, stack = [], [window.contentItem()]
    while stack:
        item = stack.pop()
        if item.objectName() == name and item.isVisible():
            out.append(item)
        stack.extend(item.childItems())
    return out


def click(window, item, x_ratio: float = 0.5, y_ratio: float = 0.5) -> None:
    """A real mouse click in the middle of `item`."""
    from PySide6.QtCore import QPointF, Qt
    from PySide6.QtTest import QTest

    assert item is not None, "nothing to click"
    point = item.mapToScene(QPointF(item.width() * x_ratio, item.height() * y_ratio)).toPoint()
    QTest.mouseClick(window, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, point)
    pump(60)


def type_text(window, text: str) -> None:
    from PySide6.QtTest import QTest

    for ch in text:
        QTest.keyClick(window, ch)
    pump(60)
