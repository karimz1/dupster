# Shared helpers for the Windows smoke tests.

function Fail($message) { Write-Error $message; exit 1 }

# Run a program (also the windowed Dupster.exe) and capture what it prints.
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

# Three groups of duplicates and a unique file, with spaces and non-ASCII names.
function New-TestFolder {
    $root = Join-Path ([IO.Path]::GetTempPath()) ("dupster-test-" + [guid]::NewGuid().ToString('N').Substring(0, 8))
    $data = Join-Path $root 'Test Photos äöü 照片'
    foreach ($d in @('Holiday', 'Backup copy', 'Docs')) { New-Item -ItemType Directory -Force -Path (Join-Path $data $d) | Out-Null }
    $rng = [System.Random]::new(42)
    foreach ($i in 1..3) {
        $bytes = New-Object byte[] (20000 + $i * 1000)
        $rng.NextBytes($bytes)
        [IO.File]::WriteAllBytes((Join-Path $data "Holiday\file $i.bin"), $bytes)
        Copy-Item (Join-Path $data "Holiday\file $i.bin") (Join-Path $data "Backup copy\file $i (1).bin")
    }
    Copy-Item (Join-Path $data 'Holiday\file 1.bin') (Join-Path $data 'Docs\file 1 again.bin')
    Set-Content -Path (Join-Path $data 'Docs\notes.txt') -Value 'only once'
    return $data
}

# Check version, update connectivity, and a window scan that must find 3 groups.
function Test-App($exe, $data, $shot) {
    $r = Run $exe '--version'
    if ($r.Code -ne 0 -or $r.Output -notmatch 'Dupster \d') { Fail "$exe --version failed" }
    $r = Run $exe '--check-update-connection'
    if ($r.Code -ne 0 -or $r.Output -notmatch 'Update endpoint TLS check passed') { Fail "$exe --check-update-connection failed" }
    $env:QT_QPA_PLATFORM = 'offscreen'
    $r = Run $exe '--self-test'
    if ($r.Code -ne 0 -or $r.Output -notmatch 'self-test passed') { Fail "$exe --self-test failed" }
    $env:DUPSTER_SELF_TEST_EXPECT_GROUPS = '3'
    $env:DUPSTER_SELF_TEST_SCREENSHOT = $shot
    $r = Run $exe "gui `"$data`" --self-test"
    Remove-Item Env:DUPSTER_SELF_TEST_EXPECT_GROUPS, Env:DUPSTER_SELF_TEST_SCREENSHOT
    if ($r.Code -ne 0 -or $r.Output -notmatch 'found 3 groups') { Fail "Scanning with $exe did not find the 3 groups" }
}

function Test-Cli($cli, $data, $json) {
    $r = Run $cli '--version'
    if ($r.Code -ne 0) { Fail 'terminal app --version failed' }
    $r = Run $cli "`"$data`" --export-json `"$json`""
    if ($r.Code -ne 0) { Fail 'terminal app scan failed' }
    $report = Get-Content $json -Raw | ConvertFrom-Json
    if ($report.duplicate_group_count -ne 3) { Fail "terminal app found $($report.duplicate_group_count) groups, expected 3" }
    Write-Host 'Terminal app found the 3 groups'
}
