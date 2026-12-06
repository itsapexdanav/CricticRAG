param([string]$Output = 'results/infrastructure/hardware.json')
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)
& ./.venv/Scripts/python.exe -m gpu.discovery --output $Output
if ($LASTEXITCODE -ne 0) { throw 'GPU discovery failed' }
