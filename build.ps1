param(
    [ValidateSet("video", "video_fcs")]
    [string]$Mode = "video_fcs"
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$fw = "OLY_E_134_2400_0000_0000.BIN"
if (-not (Test-Path $fw)) {
    Write-Host "Downloading official E-M1X v2.4 firmware..."
    python scripts/download_fw.py E134
}

New-Item -ItemType Directory -Path out -Force | Out-Null
python scripts/make_patched_fw.py $fw "out/E1349999.BIN" $Mode

if ($Mode -eq "video_fcs") {
    python scripts/verify_bin.py "out/E1349999.BIN" --fcs
} else {
    python scripts/verify_bin.py "out/E1349999.BIN"
}

Write-Host ""
Write-Host "Output: $PSScriptRoot\out\E1349999.BIN"
Write-Host "Copy it into DCOLYMP on a FAT32 SD card, then hold OK while powering on."
