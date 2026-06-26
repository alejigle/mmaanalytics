param(
    [string]$HostAddress = "127.0.0.1",
    [int]$Port = 8000,
    [string]$PythonExe = "python"
)

$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $repoRoot

Write-Host "Starting MMA Analytics Custom API on http://$HostAddress`:$Port"
Write-Host "Docs: http://$HostAddress`:$Port/docs"

& $PythonExe -m uvicorn api.main:app --host $HostAddress --port $Port --reload
