Write-Host "🚀 Initializing Adaptive Cyber Defense System..." -ForegroundColor Cyan
Write-Host "   > Target: Single Terminal Deployment"
Write-Host "   > GPU: Checking..."

# Activate venv and run python launcher
# Use direct path to python in venv to avoid activation issues
& "venv\Scripts\python.exe" launcher.py
