param(
    [string]$Source = "sample",
    [string]$FightsCsv = "",
    [string]$FightersCsv = "",
    [int]$LimitEvents = 0,
    [switch]$SkipLoad,
    [switch]$UpdateEspn,
    [int[]]$EspnYears = @(1993..2026),
    [string]$PythonExe = ""
)

$ErrorActionPreference = "Stop"

if (-not $PythonExe) {
    $pythonCommand = Get-Command python -ErrorAction SilentlyContinue
    if ($pythonCommand) {
        $PythonExe = $pythonCommand.Source
    }
    else {
        $pyCommand = Get-Command py -ErrorAction SilentlyContinue
        if ($pyCommand) {
            $PythonExe = $pyCommand.Source
        }
        else {
            throw "Python was not found. Pass -PythonExe with the full path to python.exe."
        }
    }
}

function Invoke-Step {
    param(
        [string]$Name,
        [scriptblock]$Command
    )

    Write-Host ""
    Write-Host "==> $Name" -ForegroundColor Cyan
    & $Command
    if ($LASTEXITCODE -ne 0) {
        throw "Step failed: $Name"
    }
}

$pipelineArgs = @("-m", "src.pipeline", "--source", $Source)
if ($FightsCsv) {
    $pipelineArgs += @("--fights-csv", $FightsCsv)
}
if ($FightersCsv) {
    $pipelineArgs += @("--fighters-csv", $FightersCsv)
}
if ($LimitEvents -gt 0) {
    $pipelineArgs += @("--limit-events", $LimitEvents)
}
if ($SkipLoad) {
    $pipelineArgs += "--skip-load"
}

Invoke-Step "Run ETL pipeline" { & $PythonExe @pipelineArgs }
if ($UpdateEspn) {
    Invoke-Step "Update ESPN UFC current feed" { & $PythonExe -m src.espn_ufc --years $EspnYears }
}
Invoke-Step "Build leakage-safe ML features" { & $PythonExe -m src.features }
Invoke-Step "Run data quality checks" { & $PythonExe -m src.data_quality }
Invoke-Step "Train ML baseline" { & $PythonExe -m src.ml_model }
Invoke-Step "Export site data" { & $PythonExe -m src.export_site_data }
Invoke-Step "Build source coverage report" { & $PythonExe -m src.source_coverage }

Write-Host ""
Write-Host "All project assets were regenerated." -ForegroundColor Green
