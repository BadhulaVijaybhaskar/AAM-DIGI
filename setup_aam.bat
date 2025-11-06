@echo off
echo AAM System Setup
echo =================

echo.
echo Installing AAM UI dependencies...
cd ui
call npm install

echo.
echo Setup complete!
echo.
echo To start AAM system, run: start_aam_ui.bat
echo.
pause