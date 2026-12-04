# Use .\build.ps1 -Installer to build the Windows desktop app with NSIS 3.
param([switch]$Installer)

$ErrorActionPreference = 'Stop'

if ($Installer) {
    $outputDirectory = Join-Path $PSScriptRoot 'dist\gui'
    $buildScript = 'tools/build_gui.py'
    $nameOption = '--names'
    $buildOptions = @('--require-installer')
    $buildFailure = 'The Dupster installer build or desktop smoke test failed.'
} else {
    $outputDirectory = Join-Path $PSScriptRoot 'dist'
    $buildScript = 'tools/build_binary.py'
    $nameOption = '--name-only'
    $buildOptions = @()
    $buildFailure = 'The Dupster build or smoke test failed.'
}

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

    if (Test-Path -LiteralPath $outputDirectory -PathType Container) {
        $outputNames = & $uvPath run --no-sync python $buildScript $nameOption
        if ($LASTEXITCODE -ne 0 -or -not $outputNames) { throw 'Could not determine the build output names.' }

        foreach ($name in $outputNames) {
            if ($name -notmatch '^dupster-[a-z0-9-]+\.exe$') { throw "Unexpected build output name: $name" }
            $outputPath = Join-Path $outputDirectory $name
            if (Test-Path -LiteralPath $outputPath -PathType Leaf) {
                Write-Host "Removing previous build: $outputPath"
                Remove-Item -LiteralPath $outputPath -Force
            }
        }
    }

    & $uvPath run --no-sync python $buildScript @buildOptions
    if ($LASTEXITCODE -ne 0) { throw $buildFailure }
} finally {
    Pop-Location
}

Write-Host "Build output: $outputDirectory"
if ([Environment]::UserInteractive -and -not $env:CI) {
    try {
        Invoke-Item -LiteralPath $outputDirectory
    } catch {
        Write-Warning "Could not open the build output in Explorer: $($_.Exception.Message)"
    }
}
Write-Host 'Done.'
