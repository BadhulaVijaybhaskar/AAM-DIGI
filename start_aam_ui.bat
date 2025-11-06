@echo off
echo Starting AAM System with UI
echo ==========================

echo.
echo [1/3] Starting AAM Backend Services...
start "AAM Services" python demo_aam.py

echo.
echo [2/3] Waiting for services to initialize...
timeout /t 5 /nobreak > nul

echo.
echo [3/3] Starting AAM UI...
cd ui
start "AAM UI" cmd /k "npm run dev"

echo.
echo AAM System Started Successfully!
echo.
echo Access Points:
echo - AAM Dashboard: http://localhost:3001
echo - Orchestrator: http://localhost:8001
echo - CRM Service: http://localhost:8002
echo - Content Agent: http://localhost:8003
echo - Execution Engine: http://localhost:8004
echo - Marketplace: http://localhost:8005
echo.
echo Opening AAM Dashboard...
timeout /t 3 /nobreak > nul
start "" http://localhost:3001

echo.
echo Press any key to stop all services...
pause > nul

echo.
echo Stopping AAM services...
taskkill /f /im node.exe > nul 2>&1
taskkill /f /im python.exe > nul 2>&1
echo AAM System stopped.
pause