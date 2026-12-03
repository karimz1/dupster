# Run the portable Dupster.exe and the terminal app without installing anything.
#   pwsh packaging/windows/smoke-portable.ps1 dupster-gui-windows-amd64.exe [dupster-windows-amd64.exe] [-Shots dir]
param(
    [Parameter(Mandatory = $true)][string]$App,
    [string]$Cli = '',
    [string]$Shots = 'smoke-screenshots'
)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'common.ps1')
New-Item -ItemType Directory -Force -Path $Shots | Out-Null
$Shots = (Resolve-Path $Shots).Path
$arch = if ($App -match 'arm64') { 'arm64' } else { 'amd64' }
$data = New-TestFolder
Test-App (Resolve-Path $App).Path $data (Join-Path $Shots "windows-$arch-portable.png")
if ($Cli) { Test-Cli (Resolve-Path $Cli).Path $data (Join-Path $Shots "windows-$arch-scan.json") }
Write-Host 'Portable smoke test passed.'
