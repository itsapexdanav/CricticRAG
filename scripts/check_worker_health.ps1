param([string]$Controller = 'http://127.0.0.1:8765')
$ErrorActionPreference = 'Stop'
if (([Uri]$Controller).Host -notin @('127.0.0.1','localhost','[::1]')) { throw 'Only loopback deployment is authorized' }
Invoke-RestMethod -Uri "$Controller/health" -Headers @{Authorization="Bearer $env:CRITICRAG_WORKER_TOKEN"} | ConvertTo-Json -Depth 8
