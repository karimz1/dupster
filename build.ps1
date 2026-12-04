# Use .\build.ps1 -Installer to build the Windows desktop app with NSIS 3.
param([switch]$Installer)

$ErrorActionPreference = 'Stop'

$uv = Get-Command uv.exe -ErrorAction SilentlyContinue
if ($uv) {
    $uvPath = $uv.Source
} else {
    $uvPath = Join-Path $env:USERPROFILE '.local\bin\uv.exe'
    if (-not (Test-Path -LiteralPath $uvPath -PathType Leaf)) {
        throw 'uv is required. Install uv, then reopen PowerShell and run .\build.ps1 again.'
    }
}

Push-Location -LiteralPath $PSScriptRoot
try {
    $syncArgs = @('sync', '--frozen', '--inexact')
    if ($Installer) { $syncArgs += @('--extra', 'gui') }
    & $uvPath @syncArgs
    if ($LASTEXITCODE -ne 0) { throw 'Could not set up the Python build environment.' }

    & $uvPath pip install --python .venv/Scripts/python.exe pyinstaller
    if ($LASTEXITCODE -ne 0) { throw 'Could not install PyInstaller.' }

    if ($Installer) {
        & $uvPath run --no-sync python tools/build_gui.py --require-installer
        if ($LASTEXITCODE -ne 0) { throw 'The Dupster installer build or desktop smoke test failed.' }
    } else {
        & $uvPath run --no-sync python tools/build_binary.py
        if ($LASTEXITCODE -ne 0) { throw 'The Dupster build or smoke test failed.' }
    }
} finally {
    Pop-Location
}
