# Example: Running the AutoTest Generator
# This PowerShell script demonstrates how to use the system

Write-Host "=== AutoTest Backend - Example Usage ===" -ForegroundColor Cyan
Write-Host ""

# Check if virtual environment is activated
if (-not $env:VIRTUAL_ENV) {
    Write-Host "⚠️  Virtual environment not activated!" -ForegroundColor Yellow
    Write-Host "Run: .\venv\Scripts\Activate.ps1" -ForegroundColor Yellow
    Write-Host ""
}

# Check if .env file exists
if (-not (Test-Path ".env")) {
    Write-Host "⚠️  .env file not found!" -ForegroundColor Yellow
    Write-Host "Run: Copy-Item .env.example .env" -ForegroundColor Yellow
    Write-Host "Then edit .env with your GCP credentials" -ForegroundColor Yellow
    Write-Host ""
}

Write-Host "Choose an example to run:" -ForegroundColor Green
Write-Host ""
Write-Host "1. Generate from BPMN before only (baseline testing)"
Write-Host "2. Generate with BPMN before/after comparison (change impact)"
Write-Host "3. Exit"
Write-Host ""

$choice = Read-Host "Enter choice (1-3)"

switch ($choice) {
    "1" {
        Write-Host ""
        Write-Host "Running Example 1: Baseline Test Generation" -ForegroundColor Cyan
        Write-Host ""
        
        python -m src.main `
            --bpmn-before examples/bpmn_before.xml `
            --schema examples/schema.json `
            --event examples/event.json `
            --prompt "Generate comprehensive test scenarios for the loan application process. Focus on validation rules, conditional logic, and form submission flows. Include happy path, negative cases, and edge cases." `
            --output baseline_analysis.json
    }
    "2" {
        Write-Host ""
        Write-Host "Running Example 2: Change Impact Analysis" -ForegroundColor Cyan
        Write-Host ""
        
        python -m src.main `
            --bpmn-before examples/bpmn_before.xml `
            --bpmn-after examples/bpmn_after.xml `
            --schema examples/schema.json `
            --event examples/event.json `
            --prompt "Analyze all changes between BPMN versions. Generate test scenarios for new tasks (Identity Verification, Credit Check, Manager Approval, Compliance Check). Focus on the new parallel approval gateway and its impact on the process flow. Provide comprehensive impact analysis with risk assessment." `
            --output change_impact_analysis.json
    }
    "3" {
        Write-Host "Exiting..." -ForegroundColor Gray
        exit 0
    }
    default {
        Write-Host "Invalid choice!" -ForegroundColor Red
        exit 1
    }
}

Write-Host ""
Write-Host "=== Execution Complete ===" -ForegroundColor Cyan
Write-Host ""
Write-Host "Check the output/ directory for results:" -ForegroundColor Green
Write-Host "  - JSON file with test scenarios and impact analysis"
Write-Host "  - Markdown report for human reading"
Write-Host ""
Write-Host "Logs saved to: autotest_generator.log" -ForegroundColor Gray
