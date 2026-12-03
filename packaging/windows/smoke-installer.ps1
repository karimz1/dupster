# Install, check and uninstall the Dupster setup silently, the way CI tests it.
#   pwsh packaging/windows/smoke-installer.ps1 dist/gui/dupster-setup-windows-amd64.exe [-AllUsers]
param(
    [Parameter(Mandatory = $true)][string]$Setup,
    [switch]$AllUsers
)
$ErrorActionPreference = 'Stop'

function Fail($message) { Write-Error $message; exit 1 }

function Run($file, $arguments) {
    Write-Host "+ $file $arguments"
    $out = New-TemporaryFile
    $err = New-TemporaryFile
    $p = Start-Process -FilePath $file -ArgumentList $arguments -Wait -PassThru -NoNewWindow `
        -RedirectStandardOutput $out -RedirectStandardError $err
    $text = (Get-Content $out -Raw) + (Get-Content $err -Raw)
    if ($text) { Write-Host $text }
    return @{ Code = $p.ExitCode; Output = "$text" }
}

$root = if ($AllUsers) { 'HKLM:' } else { 'HKCU:' }
$dir = if ($AllUsers) { Join-Path $env:ProgramFiles 'Dupster' } else { Join-Path $env:LOCALAPPDATA 'Programs\Dupster' }
$uninstallKey = "$root\Software\Microsoft\Windows\CurrentVersion\Uninstall\Dupster"
$menuKey = "$root\Software\Classes\Directory\shell\Dupster"
$bgKey = "$root\Software\Classes\Directory\Background\shell\Dupster"
$startMenu = if ($AllUsers) { [Environment]::GetFolderPath('CommonPrograms') } else { [Environment]::GetFolderPath('Programs') }
$shortcut = Join-Path $startMenu 'Dupster.lnk'

$installArgs = if ($AllUsers) { '/S /ALLUSERS' } else { '/S' }
$r = Run (Resolve-Path $Setup).Path $installArgs
if ($r.Code -ne 0) { Fail "Installer exited with $($r.Code)" }

# Files
foreach ($f in @('Dupster.exe', 'Uninstall.exe', '_internal')) {
    if (-not (Test-Path (Join-Path $dir $f))) { Fail "Missing $f in $dir" }
}
if (-not (Test-Path $shortcut)) { Fail "Missing Start Menu shortcut $shortcut" }

# Add/Remove Programs
$entry = Get-ItemProperty $uninstallKey
if ($entry.DisplayName -ne 'Dupster') { Fail "DisplayName is $($entry.DisplayName)" }
if ($entry.Publisher -ne 'Karim Zouine') { Fail "Publisher is $($entry.Publisher)" }
if (-not $entry.DisplayVersion) { Fail 'DisplayVersion missing' }
if ($entry.DisplayIcon -notlike '*Dupster.exe*') { Fail "DisplayIcon is $($entry.DisplayIcon)" }
if ($entry.URLInfoAbout -ne 'https://github.com/karimz1/dupster') { Fail "URLInfoAbout is $($entry.URLInfoAbout)" }
Write-Host "Add/Remove Programs: $($entry.DisplayName) $($entry.DisplayVersion) by $($entry.Publisher)"

# Explorer context menu on folders and folder backgrounds
foreach ($key in @($menuKey, $bgKey)) {
    $label = (Get-ItemProperty $key).'(default)'
    $command = (Get-ItemProperty "$key\command").'(default)'
    $icon = (Get-ItemProperty $key).Icon
    if (-not $label) { Fail "No label on $key" }
    if ($command -notlike '*Dupster.exe" gui "%V"') { Fail "Unexpected command on ${key}: $command" }
    if ($icon -notlike '*Dupster.exe*') { Fail "No icon on $key" }
    Write-Host "Context menu: '$label' -> $command"
}

# The installed app runs
$exe = Join-Path $dir 'Dupster.exe'
$r = Run $exe '--version'
if ($r.Code -ne 0 -or $r.Output -notmatch 'Dupster \d') { Fail '--version failed' }
$env:QT_QPA_PLATFORM = 'offscreen'
$r = Run $exe '--self-test'
if ($r.Code -ne 0 -or $r.Output -notmatch 'self-test passed') { Fail '--self-test failed' }
$r = Run $exe "gui `"$env:TEMP`" --self-test"
if ($r.Code -ne 0) { Fail 'Starting with a folder (as the context menu does) failed' }

# Uninstall; the uninstaller copies itself away and returns early, so wait for it.
$uargs = if ($AllUsers) { '/S /ALLUSERS' } else { '/S' }
$r = Run (Join-Path $dir 'Uninstall.exe') $uargs
if ($r.Code -ne 0) { Fail "Uninstaller exited with $($r.Code)" }
$deadline = (Get-Date).AddSeconds(90)
while ((Test-Path $dir) -and (Get-Date) -lt $deadline) { Start-Sleep -Seconds 1 }

if (Test-Path $dir) { Get-ChildItem -Recurse $dir | Select-Object -First 20 | Out-String | Write-Host; Fail "$dir still exists" }
foreach ($key in @($uninstallKey, $menuKey, $bgKey, "$root\Software\Dupster")) {
    if (Test-Path $key) { Fail "$key still exists after uninstall" }
}
if (Test-Path $shortcut) { Fail 'Start Menu shortcut still exists' }
Write-Host 'Installer smoke test passed: install, registry, context menu, app start, uninstall and cleanup.'
