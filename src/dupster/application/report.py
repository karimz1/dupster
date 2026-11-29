import json
import os
from contextlib import suppress
from pathlib import Path

from dupster import __version__
from dupster.application.scanner import ScanStats
from dupster.domain.models import DuplicateGroup


def export_duplicates(
    destination: Path, root: str, groups: list[DuplicateGroup], stats: ScanStats
) -> Path:
    destination = destination.expanduser().absolute()
    report = {
        "schema_version": 1,
        "dupster_version": __version__,
        "scan_root": os.path.abspath(root),
        "files_scanned": stats.files_seen,
        "duplicate_group_count": len(groups),
        "groups": [
            {
                "index": group.index,
                "sha256": group.hash.split("#", 1)[0],
                "size_bytes": group.size,
                "paths": [os.path.abspath(path) for path in group.files],
            }
            for group in groups
        ],
    }
    output = destination.open("x", encoding="utf-8", newline="\n")
    try:
        with output:
            json.dump(report, output, indent=2)
            output.write("\n")
    except BaseException:
        with suppress(OSError):
            destination.unlink()
        raise
    return destination
