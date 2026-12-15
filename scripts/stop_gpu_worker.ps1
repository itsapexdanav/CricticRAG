param([string]$WorkerId = 'local-worker')
$ErrorActionPreference = 'Stop'
if ($WorkerId -notmatch '^[A-Za-z0-9_-]+$') { throw 'Invalid worker ID' }
Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)
$pidFile = "results/workers/$WorkerId.json"
$record = Get-Content -LiteralPath $pidFile -Raw | ConvertFrom-Json
$worker = Get-Process -Id $record.pid -ErrorAction Stop
if ($worker.StartTime.ToUniversalTime().ToString('o') -ne $record.created) { throw 'PID identity changed; refusing to stop another process' }
if ($worker.Path -ne (Join-Path (Get-Location).Path '.venv/Scripts/python.exe')) { throw 'Process executable does not match project worker' }
Stop-Process -Id $worker.Id
Remove-Item -LiteralPath $pidFile
