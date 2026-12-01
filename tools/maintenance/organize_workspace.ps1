$ErrorActionPreference = 'Stop'
$workspace = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../..')).Path
if (Test-Path -LiteralPath (Join-Path $workspace 'output/cleanup_manifest.json')) { throw 'Cleanup has already run. Preserve the original audit; review changes before running again.' }
$audit = [System.Collections.Generic.List[object]]::new()
function Checked-Path([string]$relative) {
    $absolute = [System.IO.Path]::GetFullPath((Join-Path $workspace $relative))
    if (-not $absolute.StartsWith($workspace + [System.IO.Path]::DirectorySeparatorChar, [System.StringComparison]::OrdinalIgnoreCase)) { throw "Outside workspace: $absolute" }
    return $absolute
}
function Ensure-Folder([string]$relative) {
    $target = Checked-Path $relative
    if (-not (Test-Path -LiteralPath $target)) { New-Item -ItemType Directory -Path $target | Out-Null }
}
function Move-File([string]$source, [string]$destination) {
    $from = Checked-Path $source
    $to = Checked-Path $destination
    if (-not (Test-Path -LiteralPath $from)) { return }
    if (Test-Path -LiteralPath $to) { throw "Destination exists: $to" }
    $parent = Split-Path -Parent $to
    if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
    $hash = (Get-FileHash -LiteralPath $from -Algorithm SHA256).Hash
    Move-Item -LiteralPath $from -Destination $to
    $audit.Add([pscustomobject]@{action='move'; source=$source; destination=$destination; sha256=$hash})
}
foreach ($folder in @('docs','docs/figures','docs/reports','dist','tools/reporting','tools/diagnostics','archive/diagnostics','archive/inventory_before_cleanup','output/exports','output/test-results')) { Ensure-Folder $folder }

# Retain the prior inventory as historical evidence before updating live paths.
foreach ($name in @('source_manifest.csv','source_mapping.json','sheet_inventory.json')) {
    $source = Checked-Path "data/processed/$name"
    $backup = Checked-Path "archive/inventory_before_cleanup/$name"
    if ((Test-Path -LiteralPath $source) -and -not (Test-Path -LiteralPath $backup)) { Copy-Item -LiteralPath $source -Destination $backup }
}

# Remove only exact root duplicates, keeping their authoritative source copies.
$inputRoot = Checked-Path '00_INPUT Documents'
foreach ($pdf in @(Get-ChildItem -LiteralPath $workspace -File -Filter '*.pdf')) {
    $digest = (Get-FileHash -LiteralPath $pdf.FullName -Algorithm SHA256).Hash
    $match = Get-ChildItem -LiteralPath $inputRoot -Recurse -File -Filter $pdf.Name | Where-Object { (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash -eq $digest } | Select-Object -First 1
    if ($null -ne $match) {
        $verified = Checked-Path $pdf.Name
        Remove-Item -LiteralPath $verified
        $audit.Add([pscustomobject]@{action='remove_identical_copy'; source=$pdf.Name; destination=$match.FullName.Substring($workspace.Length+1).Replace('\','/'); sha256=$digest})
    }
}
Move-File 'STREAMLIT_README.md' 'docs/STREAMLIT_README.md'
foreach ($file in @(Get-ChildItem -LiteralPath (Checked-Path 'output') -File)) {
    if ($file.Name -like 'create_validator_*.py') { Move-File "output/$($file.Name)" "tools/reporting/$($file.Name)" }
    elseif ($file.Extension -eq '.py') { Move-File "output/$($file.Name)" "tools/diagnostics/$($file.Name)" }
    elseif ($file.Name -like 'G1_5_Validator_*.zip') { Move-File "output/$($file.Name)" "dist/$($file.Name)" }
    elseif ($file.Extension -eq '.docx' -or $file.Name -eq 'G1_5_Validator_Technische_Dokumentation.md') { Move-File "output/$($file.Name)" "docs/reports/$($file.Name)" }
    elseif ($file.Name -like 'G1_5_Validator_Uebersicht.*') { Move-File "output/$($file.Name)" "docs/figures/$($file.Name)" }
    elseif ($file.Name -like 'G1_5_BOM_prototype_*.xlsx') { Move-File "output/$($file.Name)" "output/exports/$($file.Name)" }
    elseif ($file.Extension -eq '.png' -or $file.Name -eq 'new_pricelist_extracted.txt' -or $file.Extension -eq '.log') { Move-File "output/$($file.Name)" "archive/diagnostics/$($file.Name)" }
    elseif ($file.Extension -eq '.xml') { Move-File "output/$($file.Name)" "output/test-results/$($file.Name)" }
    elseif ($file.Name -eq 'cloud_deployment_manifest.json') { Move-File "output/$($file.Name)" "dist/$($file.Name)" }
}

# Generated Python/test caches only. Every recursive target is checked first.
$caches = @(Get-ChildItem -LiteralPath $workspace -Directory -Force | Where-Object { $_.Name -like 'pytest-cache-files-*' })
$caches += @(Get-ChildItem -LiteralPath (Checked-Path 'output') -Directory | Where-Object { $_.Name -match '(test_tmp|test_tmp_v\d|_tests|reference_tests|deployment_tests)' })
$caches += @(Get-ChildItem -LiteralPath $workspace -Recurse -Directory -Filter '__pycache__' | Where-Object { -not $_.FullName.Contains('\.pdf_tools\') })
foreach ($cache in $caches | Sort-Object FullName -Unique) {
    $relative = $cache.FullName.Substring($workspace.Length+1)
    $verified = Checked-Path $relative
    if (Test-Path -LiteralPath $verified) {
        Remove-Item -LiteralPath $verified -Recurse -Force
        $audit.Add([pscustomobject]@{action='remove_generated_cache'; source=$relative; destination=''; sha256=''})
    }
}
$audit | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Checked-Path 'output/cleanup_manifest.json') -Encoding UTF8
Write-Output "Completed $($audit.Count) cleanup actions. Audit: output/cleanup_manifest.json"
