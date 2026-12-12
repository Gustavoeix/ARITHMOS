$ErrorActionPreference = "Stop"
Push-Location (Join-Path $PSScriptRoot "..")
try {
    py -3.12 -m venv .venv
    if ($LASTEXITCODE) { throw "Python 3.12 required" }
    $python = ".\.venv\Scripts\python.exe"
    & $python -m pip install -r requirements.lock
    if ($LASTEXITCODE) { throw "Dependency installation failed" }
    & $python -m pip install --no-build-isolation .
    if ($LASTEXITCODE) { throw "Package installation failed" }
    & $python scripts/doctor.py
    if ($LASTEXITCODE) { throw "Diagnostics failed" }
} finally { Pop-Location }
