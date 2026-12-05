# Install, check and uninstall the Dupster setup silently, the way CI tests it.
#   pwsh packaging/windows/smoke-installer.ps1 dist/gui/dupster-setup-windows-amd64.exe [-AllUsers]
param(
    [Parameter(Mandatory = $true)][string]$Setup,
    [switch]$AllUsers,
    [string]$Shots = 'smoke-screenshots'
)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'common.ps1')
New-Item -ItemType Directory -Force -Path $Shots | Out-Null
$Shots = (Resolve-Path $Shots).Path
$arch = if ($Setup -match 'arm64') { 'arm64' } else { 'amd64' }
$scope = if ($AllUsers) { 'everyone' } else { 'just-me' }

$root = if ($AllUsers) { 'HKLM:' } else { 'HKCU:' }
$dir = if ($AllUsers) { Join-Path $env:ProgramFiles 'Dupster' } else { Join-Path $env:LOCALAPPDATA 'Programs\Dupster' }
$uninstallKey = "$root\Software\Microsoft\Windows\CurrentVersion\Uninstall\Dupster"
$menuKey = "$root\Software\Classes\Directory\shell\Dupster"
$bgKey = "$root\Software\Classes\Directory\Background\shell\Dupster"
$startMenu = if ($AllUsers) { [Environment]::GetFolderPath('CommonPrograms') } else { [Environment]::GetFolderPath('Programs') }
$desktop = if ($AllUsers) { [Environment]::GetFolderPath('CommonDesktopDirectory') } else { [Environment]::GetFolderPath('DesktopDirectory') }
$shortcuts = @((Join-Path $startMenu 'Dupster.lnk'), (Join-Path $desktop 'Dupster.lnk'))

$installArgs = if ($AllUsers) { '/S /ALLUSERS' } else { '/S' }
$r = Run (Resolve-Path $Setup).Path $installArgs
if ($r.Code -ne 0) { Fail "Installer exited with $($r.Code)" }

# Files
foreach ($f in @('Dupster.exe', 'Uninstall.exe', '_internal')) {
    if (-not (Test-Path (Join-Path $dir $f))) { Fail "Missing $f in $dir" }
}

# Add/Remove Programs
$entry = Get-ItemProperty $uninstallKey
if ($entry.DisplayName -ne 'Dupster') { Fail "DisplayName is $($entry.DisplayName)" }
if ($entry.Publisher -ne 'Karim Zouine') { Fail "Publisher is $($entry.Publisher)" }
if (-not $entry.DisplayVersion) { Fail 'DisplayVersion missing' }
if ($entry.DisplayIcon -notlike '*Dupster.exe*') { Fail "DisplayIcon is $($entry.DisplayIcon)" }
if ($entry.URLInfoAbout -ne 'https://dupster.karimzouine.com/') { Fail "URLInfoAbout is $($entry.URLInfoAbout)" }
if ($entry.HelpLink -ne 'https://dupster.karimzouine.com/') { Fail "HelpLink is $($entry.HelpLink)" }
if ($entry.URLUpdateInfo -ne 'https://dupster.karimzouine.com/download') { Fail "URLUpdateInfo is $($entry.URLUpdateInfo)" }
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

# Uninstaller registered, shortcuts point at the installed exe
if (-not (Test-Path (($entry.UninstallString -replace '"', '') -replace ' /ALLUSERS', ''))) { Fail "UninstallString points nowhere: $($entry.UninstallString)" }
$shell = New-Object -ComObject WScript.Shell
foreach ($shortcut in $shortcuts) {
    if (-not (Test-Path -LiteralPath $shortcut -PathType Leaf)) { Fail "Missing shortcut $shortcut" }
    $lnk = $shell.CreateShortcut($shortcut)
    if ($lnk.TargetPath -ne (Join-Path $dir 'Dupster.exe')) { Fail "Shortcut $shortcut points to $($lnk.TargetPath)" }
    Write-Host "$shortcut -> $($lnk.TargetPath)"
}

# The installed app runs and scans, started the way the context menu starts it
$exe = Join-Path $dir 'Dupster.exe'
$data = New-TestFolder
Test-App $exe $data (Join-Path $Shots "windows-$arch-installed-$scope.png")
$menuCommand = (Get-ItemProperty "$menuKey\command").'(default)' -replace '%V', $data
Write-Host "Context menu command for the test folder: $menuCommand"
$menuExe, $menuArgs = ($menuCommand -split '" ', 2)
$env:QT_QPA_PLATFORM = 'offscreen'
$env:DUPSTER_SELF_TEST_EXPECT_GROUPS = '3'
$r = Run ($menuExe.Trim('"')) "$menuArgs --self-test"
Remove-Item Env:DUPSTER_SELF_TEST_EXPECT_GROUPS
if ($r.Code -ne 0 -or $r.Output -notmatch 'found 3 groups') { Fail 'The context menu command did not scan the folder' }

# Exercise the updater's setup mode with the existing app still running.
Remove-Item -LiteralPath $shortcuts[1]
Remove-ItemProperty $uninstallKey -Name DisplayVersion
$oldTimestamp = [datetime]::new(2001, 1, 1, 0, 0, 0, [DateTimeKind]::Utc)
[IO.File]::SetLastWriteTimeUtc($exe, $oldTimestamp)
$app = Start-Process -FilePath $exe -PassThru
$update = $null
try {
    if ($app.WaitForExit(1500)) { throw "Dupster exited before the update started" }
    $argsForUpdate = "$installArgs /UPDATE=$($app.Id)"
    $update = Start-Process -FilePath (Resolve-Path $Setup).Path -ArgumentList $argsForUpdate -PassThru
    if ($update.WaitForExit(2000)) { throw "Setup exited while Dupster was still running (code $($update.ExitCode))" }
    if ((Get-Item $exe).LastWriteTimeUtc -ne $oldTimestamp) { throw 'Setup replaced the running executable' }
    $app.Kill()
    if (-not $app.WaitForExit(10000)) { throw 'Dupster did not exit' }
    if (-not $update.WaitForExit(120000)) { throw 'Update setup did not finish' }
    if ($update.ExitCode -ne 0) { throw "Update setup exited with $($update.ExitCode)" }
}
finally {
    if (-not $app.HasExited) { $app.Kill() }
    if ($update -and -not $update.HasExited) { $update.Kill() }
}
if ((Get-Item $exe).LastWriteTimeUtc -eq $oldTimestamp) { Fail 'Update did not replace the existing Dupster executable' }
if ((Get-ItemProperty $uninstallKey).DisplayVersion -ne $entry.DisplayVersion) { Fail 'Update did not refresh the existing registration' }
if (Test-Path -LiteralPath $shortcuts[1]) { Fail 'Update recreated the removed desktop shortcut' }
$r = Run $exe '--version'
if ($r.Code -ne 0 -or $r.Output -notmatch 'Dupster ') { Fail 'Updated executable did not start' }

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
foreach ($shortcut in $shortcuts) {
    if (Test-Path -LiteralPath $shortcut) { Fail "Shortcut $shortcut still exists" }
}
$r = Run (Resolve-Path $Setup).Path "$installArgs /UPDATE=0"
if ($r.Code -ne 2 -or (Test-Path $dir)) { Fail 'Update did not reject a missing installation' }
Write-Host 'Installer smoke test passed: install, app start, upgrade, uninstall and missing-install rejection.'
