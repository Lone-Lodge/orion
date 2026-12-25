# start_on_windows.ps1 - does a Windows program that was made on Linux start on a real Windows?
#
#   pwsh tools/start_on_windows.ps1 continent-1.0-win.zip
#
# It is unpacked and started as somebody does with two clicks. A machine without a graphics card
# cannot run the game, but then a box says why, and it is in the log. Wine forgives what Windows
# does not, so this is asked here.
param([string]$zip)
$out = Join-Path $env:TEMP 'started'
Remove-Item $out -Recurse -Force -ErrorAction Ignore
Expand-Archive $zip $out
$exe = Get-ChildItem $out -Recurse -Filter *.exe | Select-Object -First 1
$name = $exe.BaseName
$log = Join-Path $env:LOCALAPPDATA "$name\log.txt"
Remove-Item (Split-Path $log) -Recurse -Force -ErrorAction Ignore

explorer.exe $exe.FullName
$seen = $null
foreach ($turn in 1..60) {
    Start-Sleep -Milliseconds 500
    $it = Get-Process $name -ErrorAction Ignore | Select-Object -First 1
    if ($it -and $it.MainWindowTitle) { $seen = $it.MainWindowTitle }
    if ($seen -and (Test-Path $log) -and (Get-Item $log).Length -gt 0) { break }
}
$it = Get-Process $name -ErrorAction Ignore | Select-Object -First 1
Write-Host "runs: $([bool]$it)   window: '$seen'   log: $(Test-Path $log)"
if (Test-Path $log) { Get-Content $log }
if (-not $it -or -not $seen -or -not (Test-Path $log)) {
    # What Windows itself says of it.
    Get-WinEvent -FilterHashtable @{LogName = 'Application'; StartTime = (Get-Date).AddMinutes(-3)} -ErrorAction Ignore |
        Where-Object Message -match $name | Select-Object -First 5 | Format-List ProviderName, Id, Message
    $again = Start-Process $exe.FullName -PassThru
    if ($again.WaitForExit(10000)) { Write-Host ('started without Explorer it ends with 0x{0:X8}' -f $again.ExitCode) }
    else { Write-Host "started without Explorer it runs, with the window '$((Get-Process -Id $again.Id).MainWindowTitle)'" }
    Get-Process $name -ErrorAction Ignore | Stop-Process -Force
    Write-Host 'start_on_windows: FAIL'
    exit 1
}
$it | Stop-Process -Force
Write-Host 'start_on_windows: PASS'
