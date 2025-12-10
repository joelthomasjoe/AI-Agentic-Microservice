# Quick Start Script for Windows
# This script helps you get started with the Ollama Agentic Microservice

Write-Host "=== Ollama Agentic Microservice - Quick Start ===" -ForegroundColor Cyan
Write-Host ""

# Check if Ollama is installed
$ollamaInstalled = Get-Command ollama -ErrorAction SilentlyContinue

if (-not $ollamaInstalled) {
    Write-Host "Ollama is not installed." -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Please install Ollama first:" -ForegroundColor Yellow
    Write-Host "1. Download from: https://ollama.com/download/windows" -ForegroundColor White
    Write-Host "2. Or run: winget install Ollama.Ollama" -ForegroundColor White
    Write-Host ""
    Write-Host "After installing Ollama, run this script again." -ForegroundColor Yellow
    exit 1
}

Write-Host "✓ Ollama is installed" -ForegroundColor Green

# Check if Python is installed
$pythonInstalled = Get-Command python -ErrorAction SilentlyContinue
if (-not $pythonInstalled) {
    Write-Host "Python is not installed. Please install Python 3.11+ first." -ForegroundColor Red
    exit 1
}

Write-Host "✓ Python is installed" -ForegroundColor Green

# Check if model is pulled
Write-Host ""
Write-Host "Checking if llama3.2:3b-instruct model is available..." -ForegroundColor Cyan
$modelCheck = ollama list 2>&1 | Select-String "llama3.2"

if (-not $modelCheck) {
    Write-Host "Model not found. Pulling llama3.2:3b-instruct..." -ForegroundColor Yellow
    Write-Host "This may take a few minutes..." -ForegroundColor Yellow
    ollama pull llama3.2:3b-instruct
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Failed to pull model. Please check your internet connection." -ForegroundColor Red
        exit 1
    }
    Write-Host "✓ Model pulled successfully" -ForegroundColor Green
} else {
    Write-Host "✓ Model is available" -ForegroundColor Green
}

# Install Python dependencies
Write-Host ""
Write-Host "Installing Python dependencies..." -ForegroundColor Cyan
pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    Write-Host "Failed to install dependencies." -ForegroundColor Red
    exit 1
}
Write-Host "✓ Dependencies installed" -ForegroundColor Green

# Check if Ollama is running
Write-Host ""
Write-Host "Checking if Ollama service is running..." -ForegroundColor Cyan
try {
    $response = Invoke-WebRequest -Uri "http://localhost:11434/api/tags" -TimeoutSec 2 -ErrorAction Stop
    Write-Host "✓ Ollama service is running" -ForegroundColor Green
} catch {
    Write-Host "Ollama service is not running." -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Please start Ollama in a separate terminal:" -ForegroundColor Yellow
    Write-Host "  ollama serve" -ForegroundColor White
    Write-Host ""
    Write-Host "Then run this command to start the FastAPI service:" -ForegroundColor Yellow
    Write-Host "  uvicorn app:app --host 0.0.0.0 --port 8000 --reload" -ForegroundColor White
    exit 0
}

# Start the service
Write-Host ""
Write-Host "Starting FastAPI service..." -ForegroundColor Cyan
Write-Host "Service will be available at: http://localhost:8000" -ForegroundColor Green
Write-Host "Press Ctrl+C to stop the service" -ForegroundColor Yellow
Write-Host ""

uvicorn app:app --host 0.0.0.0 --port 8000 --reload


