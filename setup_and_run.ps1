<#
.SYNOPSIS
    Setup and launch script for KannadaFlix AI on Windows PowerShell.
.DESCRIPTION
    1. Creates a Python virtual environment (.venv) if missing.
    2. Activates .venv and installs dependencies from requirements.txt.
    3. Ensures .env exists (copies .env.example if missing).
    4. Builds the Kannada movie SQLite dataset if empty and TMDB_API_KEY is configured.
    5. Launches the Streamlit app.
#>

$ErrorActionPreference = "Stop"
Set-Location -Path $PSScriptRoot

Write-Host "=== KannadaFlix AI - Setup & Launch ===" -ForegroundColor Cyan

# Helper to find a real Python 3.10+ interpreter (skips Windows Store stub)
function Find-RealPython {
    $candidates = @()
    $cmdPython = Get-Command python -ErrorAction SilentlyContinue
    if ($cmdPython -and $cmdPython.Source -notlike "*WindowsApps*") {
        $candidates += $cmdPython.Source
    }
    $localPy = Get-ChildItem -Path "$env:LOCALAPPDATA\Programs\Python\Python3*\python.exe" -ErrorAction SilentlyContinue |
        Sort-Object FullName -Descending
    foreach ($p in $localPy) { $candidates += $p.FullName }

    foreach ($exe in $candidates) {
        try {
            $ver = & $exe -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')" 2>$null
            if ($ver) { return $exe }
        } catch {}
    }
    return $null
}

$PythonExe = Find-RealPython
if (-not $PythonExe) {
    Write-Host "Python 3.10+ was not found. Please install Python from https://www.python.org/downloads/ and check 'Add Python to PATH'." -ForegroundColor Red
    exit 1
}
Write-Host "Using Python: $PythonExe" -ForegroundColor Green

# 1. Create virtual environment if missing
if (-not (Test-Path ".venv\Scripts\python.exe")) {
    Write-Host "Creating virtual environment (.venv)..." -ForegroundColor Yellow
    & $PythonExe -m venv .venv
}

# 2. Activate virtual environment
$ActivateScript = Join-Path $PSScriptRoot ".venv\Scripts\Activate.ps1"
if (Test-Path $ActivateScript) {
    . $ActivateScript
}

# 3. Install dependencies
Write-Host "Installing dependencies from requirements.txt..." -ForegroundColor Yellow
& .\.venv\Scripts\python.exe -m pip install --upgrade pip --quiet
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt

# 4. Ensure .env file exists
if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "Created .env from .env.example. Add your TMDB_API_KEY in .env (or enter it in the app UI)." -ForegroundColor Yellow
}

# 5. Build dataset automatically if DB is empty and key looks configured
$envContent = Get-Content ".env" -Raw -ErrorAction SilentlyContinue
$hasRealKey = ($envContent -match "TMDB_API_KEY=(.+)") -and ($Matches[1].Trim() -ne "") -and ($Matches[1].Trim() -notlike "*your_tmdb*")

$movieCount = & .\.venv\Scripts\python.exe -c "from src import database; database.init_db(); print(database.get_movie_count())" 2>$null
if ([int]$movieCount -eq 0 -and $hasRealKey) {
    Write-Host "Local database is empty. Building Kannada movie dataset from TMDB..." -ForegroundColor Cyan
    & .\.venv\Scripts\python.exe -m src.data_builder
} elseif ([int]$movieCount -eq 0) {
    Write-Host "Database is empty and TMDB_API_KEY is not set yet. Launching app setup screen..." -ForegroundColor Yellow
} else {
    Write-Host "Found $movieCount Kannada movies cached in SQLite." -ForegroundColor Green
}

# 6. Launch Streamlit
Write-Host "Starting KannadaFlix AI..." -ForegroundColor Cyan
& .\.venv\Scripts\python.exe -m streamlit run app.py
