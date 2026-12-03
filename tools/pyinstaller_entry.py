"""Entry point for the standalone Dupster executable."""

import os
import sys
from pathlib import Path

from textual.app import App, ComposeResult
from textual.events import Key
from textual.widgets import Input, Static

from dupster.ui.cli import about_text, run


class FolderInput(Input):
    def on_key(self, event: Key) -> None:
        if event.key == "q" and not self.value:
            event.stop()
            event.prevent_default()
            self.app.exit()


class FolderPrompt(App[str]):
    CSS = """
    Screen {
        padding: 1;
    }
    Input {
        max-width: 80;
    }
    """

    def __init__(self, guide: str):
        super().__init__()
        self.guide = guide

    def compose(self) -> ComposeResult:
        yield Static(self.guide, markup=False)
        yield Static("Folder to scan (Enter to scan, q to quit)")
        yield FolderInput()

    def on_input_submitted(self, event: Input.Submitted) -> None:
        folder = event.value.strip().strip('"')
        if folder:
            self.exit(folder)


def main() -> None:
    executable = Path(sys.executable).name
    args = sys.argv[1:]
    if not args:
        command = f".{os.sep}{executable}"
        guide = (
            f"{about_text(short_repo=True)}\n\n"
            f'Terminal usage\n  {command} "FOLDER"\n  {command} --help\n'
        )
        if not sys.stdin or not sys.stdin.isatty():
            print(guide)
            return
        folder = FolderPrompt(guide).run(inline=True)
        if not folder:
            return
        args = ["--", folder]
    run(args, prog_name=executable)


if __name__ == "__main__":
    main()
