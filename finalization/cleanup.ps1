$ErrorActionPreference = 'Stop'
$workspacePath = (Resolve-Path -LiteralPath '.').Path
$workspacePrefix = $workspacePath.TrimEnd('\') + '\'
$backupRecord = Get-Content -LiteralPath 'submission_history/checkpoint.json' -Raw | ConvertFrom-Json
if ($backupRecord.files -lt 46000 -or -not (Test-Path -LiteralPath $backupRecord.archive)) { throw 'Verified recovery checkpoint required' }
$excludedRoots = @('.venv','.git','.cache','submission_history','submission_dist','.agents','.codex','.aws')
$candidatePaths = @()
foreach ($folder in Get-ChildItem -LiteralPath $workspacePath -Directory -Force) {
    if ($excludedRoots -contains $folder.Name) { continue }
    if ($folder.Name -in @('__pycache__','.pytest_cache')) { $candidatePaths += $folder.FullName; continue }
    $candidatePaths += @(Get-ChildItem -LiteralPath $folder.FullName -Directory -Recurse -Force | Where-Object { $_.Name -in @('__pycache__','.pytest_cache') } | Select-Object -ExpandProperty FullName)
}
$removedFiles = @(); $removedDirectories = @(); $reviewRequired = @(); [long]$removedBytes = 0
foreach ($candidate in ($candidatePaths | Sort-Object -Unique)) {
    if (-not (Test-Path -LiteralPath $candidate)) { continue }
    $resolvedCandidate = (Resolve-Path -LiteralPath $candidate).Path
    if (-not $resolvedCandidate.StartsWith($workspacePrefix,[StringComparison]::OrdinalIgnoreCase)) { throw 'Cleanup target escapes workspace' }
    if ((Get-Item -LiteralPath $resolvedCandidate).Attributes -band [IO.FileAttributes]::ReparsePoint) { $reviewRequired += $resolvedCandidate; continue }
    $parts = $resolvedCandidate.Substring($workspacePrefix.Length).Split('\')
    if (@($parts | Where-Object { $excludedRoots -contains $_ }).Count -gt 0) { throw 'Protected runtime/cache directory in deletion target' }
    $files = @(Get-ChildItem -LiteralPath $resolvedCandidate -File -Recurse -Force)
    if ((Split-Path -Leaf $resolvedCandidate) -eq '__pycache__' -and @($files | Where-Object { $_.Extension -notin @('.pyc','.pyo') }).Count -gt 0) { $reviewRequired += $resolvedCandidate; continue }
    foreach ($file in $files) { $removedFiles += @{path=$file.FullName;bytes=$file.Length}; $removedBytes += $file.Length }
    Remove-Item -LiteralPath $resolvedCandidate -Recurse -Force
    $removedDirectories += $resolvedCandidate
}
$receipt = @{status='completed';policy='Verified first-party Python/test caches only';files=$removedFiles.Count;bytes=$removedBytes;directories=$removedDirectories;removed_files=$removedFiles;review_required=$reviewRequired;protected='Virtual environment, Git, model/dataset caches, SQLite and scientific artifacts retained'}
$json = $receipt | ConvertTo-Json -Depth 8
[IO.File]::WriteAllText((Join-Path $workspacePath 'results/finalization/cache-cleanup.json'),$json,(New-Object Text.UTF8Encoding($false)))
Write-Output "Removed $($removedFiles.Count) regenerable cache files ($removedBytes bytes)"
