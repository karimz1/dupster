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
    & $uvPath sync --frozen --inexact
    if ($LASTEXITCODE -ne 0) { throw 'Could not set up the Python build environment.' }

    & $uvPath pip install --python .venv/Scripts/python.exe pyinstaller
    if ($LASTEXITCODE -ne 0) { throw 'Could not install PyInstaller.' }

    & $uvPath run --no-sync python tools/build_binary.py
    if ($LASTEXITCODE -ne 0) { throw 'The Dupster build or smoke test failed.' }
} finally {
    Pop-Location
}
