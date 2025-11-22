@echo off
echo ========================================
echo Setting up Digital Axis Full-Stack Project
echo ========================================
echo.

echo Installing Main Backend dependencies...
cd backend
call npm install
if errorlevel 1 (
    echo ERROR: Failed to install main backend dependencies
    pause
    exit /b 1
)
cd ..

echo.
echo Installing Model Service dependencies...
cd model_service
call pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install model service dependencies
    pause
    exit /b 1
)
cd ..

echo.
echo Installing Main Frontend dependencies...
cd Digital_Axis_AI_Attack_Detector_Website
call npm install
if errorlevel 1 (
    echo ERROR: Failed to install main frontend dependencies
    pause
    exit /b 1
)
cd ..

echo.
echo Installing Client Site Backend dependencies...
cd client_site\backend
call npm install
if errorlevel 1 (
    echo ERROR: Failed to install client backend dependencies
    pause
    exit /b 1
)
cd ..\..

echo.
echo Installing Client Site Frontend dependencies...
cd client_site\frontend
call npm install
if errorlevel 1 (
    echo ERROR: Failed to install client frontend dependencies
    pause
    exit /b 1
)
cd ..\..

echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Create databases: digitalaxis_db and client_site_db
echo 2. Create .env files in backend/ and client_site/backend/
echo 3. Run setup-full-schema in backend/
echo 4. Run start-all.bat to start all services
echo.
pause



