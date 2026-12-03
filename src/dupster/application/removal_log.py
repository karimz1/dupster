"""What a cleanup removed, as a list the app shows and exports.

One `RemovedEntry` per file (or empty folder): where it was, its size, the
copy that was kept, the SHA-256 both share, when, and what happened to it
(moved to the Trash, deleted for good, or put back). Exports as JSON, plain
text, or a self-contained HTML page; the labels come from the caller, so the
exports are in the app's language.
"""

import html
import json
import time
from collections.abc import Sequence
from dataclasses import asdict, dataclass

ACTIONS = ("trash", "permanent", "restored")


@dataclass
class RemovedEntry:
    path: str
    size: int
    kept: str
    sha256: str
    time: float
    action: str = "trash"  # one of ACTIONS
    kind: str = "file"  # "file" or "folder"


# English defaults; the app passes translated ones.
DEFAULT_LABELS = {
    "title": "Dupster removal report",
    "created": "Created",
    "summary": "{files} files, {size} freed",
    "path": "Removed file",
    "size": "Size",
    "kept": "Kept copy",
    "sha256": "SHA-256",
    "time": "Time",
    "action": "Action",
    "trash": "Moved to the Trash",
    "permanent": "Deleted for good",
    "restored": "Put back",
    "folder": "Empty folder",
}


def _iso(ts: float) -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(ts))


def to_json(entries: Sequence[RemovedEntry], *, app_version: str = "") -> str:
    data = {
        "app": "dupster",
        "version": app_version,
        "created": _iso(time.time()),
        "files": sum(1 for e in entries if e.kind == "file"),
        "folders": sum(1 for e in entries if e.kind == "folder"),
        "bytes": sum(e.size for e in entries if e.kind == "file"),
        "entries": [dict(asdict(e), time_iso=_iso(e.time)) for e in entries],
    }
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def _action(entry: RemovedEntry, labels: dict) -> str:
    text = labels.get(entry.action, entry.action)
    return f"{labels['folder']} · {text}" if entry.kind == "folder" else text


def to_text(entries: Sequence[RemovedEntry], labels: dict, size_fn=str) -> str:
    labels = {**DEFAULT_LABELS, **labels}
    files = [e for e in entries if e.kind == "file"]
    lines = [
        labels["title"],
        f"{labels['created']}: {_iso(time.time())}",
        labels["summary"].format(files=len(files), size=size_fn(sum(e.size for e in files))),
        "",
    ]
    for e in entries:
        lines.append(e.path)
        lines.append(f"  {labels['action']}: {_action(e, labels)}")
        lines.append(f"  {labels['time']}: {_iso(e.time)}")
        if e.kind == "file":
            lines.append(f"  {labels['size']}: {size_fn(e.size)}")
            lines.append(f"  {labels['kept']}: {e.kept}")
            lines.append(f"  {labels['sha256']}: {e.sha256}")
        lines.append("")
    return "\n".join(lines)


CSS = """
:root { color-scheme: light dark; --bg:#F3F5F9; --card:#fff; --text:#111827; --muted:#556072;
  --border:#E3E8EF; --accent:#0284C7; --ok:#059669; --warn:#B45309; }
@media (prefers-color-scheme: dark) { :root { --bg:#0B0E14; --card:#131821; --text:#E9EDF5;
  --muted:#98A2B5; --border:#232B39; --accent:#38BDF8; --ok:#34D399; --warn:#FBBF24; } }
* { box-sizing: border-box; }
body { margin:0; background:var(--bg); color:var(--text);
  font: 14px/1.45 Inter, "Segoe UI", system-ui, -apple-system, "Noto Sans", "Microsoft YaHei", sans-serif; }
main { max-width: 1100px; margin: 0 auto; padding: 32px 24px 48px; }
h1 { font-size: 26px; margin: 0 0 4px; letter-spacing: -0.3px; }
.meta { color: var(--muted); margin: 0 0 22px; }
.summary { display:inline-block; background:var(--card); border:1px solid var(--border);
  border-radius: 12px; padding: 10px 16px; margin-bottom: 20px; font-weight: 600; }
table { width:100%; border-collapse: separate; border-spacing:0; background:var(--card);
  border:1px solid var(--border); border-radius: 14px; overflow:hidden; }
th, td { text-align:left; padding: 10px 12px; border-bottom:1px solid var(--border); vertical-align: top; }
th { font-size: 12px; text-transform: uppercase; letter-spacing: .6px; color: var(--muted); }
tr:last-child td { border-bottom: 0; }
.path { font-weight: 600; word-break: break-all; }
.kept, .hash { color: var(--muted); word-break: break-all; font-size: 12.5px; }
.hash { font-family: ui-monospace, Menlo, Consolas, monospace; }
.tag { display:inline-block; border-radius: 999px; padding: 2px 9px; font-size: 12px; font-weight:600;
  background: color-mix(in srgb, var(--accent) 14%, transparent); color: var(--accent); white-space: nowrap; }
.tag.permanent { background: color-mix(in srgb, var(--warn) 16%, transparent); color: var(--warn); }
.tag.restored { background: color-mix(in srgb, var(--ok) 16%, transparent); color: var(--ok); }
.num { white-space: nowrap; }
footer { color: var(--muted); font-size: 12px; margin-top: 18px; }
"""


def to_html(
    entries: Sequence[RemovedEntry],
    labels: dict,
    size_fn=str,
    *,
    lang: str = "en",
    app_version: str = "",
) -> str:
    labels = {**DEFAULT_LABELS, **labels}
    esc = html.escape
    files = [e for e in entries if e.kind == "file"]
    rows = []
    for e in entries:
        rows.append(
            "<tr>"
            f'<td><div class="path">{esc(e.path)}</div>'
            + (f"<div class=\"kept\">{esc(labels['kept'])}: {esc(e.kept)}</div>" if e.kept else "")
            + (f'<div class="hash">{esc(e.sha256)}</div>' if e.sha256 else "")
            + "</td>"
            f"<td class=\"num\">{esc(size_fn(e.size)) if e.kind == 'file' else '–'}</td>"
            f'<td class="num">{esc(_iso(e.time))}</td>'
            f'<td><span class="tag {esc(e.action)}">{esc(_action(e, labels))}</span></td>'
            "</tr>"
        )
    summary = labels["summary"].format(files=len(files), size=size_fn(sum(e.size for e in files)))
    return (
        f'<!doctype html>\n<html lang="{esc(lang)}"><head><meta charset="utf-8">'
        f'<meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>{esc(labels['title'])}</title><style>{CSS}</style></head><body><main>"
        f"<h1>{esc(labels['title'])}</h1>"
        f"<p class=\"meta\">{esc(labels['created'])}: {esc(_iso(time.time()))}</p>"
        f'<div class="summary">{esc(summary)}</div>'
        "<table><thead><tr>"
        f"<th>{esc(labels['path'])}</th><th>{esc(labels['size'])}</th>"
        f"<th>{esc(labels['time'])}</th><th>{esc(labels['action'])}</th>"
        "</tr></thead><tbody>" + "".join(rows) + "</tbody></table>"
        f"<footer>Dupster {esc(app_version)}</footer></main></body></html>\n"
    )
