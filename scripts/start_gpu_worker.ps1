param([Parameter(Mandatory=$true)][string]$GpuUuid, [string]$WorkerId = 'local-worker', [string]$Controller = 'http://127.0.0.1:8765')
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $projectRoot
if (-not $env:CRITICRAG_WORKER_TOKEN) { throw 'Set CRITICRAG_WORKER_TOKEN for authenticated loopback operation' }
if ($WorkerId -notmatch '^[A-Za-z0-9_-]+$') { throw 'Invalid worker ID' }
$pidFile = Join-Path $projectRoot "results/workers/$WorkerId.json"
if (Test-Path -LiteralPath $pidFile) { throw 'Worker PID record already exists; inspect it first' }
New-Item -ItemType Directory -Force -Path (Join-Path $projectRoot 'results/workers') | Out-Null
$worker = Start-Process -FilePath (Join-Path $projectRoot '.venv/Scripts/python.exe') -ArgumentList @('-m','distributed.worker','--gpu-uuid',$GpuUuid,'--worker-id',$WorkerId,'--controller',$Controller) -WorkingDirectory $projectRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput "results/workers/$WorkerId.out.log" -RedirectStandardError "results/workers/$WorkerId.err.log"
@{pid=$worker.Id; worker_id=$WorkerId; created=$worker.StartTime.ToUniversalTime().ToString('o')} | ConvertTo-Json | Set-Content -LiteralPath $pidFile -Encoding UTF8
