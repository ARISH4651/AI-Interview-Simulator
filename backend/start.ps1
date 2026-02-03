# AI Interview Backend Startup Script (PowerShell)

$ErrorActionPreference = "Stop"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "AI Interview Backend" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Change to script directory
Set-Location $PSScriptRoot

# Check if venv exists
if (-not (Test-Path "venv\Scripts\Activate.ps1")) {
    Write-Host "[ERROR] Virtual environment not found!" -ForegroundColor Red
    Write-Host "Please run: python -m venv venv"
    Write-Host "Then run: .\venv\Scripts\Activate.ps1"
    Write-Host "Then run: pip install -r requirements.txt"
    pause
    exit 1
}

# Activate venv
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& ".\venv\Scripts\Activate.ps1"

# Verify correct Python
$pythonPath = (Get-Command python).Source
Write-Host "Using Python: $pythonPath" -ForegroundColor Green

if ($pythonPath -notlike "*AI Interview*") {
    Write-Host "[WARNING] Wrong Python interpreter detected!" -ForegroundColor Red
    Write-Host "Please close this terminal and open a new one, then run this script again."
    pause
    exit 1
}

# Check if packages are installed
Write-Host "Checking dependencies..." -ForegroundColor Yellow
$fastApiInstalled = & python -c "import fastapi" 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "[WARNING] Dependencies not installed!" -ForegroundColor Yellow
    Write-Host "Installing requirements..." -ForegroundColor Yellow
    & python -m pip install -r requirements.txt
}

Write-Host ""
Write-Host "Starting development server..." -ForegroundColor Green
Write-Host "Server will be available at: http://127.0.0.1:8000" -ForegroundColor Cyan
Write-Host "API Documentation: http://127.0.0.1:8000/docs" -ForegroundColor Cyan
Write-Host ""
Write-Host "Press CTRL+C to stop the server" -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

& python -m uvicorn app.main:app --reload --port 8000
