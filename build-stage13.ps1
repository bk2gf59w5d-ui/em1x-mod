param(
    [string]$Stock,
    [string]$Output = "out\E1349999.BIN"
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if ($Stock) {
    python scripts\make_stage13.py $Stock $Output
} else {
    python scripts\make_stage13.py --download $Output
}

if ($LASTEXITCODE -ne 0) {
    throw "Stage13 generation failed with exit code $LASTEXITCODE"
}

Write-Host ""
Write-Host "Generated: $PSScriptRoot\$Output"
Write-Host "Put it in DCOLYMP as E1349999.BIN after verifying the SHA-256."
