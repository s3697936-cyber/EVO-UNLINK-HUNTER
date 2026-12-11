$ErrorActionPreference = "Stop"

Write-Host "EVØ UNLINK HUNTER - Windows setup" -ForegroundColor Cyan

$pythonLauncher = Get-Command py -ErrorAction SilentlyContinue
$pythonCommand = Get-Command python -ErrorAction SilentlyContinue

if ($pythonLauncher) {
    & py -3.11 --version 2>$null
    if ($LASTEXITCODE -eq 0) {
        & py -3.11 -m venv .venv
    } else {
        & py -3 -c "import sys; raise SystemExit(0 if sys.version_info >= (3,11) else 1)"
        if ($LASTEXITCODE -ne 0) {
            throw "Python 3.11 or newer is required. Install a supported Python version and rerun this script."
        }
        & py -3 -m venv .venv
    }
} elseif ($pythonCommand) {
    & python -c "import sys; raise SystemExit(0 if sys.version_info >= (3,11) else 1)"
    if ($LASTEXITCODE -ne 0) {
        throw "Python 3.11 or newer is required. Install Python from python.org, then rerun this script."
    }
    & python -m venv .venv
} else {
    throw "Python was not found. Install Python 3.11 or newer and enable Add Python to PATH."
}

$venvPython = Join-Path (Get-Location) ".venv\Scripts\python.exe"
if (-not (Test-Path $venvPython)) {
    throw "Virtual environment creation failed: $venvPython"
}

& $venvPython -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) { throw "pip upgrade failed." }

& $venvPython -m pip install -e ".[dev]"
if ($LASTEXITCODE -ne 0) { throw "EVØ UNLINK HUNTER installation failed." }

Write-Host ""
Write-Host "Setup complete. Run .\scripts\run-windows.ps1 doctor" -ForegroundColor Green
Write-Host "For the desktop UI, run .\scripts\run-windows.ps1 gui" -ForegroundColor Green
