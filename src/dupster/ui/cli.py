import asyncio
import os
import sys
import threading
import time
from pathlib import Path
from typing import Optional

import typer

from dupster import __version__
from dupster.application.planner import groups_from_hash_map
from dupster.application.report import export_duplicates
from dupster.application.scanner import find_duplicates_detailed_async
from dupster.ui.tui.app import BRAND_NAME, GITHUB_URL, DupsterApp

CLI_HELP = f"{BRAND_NAME} - Interactive TUI to find and manage duplicate files."
CLI_EPILOG = f"Star me on GitHub: {GITHUB_URL}"

# How long to let scan threads wind down after quitting before giving up on them.
WORKER_GRACE_SECONDS = 1.0

cli = typer.Typer(add_completion=False)


def about_text(*, short_repo: bool = False) -> str:
    repo = GITHUB_URL.removeprefix("https://") if short_repo else GITHUB_URL
    return f"{BRAND_NAME}\nVersion {__version__}\nDeveloped by Karim Zouine\n{repo}\nApache-2.0"


def version_callback(value: bool):
    """Display version and exit."""
    if value:
        typer.echo(about_text())
        raise typer.Exit()


def _live_workers() -> list:
    return [t for t in threading.enumerate() if t is not threading.main_thread() and not t.daemon]


def _settle_workers(exit_code: int, grace: float = WORKER_GRACE_SECONDS) -> None:
    """Make sure a stuck scan thread cannot hold the process hostage on exit.

    Cancelling a scan makes its threads stop at the next checkpoint. A thread
    blocked inside a single slow syscall (a hung network mount, say) cannot, and
    Python would join it at interpreter shutdown, which looks like a frozen
    terminal and prints a traceback on the next Ctrl+C. After a short grace
    period we leave without waiting for it.
    """
    deadline = time.monotonic() + grace
    while _live_workers() and time.monotonic() < deadline:
        time.sleep(0.02)
    if _live_workers():
        sys.stdout.flush()
        sys.stderr.flush()
        os._exit(exit_code)


@cli.command(help=CLI_HELP, epilog=CLI_EPILOG)
def main(
    folder: Optional[str] = typer.Argument(None, help="Folder to scan", metavar="FOLDER"),
    version: Optional[bool] = typer.Option(
        None,
        "--version",
        "-v",
        help="Show version and exit",
        callback=version_callback,
        is_eager=True,
    ),
    workers: Optional[int] = typer.Option(
        None,
        "--workers",
        "-w",
        help="Concurrent readers per disk. Default adapts to the drive: many on SSD, one on HDD.",
    ),
    min_size: int = typer.Option(
        0,
        "--min-size",
        "-m",
        help="Ignore files smaller than this many bytes.",
    ),
    verify: bool = typer.Option(
        False,
        "--verify",
        help="Confirm every match with a byte-for-byte comparison.",
    ),
    follow_symlinks: bool = typer.Option(
        False,
        "--follow-symlinks",
        help="Follow symlinks. Off by default so a link is never mistaken for a real copy.",
    ),
    export_json: Optional[Path] = typer.Option(
        None, "--export-json", help="Scan and export duplicate groups to a new JSON file."
    ),
):
    if export_json is not None:
        root = Path(folder or "~").expanduser().absolute()
        if not root.is_dir():
            raise typer.BadParameter(f"Not a directory: {root}", param_hint="FOLDER")
        try:
            matches, stats, sizes = asyncio.run(
                find_duplicates_detailed_async(
                    str(root),
                    workers=workers,
                    min_size=min_size,
                    verify=verify,
                    follow_symlinks=follow_symlinks,
                )
            )
            destination = export_duplicates(
                export_json, str(root), groups_from_hash_map(matches, sizes), stats
            )
        except (OSError, RuntimeError, ValueError) as exc:
            typer.echo(f"Export failed: {exc}", err=True)
            raise typer.Exit(1) from exc
        except KeyboardInterrupt:
            _settle_workers(130)
            raise typer.Exit(130) from None
        typer.echo(f"Exported {len(matches)} duplicate groups to {destination}")
        return

    app = DupsterApp(
        folder=folder,
        workers=workers,
        min_size=min_size,
        verify=verify,
        follow_symlinks=follow_symlinks,
    )
    try:
        app.run()
    except KeyboardInterrupt:
        app.cancel_scan()
        print("\n^C", file=sys.stderr)
        _settle_workers(130)
        raise typer.Exit(code=130) from None
    app.cancel_scan()
    exit_code = app.return_code or 0
    _settle_workers(exit_code)
    if exit_code:
        raise typer.Exit(code=exit_code)
