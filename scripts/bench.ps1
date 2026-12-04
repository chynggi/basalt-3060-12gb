param(
    [Parameter(Mandatory = $true)][string]$Model,
    [int]$Gpu = 0,
    [string]$Types = "conv,struct,prose",
    [string]$Prefill = "16384",
    [int]$Spec = 0,
    [string]$Kv = "int8",
    [int]$RamReserveMiB = 512,
    [string]$Logs = ""
)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

$bench = Join-Path $root "bin\basalt-bench.exe"
if (-not (Test-Path $bench)) { throw "bin\basalt-bench.exe not found; run scripts\build-windows.ps1 first" }
if (-not (Test-Path $Model)) { throw "model pack not found: $Model" }
if (-not $Logs) { $Logs = Join-Path $root "benchlogs" }

$args = @(
    "--model", $Model,
    "--gpu", $Gpu,
    "-t", $Types,
    "-p", $Prefill,
    "--spec", $Spec,
    "--kv", $Kv,
    "--ram-reserve-mib", $RamReserveMiB,
    "-o", "md",
    "--logs", $Logs
)

Write-Host "bench: $bench $($args -join ' ')"
& $bench @args
exit $LASTEXITCODE
