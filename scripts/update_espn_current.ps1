param(
    [int[]]$Years = @(1993..2026),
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

& $PythonExe -m src.espn_ufc --years $Years
if ($LASTEXITCODE -ne 0) {
    throw "ESPN update failed."
}

& $PythonExe -m src.export_site_data
if ($LASTEXITCODE -ne 0) {
    throw "Site export failed."
}
