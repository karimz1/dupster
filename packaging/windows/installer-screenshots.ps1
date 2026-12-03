# Walk through the installer pages with the keyboard and take a screenshot of
# each one (used by CI to show the installer in pull requests).
#   pwsh packaging/windows/installer-screenshots.ps1 dupster-setup-windows-amd64.exe out-dir
param([Parameter(Mandatory = $true)][string]$Setup, [string]$Out = 'installer-screenshots')
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
New-Item -ItemType Directory -Force -Path $Out | Out-Null
$shell = New-Object -ComObject WScript.Shell

function Shot($name) {
    Start-Sleep -Seconds 2
    $b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
    $bmp = New-Object System.Drawing.Bitmap $b.Width, $b.Height
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen($b.Location, [System.Drawing.Point]::Empty, $b.Size)
    $bmp.Save((Join-Path $Out "$name.png"), [System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose(); $bmp.Dispose()
    Write-Host "saved $name.png"
}
function Press($keys) {
    $null = $shell.AppActivate($script:proc.Id)
    Start-Sleep -Milliseconds 400
    [System.Windows.Forms.SendKeys]::SendWait($keys)
}

$script:proc = Start-Process -FilePath (Resolve-Path $Setup).Path -PassThru
Start-Sleep -Seconds 4
Shot '01-language'
Press '{ENTER}'; Shot '02-welcome'
Press '{ENTER}'; Shot '03-who'
Press '{ENTER}'; Shot '04-components'
Press '{ENTER}'; Shot '05-folder'
Press '{ENTER}'; Start-Sleep -Seconds 20; Shot '06-finish'
# Leave without starting the app, then remove it again.
Press ' '            # untick "Run Dupster"
Press '{ENTER}'
Start-Sleep -Seconds 3
Get-Process Dupster -ErrorAction SilentlyContinue | Stop-Process -Force
$dir = Join-Path $env:LOCALAPPDATA 'Programs\Dupster'
if (Test-Path "$dir\Uninstall.exe") { Start-Process "$dir\Uninstall.exe" -ArgumentList '/S' -Wait }

# The same installer in German and Chinese. The installer remembers the
# language it was last run in and then skips the language prompt, so preset it.
$langKey = 'HKCU:\Software\Dupster'
foreach ($lang in @(@{ Name = 'german'; Id = 1031 }, @{ Name = 'chinese'; Id = 2052 })) {
    New-Item -Force -Path $langKey | Out-Null
    Set-ItemProperty -Path $langKey -Name InstallerLanguage -Value "$($lang.Id)"
    $script:proc = Start-Process -FilePath (Resolve-Path $Setup).Path -PassThru
    Start-Sleep -Seconds 4
    Shot "07-$($lang.Name)-welcome"
    Press '{ENTER}'; Shot "08-$($lang.Name)-who"
    Press '{ENTER}'; Shot "09-$($lang.Name)-components"
    Stop-Process -Id $script:proc.Id -Force
    Start-Sleep -Seconds 1
}
Remove-Item -Force -Recurse $langKey -ErrorAction SilentlyContinue
