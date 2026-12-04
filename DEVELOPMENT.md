# Developing Dupster

Run the commands below from the repository root with `uv` installed. Development and builds require Python 3.15 or newer. The repository and GitHub Actions use the exact version pinned in [`.python-version`](.python-version). If it is missing locally, `uv sync` can download it.

## Windows installer

Install NSIS 3 in its default Program Files directory or add the directory containing `makensis.exe` to `PATH`. [Download NSIS](https://nsis.sourceforge.io/Download)

In PowerShell, run the installer build.

```powershell
.\build.ps1 -Installer
```

The script sets up the desktop dependencies and PyInstaller, builds the installer, and smoke-tests the portable desktop app. The filenames use your architecture (`amd64` or `arm64`).

- Installer `dist/gui/dupster-setup-windows-<arch>.exe`
- Portable desktop app `dist/gui/dupster-gui-windows-<arch>.exe`

If the PowerShell execution policy blocks the script, override it for this invocation.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\build.ps1 -Installer
```

## Standalone CLI build

Use the Windows script without arguments to build and smoke-test the CLI executable.

```powershell
.\build.ps1
```

If the execution policy blocks the script, use `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\build.ps1`.

On Linux and macOS, run the shell script.

```bash
bash build.sh
```

The executable bundles Python and lands in `dist/` as `dupster-<os>-<arch>`, with `.exe` on Windows. The [Standalone Binaries workflow](.github/workflows/standalone-binaries.yml) uses these scripts for the six CLI release targets. You can also run the workflow manually from the Actions tab to test packaging.

## Desktop builds on macOS and Linux

```bash
uv sync --extra gui
uv pip install pyinstaller
uv run --no-sync python tools/build_gui.py
```

The build produces a `.dmg` on macOS or an `.AppImage` on Linux in `dist/gui/`.

## Tests

Run the core tests with the development dependencies.

```bash
uv sync --extra dev
uv run --no-sync pytest --ignore=tests/gui -v
```

Install the GUI test dependencies to run the desktop UI tests. The tests use Qt's offscreen platform by default.

```bash
uv sync --extra dev --extra gui --extra gui-test
uv run --no-sync pytest tests/gui -v
```

The [scanner tests](tests/test_scanner_staged.py) compare the staged pipeline against a brute-force reference over generated adversarial trees.

## Desktop translations and screenshots

Install the `gui` extra with `uv sync --extra gui` if you have not already installed the desktop dependencies. After changing UI text, update and compile the translations.

```bash
uv run --no-sync python tools/i18n.py update
uv run --no-sync python tools/i18n.py release
```

To capture screenshots on Linux, create a demo folder with Pillow from the `gui` extra and run the screenshot tool with `xvfb-run`.

```bash
uv run --no-sync python tools/generate_gui_demo.py temp/demo-home
xvfb-run -a uv run --no-sync python tools/gui_screenshots.py temp/demo-home temp/screenshots
```

## Scanner benchmarks

Compare the staged scanner with the previous full-read approach on an existing directory or a generated data set.

```bash
uv run python tools/benchmark.py ~/Downloads
uv run python tools/benchmark.py --generate temp/bench --files 8000
```
