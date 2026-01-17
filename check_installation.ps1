# Installation Check Script
# Run this to verify all dependencies are installed correctly

Write-Host "=== AutoTest Backend - Installation Check ===" -ForegroundColor Cyan
Write-Host ""

$allGood = $true

# Check Python version
Write-Host "Checking Python version..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1
if ($pythonVersion -match "Python 3\.([9]|\d{2,})") {
    Write-Host "  ✓ $pythonVersion" -ForegroundColor Green
} else {
    Write-Host "  ✗ Python 3.9+ required. Found: $pythonVersion" -ForegroundColor Red
    $allGood = $false
}
Write-Host ""

# Check if virtual environment exists
Write-Host "Checking virtual environment..." -ForegroundColor Yellow
if (Test-Path "venv") {
    Write-Host "  ✓ Virtual environment folder exists" -ForegroundColor Green
} else {
    Write-Host "  ✗ Virtual environment not found" -ForegroundColor Red
    Write-Host "    Run: python -m venv venv" -ForegroundColor Gray
    $allGood = $false
}
Write-Host ""

# Check if venv is activated
Write-Host "Checking if virtual environment is activated..." -ForegroundColor Yellow
if ($env:VIRTUAL_ENV) {
    Write-Host "  ✓ Virtual environment is activated" -ForegroundColor Green
    Write-Host "    Path: $env:VIRTUAL_ENV" -ForegroundColor Gray
} else {
    Write-Host "  ⚠ Virtual environment not activated" -ForegroundColor Yellow
    Write-Host "    Run: .\venv\Scripts\Activate.ps1" -ForegroundColor Gray
}
Write-Host ""

# Check Python packages
Write-Host "Checking required Python packages..." -ForegroundColor Yellow

$packages = @(
    "google-cloud-aiplatform",
    "lxml",
    "pydantic",
    "python-dotenv"
)

foreach ($package in $packages) {
    $installed = pip show $package 2>&1
    if ($LASTEXITCODE -eq 0) {
        # Extract version
        $version = ($installed | Select-String "Version:").ToString().Split(":")[1].Trim()
        Write-Host "  ✓ $package ($version)" -ForegroundColor Green
    } else {
        Write-Host "  ✗ $package not installed" -ForegroundColor Red
        $allGood = $false
    }
}
Write-Host ""

# Check .env file
Write-Host "Checking configuration files..." -ForegroundColor Yellow
if (Test-Path ".env") {
    Write-Host "  ✓ .env file exists" -ForegroundColor Green
} else {
    Write-Host "  ⚠ .env file not found" -ForegroundColor Yellow
    Write-Host "    Run: Copy-Item .env.example .env" -ForegroundColor Gray
    Write-Host "    Then edit .env with your GCP credentials" -ForegroundColor Gray
}
Write-Host ""

# Check example files
Write-Host "Checking example files..." -ForegroundColor Yellow
$exampleFiles = @(
    "examples\bpmn_before.xml",
    "examples\bpmn_after.xml",
    "examples\schema.json",
    "examples\event.json"
)

foreach ($file in $exampleFiles) {
    if (Test-Path $file) {
        Write-Host "  ✓ $file" -ForegroundColor Green
    } else {
        Write-Host "  ✗ $file missing" -ForegroundColor Red
        $allGood = $false
    }
}
Write-Host ""

# Check src modules
Write-Host "Checking source modules..." -ForegroundColor Yellow
$modules = @(
    "src\__init__.py",
    "src\main.py",
    "src\config\settings.py",
    "src\parsers\bpmn_parser.py",
    "src\parsers\schema_parser.py",
    "src\parsers\event_parser.py",
    "src\analyzers\bpmn_diff_analyzer.py",
    "src\analyzers\impact_analyzer.py",
    "src\prompt\system_prompt.py",
    "src\prompt\prompt_builder.py",
    "src\ai\gemini_client.py",
    "src\generators\output_generator.py"
)

foreach ($module in $modules) {
    if (Test-Path $module) {
        Write-Host "  ✓ $module" -ForegroundColor Green
    } else {
        Write-Host "  ✗ $module missing" -ForegroundColor Red
        $allGood = $false
    }
}
Write-Host ""

# Check GOOGLE_APPLICATION_CREDENTIALS
Write-Host "Checking Google Cloud credentials..." -ForegroundColor Yellow
if ($env:GOOGLE_APPLICATION_CREDENTIALS) {
    if (Test-Path $env:GOOGLE_APPLICATION_CREDENTIALS) {
        Write-Host "  ✓ Service account key configured and exists" -ForegroundColor Green
        Write-Host "    Path: $env:GOOGLE_APPLICATION_CREDENTIALS" -ForegroundColor Gray
    } else {
        Write-Host "  ✗ Service account key path set but file not found" -ForegroundColor Red
        Write-Host "    Path: $env:GOOGLE_APPLICATION_CREDENTIALS" -ForegroundColor Gray
        $allGood = $false
    }
} else {
    Write-Host "  ⚠ GOOGLE_APPLICATION_CREDENTIALS not set" -ForegroundColor Yellow
    Write-Host "    Set with: `$env:GOOGLE_APPLICATION_CREDENTIALS='path\to\key.json'" -ForegroundColor Gray
}
Write-Host ""

# Summary
Write-Host "=" * 60 -ForegroundColor Cyan
if ($allGood) {
    Write-Host "✅ Installation Check: ALL CLEAR!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Next steps:" -ForegroundColor Cyan
    Write-Host "  1. Ensure virtual environment is activated" -ForegroundColor White
    Write-Host "  2. Configure .env file with GCP credentials" -ForegroundColor White
    Write-Host "  3. Set GOOGLE_APPLICATION_CREDENTIALS" -ForegroundColor White
    Write-Host "  4. Run: python validate_setup.py" -ForegroundColor White
    Write-Host "  5. Run: python run_example.ps1" -ForegroundColor White
} else {
    Write-Host "❌ Installation Check: ISSUES FOUND" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please fix the issues above before proceeding." -ForegroundColor Yellow
    Write-Host "See QUICKSTART.md for detailed setup instructions." -ForegroundColor Yellow
}
Write-Host "=" * 60 -ForegroundColor Cyan
Write-Host ""
