param(
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$EvoArgs
)

$ErrorActionPreference = "Stop"
$venvPython = Join-Path (Get-Location) ".venv\Scripts\python.exe"

if (-not (Test-Path $venvPython)) {
    throw "Project is not installed. Run .\scripts\setup-windows.ps1 first."
}

if (-not $EvoArgs -or $EvoArgs.Count -eq 0) {
    $EvoArgs = @("gui")
}

& $venvPython -m evo_unlink.cli @EvoArgs
exit $LASTEXITCODE
