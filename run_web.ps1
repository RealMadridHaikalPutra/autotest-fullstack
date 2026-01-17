# Run Web UI Script
# Usage: .\run_web.ps1

Write-Host "==================================" -ForegroundColor Cyan
Write-Host "  AutoTest Generator - Web UI    " -ForegroundColor Cyan
Write-Host "==================================" -ForegroundColor Cyan
Write-Host ""

# Check if Python is installed
Write-Host "[1/5] Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Python not found. Please install Python 3.9 or higher." -ForegroundColor Red
    exit 1
}

# Check if virtual environment exists
Write-Host ""
Write-Host "[2/5] Checking virtual environment..." -ForegroundColor Yellow
if (Test-Path "venv\Scripts\activate.ps1") {
    Write-Host "✓ Virtual environment found" -ForegroundColor Green
    Write-Host "  Activating virtual environment..." -ForegroundColor Cyan
    & "venv\Scripts\activate.ps1"
} else {
    Write-Host "! Virtual environment not found. Creating..." -ForegroundColor Yellow
    python -m venv venv
    & "venv\Scripts\activate.ps1"
    Write-Host "✓ Virtual environment created and activated" -ForegroundColor Green
}

# Install/upgrade dependencies
Write-Host ""
Write-Host "[3/5] Installing dependencies..." -ForegroundColor Yellow
pip install -q -r requirements.txt
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Dependencies installed" -ForegroundColor Green
} else {
    Write-Host "✗ Failed to install dependencies" -ForegroundColor Red
    exit 1
}

# Check .env file
Write-Host ""
Write-Host "[4/5] Checking configuration..." -ForegroundColor Yellow
if (Test-Path ".env") {
    Write-Host "✓ .env file found" -ForegroundColor Green
} else {
    Write-Host "! .env file not found" -ForegroundColor Yellow
    Write-Host "  Creating .env from template..." -ForegroundColor Cyan
    
    $envContent = @"
# Google Cloud Configuration
GCP_PROJECT_ID=your-project-id
GCP_LOCATION=us-central1
GCP_CREDENTIALS_PATH=path/to/credentials.json

# AI Model Configuration
GEMINI_MODEL=gemini-1.5-pro
TEMPERATURE=0.7
MAX_TOKENS=8000
TOP_K=40
TOP_P=0.95

# Flask Configuration
FLASK_ENV=development
SECRET_KEY=your-secret-key-change-this
MAX_CONTENT_LENGTH=10485760
"@
    
    $envContent | Out-File -FilePath ".env" -Encoding UTF8
    Write-Host "✓ .env file created. Please edit it with your credentials." -ForegroundColor Green
    Write-Host ""
    Write-Host "  Edit the .env file with your actual values before continuing." -ForegroundColor Yellow
    $continue = Read-Host "  Continue anyway? (y/n)"
    if ($continue -ne "y") {
        Write-Host "Exiting. Please configure .env and run again." -ForegroundColor Yellow
        exit 0
    }
}

# Check uploads directory
Write-Host ""
Write-Host "[5/5] Checking uploads directory..." -ForegroundColor Yellow
if (-not (Test-Path "uploads")) {
    New-Item -ItemType Directory -Path "uploads" | Out-Null
    Write-Host "✓ Uploads directory created" -ForegroundColor Green
} else {
    Write-Host "✓ Uploads directory exists" -ForegroundColor Green
}

# Start Flask app
Write-Host ""
Write-Host "==================================" -ForegroundColor Cyan
Write-Host "  Starting Flask Web Server...   " -ForegroundColor Cyan
Write-Host "==================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Web UI will be available at:" -ForegroundColor Green
Write-Host "  http://localhost:5000" -ForegroundColor White -BackgroundColor Blue
Write-Host ""
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host ""

# Set Flask environment variables
$env:FLASK_APP = "app.py"
$env:FLASK_ENV = "development"

# Run Flask
try {
    python app.py
} catch {
    Write-Host ""
    Write-Host "Server stopped." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Thank you for using AutoTest Generator!" -ForegroundColor Cyan
