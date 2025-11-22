@echo off
REM Add Node.js to PATH for this session
set "PATH=%PATH%;C:\Program Files\nodejs"

echo ========================================
echo Starting Digital Axis Full-Stack Project
echo ========================================
echo.

echo Starting Main Backend (Port 5000)...
start "Main Backend" cmd /k "cd /d %~dp0backend && set PATH=%PATH%;C:\Program Files\nodejs && npm run dev"

timeout /t 3 /nobreak >nul

echo Starting Model Service (Port 8000)...
start "Model Service" cmd /k "cd /d %~dp0model_service && uvicorn app:app --reload --port 8000"

timeout /t 3 /nobreak >nul

echo Starting Main Frontend (Port 3000)...
start "Main Frontend" cmd /k "cd /d %~dp0Digital_Axis_AI_Attack_Detector_Website && set PATH=%PATH%;C:\Program Files\nodejs && npm start"

timeout /t 3 /nobreak >nul

echo Starting Client Site Backend (Port 4000)...
start "Client Backend" cmd /k "cd /d %~dp0client_site\backend && set PATH=%PATH%;C:\Program Files\nodejs && npm run dev"

timeout /t 3 /nobreak >nul

echo Starting Client Site Frontend (Port 5174)...
start "Client Frontend" cmd /k "cd /d %~dp0client_site\frontend && set PATH=%PATH%;C:\Program Files\nodejs && npm run dev"

echo.
echo ========================================
echo All services are starting in separate windows
echo ========================================
echo.
echo Main Frontend: http://localhost:3000
echo Client Frontend: http://localhost:5174
echo Main Backend: http://localhost:5000
echo Client Backend: http://localhost:4000
echo Model Service: http://localhost:8000
echo.
pause



