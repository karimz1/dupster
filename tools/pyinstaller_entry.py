"""Entry point used when Dupster is frozen into a standalone executable.

PyInstaller names the executable after the platform (``dupster-linux-amd64``),
so the program name is pinned here to keep ``--help`` output tidy.
"""

from dupster.ui.cli import cli

if __name__ == "__main__":
    cli(prog_name="dupster")
