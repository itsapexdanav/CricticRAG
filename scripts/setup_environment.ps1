param([string]$Environment = '.venv')
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $projectRoot
$environmentPath = [IO.Path]::GetFullPath((Join-Path $projectRoot $Environment))
if (-not $environmentPath.StartsWith($projectRoot + [IO.Path]::DirectorySeparatorChar, [StringComparison]::OrdinalIgnoreCase)) { throw 'Environment must be inside the project' }
if (-not (Test-Path -LiteralPath "$environmentPath/Scripts/python.exe")) {
    python -m venv $environmentPath
    if ($LASTEXITCODE -ne 0) { throw 'venv creation failed' }
}
$projectPython = Join-Path $environmentPath 'Scripts/python.exe'
& $projectPython -c "import sys; assert sys.version_info[:2]==(3,11), 'This lock is validated for Python 3.11; create a Python 3.11 environment'"
if ($LASTEXITCODE -ne 0) { throw 'Incompatible Python environment' }
& $projectPython -m pip install torch==2.7.1 --index-url https://download.pytorch.org/whl/cu128
if ($LASTEXITCODE -ne 0) { throw 'CUDA PyTorch installation failed' }
& $projectPython -m pip install -r requirements-v2.txt
if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed' }
& $projectPython -m pip install -e . --no-deps
if ($LASTEXITCODE -ne 0) { throw 'Project installation failed' }
& $projectPython -m pip check
if ($LASTEXITCODE -ne 0) { throw 'Dependency compatibility check failed' }
& $projectPython -c "import torch; assert torch.cuda.is_available(); x=torch.arange(4,device='cuda'); assert (x*x).sum().item()==14; torch.cuda.synchronize(); print(torch.__version__, torch.cuda.get_device_name(0))"
if ($LASTEXITCODE -ne 0) { throw 'Project CUDA verification failed; CPU fallback is prohibited' }
