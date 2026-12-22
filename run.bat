@echo off
cd /d "%~dp0AI_Crop_Doctor"
echo Starting AI Crop Doctor at http://127.0.0.1:5000 ...
.venv\Scripts\python.exe app.py
pause
