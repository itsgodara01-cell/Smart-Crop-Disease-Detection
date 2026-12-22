Set-Location -Path "$PSScriptRoot\AI_Crop_Doctor"
Write-Host "Starting AI Crop Doctor at http://127.0.0.1:5000 ..." -ForegroundColor Green
& ".\.venv\Scripts\python.exe" app.py
