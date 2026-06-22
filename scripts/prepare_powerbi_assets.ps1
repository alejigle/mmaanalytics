param(
    [string]$Source = "sample",
    [switch]$UpdateEspn,
    [switch]$ExportSiteData,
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

Invoke-Step "Run ETL and build DuckDB warehouse" {
    & $PythonExe -m src.pipeline --source $Source
}

if ($UpdateEspn) {
    Invoke-Step "Update ESPN UFC feed" {
        & $PythonExe -m src.espn_ufc --years $EspnYears
    }
}

Invoke-Step "Build ML feature table" {
    & $PythonExe -m src.features
}

Invoke-Step "Run data quality checks" {
    & $PythonExe -m src.data_quality
}

if ($ExportSiteData) {
    Invoke-Step "Export React/static site data" {
        & $PythonExe -m src.export_site_data
    }
}

Invoke-Step "Build source coverage report" {
    & $PythonExe -m src.source_coverage
}

Write-Host ""
Write-Host "Power BI assets are ready." -ForegroundColor Green
Write-Host "Open Power BI Desktop and load CSVs from data\processed using powerbi\power_query_m\load_processed_csvs.pq."
