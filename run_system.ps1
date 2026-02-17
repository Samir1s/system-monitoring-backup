$currentDir = Get-Location

# 1. Start API (Backend)
Start-Process "cmd.exe" -ArgumentList "/k cd /d $currentDir && call venv\Scripts\activate && uvicorn src.api.main:app --reload" -WindowStyle Normal

# 2. Start Dashboard (Frontend)
Start-Process "cmd.exe" -ArgumentList "/k cd /d $currentDir\src\dashboard && npm run dev" -WindowStyle Normal

# 3. Start Data Stream (Traffic Replay)
Write-Host "Waiting 10s for API to start..."
Start-Sleep -Seconds 10
Start-Process "cmd.exe" -ArgumentList "/k cd /d $currentDir && call venv\Scripts\activate && python src\ingestion\stream_producer.py" -WindowStyle Normal

Write-Host "✅ System Launched!"
Write-Host "📊 Dashboard: http://localhost:3000"
Write-Host "🧠 API: http://localhost:8000"
