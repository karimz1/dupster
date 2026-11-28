import os
import threading

import pytest

pytest.importorskip("typer")
from typer.testing import CliRunner

from dupster.ui import cli as cli_module
from dupster.ui.cli import cli


def test_keyboard_interrupt_exits_130_and_cancels_scan(monkeypatch):
    cancelled = []

    class FakeApp:
        return_code = None

        def __init__(self, **kwargs):
            pass

        def run(self):
            raise KeyboardInterrupt

        def cancel_scan(self):
            cancelled.append(True)

    monkeypatch.setattr(cli_module, "DupsterApp", FakeApp)

    result = CliRunner().invoke(cli, [])

    assert result.exit_code == 130
    assert cancelled


def test_ctrl_c_inside_the_tui_exits_130(monkeypatch):
    class FakeApp:
        return_code = 130

        def __init__(self, **kwargs):
            pass

        def run(self):
            return None

        def cancel_scan(self):
            pass

    monkeypatch.setattr(cli_module, "DupsterApp", FakeApp)

    assert CliRunner().invoke(cli, []).exit_code == 130


def test_plain_quit_exits_zero(monkeypatch):
    class FakeApp:
        return_code = 0

        def __init__(self, **kwargs):
            pass

        def run(self):
            return None

        def cancel_scan(self):
            pass

    monkeypatch.setattr(cli_module, "DupsterApp", FakeApp)

    assert CliRunner().invoke(cli, []).exit_code == 0


def test_settle_workers_returns_when_threads_finish(monkeypatch):
    forced = []
    monkeypatch.setattr(os, "_exit", lambda code: forced.append(code))
    done = threading.Event()
    t = threading.Thread(target=done.wait, args=(0.05,))
    t.start()

    cli_module._settle_workers(130, grace=2.0)
    t.join()

    assert forced == []


def test_settle_workers_does_not_wait_for_a_stuck_thread(monkeypatch):
    forced = []
    monkeypatch.setattr(os, "_exit", lambda code: forced.append(code))
    release = threading.Event()
    t = threading.Thread(target=release.wait)
    t.start()
    try:
        cli_module._settle_workers(130, grace=0.1)
        assert forced == [130]
    finally:
        release.set()
        t.join()
