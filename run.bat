@echo off
title GlobalHire Server
cd /d "%~dp0"

REM Stop any old GlobalHire server still holding port 5000
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":5000" ^| findstr "LISTENING"') do (
  taskkill /F /PID %%a >nul 2>&1
)

echo.
echo  Starting GlobalHire...
echo  Browser will open at http://127.0.0.1:5000/
echo  Press Ctrl+C to stop the server.
echo.
python app.py
pause
