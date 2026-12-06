param(
    [Parameter(Mandatory = $true)][string]$Gguf,
    [Parameter(Mandatory = $true)][string]$Out,
    [string]$MtpSource = "",
    [switch]$Vision,
    [int]$Workers = 8,
    [string]$Venv = ""
)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

if (-not $Venv) { $Venv = Join-Path $root ".venv" }
$py = Join-Path $Venv "Scripts\python.exe"
if (-not (Test-Path $py)) {
    Write-Host "creating venv at $Venv"
    $made = $false
    foreach ($v in @("3.12", "3.11", "3.10")) {
        py -$v -m venv $Venv 2>$null
        if ($LASTEXITCODE -eq 0) { $made = $true; Write-Host "venv: Python $v"; break }
    }
    if (-not $made) {
        python -m venv $Venv 2>$null
        if ($LASTEXITCODE -eq 0) { $made = $true; Write-Host "venv: python from PATH" }
    }
    if (-not $made) { throw "could not create venv; install Python 3.10+ (the py launcher or python on PATH)" }
    & (Join-Path $Venv "Scripts\pip.exe") install -U pip
    & (Join-Path $Venv "Scripts\pip.exe") install -r requirements.txt
}

if (-not (Test-Path $Gguf)) { throw "GGUF not found: $Gguf" }
New-Item -ItemType Directory -Force (Split-Path -Parent $Out) | Out-Null

$args = @(
    "tools\convert\convert.py",
    "--gguf", $Gguf,
    "--out", $Out,
    "--compat-bf16",
    "--force",
    "--workers", $Workers
)
if (-not $Vision) { $args += "--no-vision" }
if (-not $MtpSource) { $args += "--no-draft" } else { $args += @("--mtp-source", $MtpSource) }

Write-Host "convert: $py $($args -join ' ')"
& $py @args
if ($LASTEXITCODE -ne 0) { throw "convert failed (exit $LASTEXITCODE)" }

Get-Item $Out | Select-Object FullName, @{n = "GiB"; e = { [math]::Round($_.Length / 1GB, 2) } } | Format-List
