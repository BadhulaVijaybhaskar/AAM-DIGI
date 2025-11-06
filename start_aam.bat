@echo off
echo Starting AAM System Demo
echo ========================

echo.
echo Starting AAM services...
start "AAM Demo" python demo_aam.py

echo.
echo Waiting for services to start...
timeout /t 3 /nobreak > nul

echo.
echo Opening AAM Dashboard...
start "" simple_ui.html

echo.
echo AAM System Started!
echo.
echo Access Points:
echo - Dashboard: simple_ui.html (opened automatically)
echo - Orchestrator: http://localhost:8001
echo - CRM Service: http://localhost:8002  
echo - Content Agent: http://localhost:8003
echo - Execution Engine: http://localhost:8004
echo - Marketplace: http://localhost:8005
echo - HITL UI: http://localhost:3000 (if running with Docker)
echo.
echo Press any key to stop services...
pause > nul

echo.
echo Stopping AAM services...
taskkill /f /im python.exe /fi "WINDOWTITLE eq AAM Demo*" > nul 2>&1
echo AAM System stopped.
pause