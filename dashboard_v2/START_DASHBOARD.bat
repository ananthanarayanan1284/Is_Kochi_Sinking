@echo off
rem Kochi Ground Watch: starts the local server and opens the dashboard in the browser.
rem Keep this window open while presenting. Close it (or press Ctrl+C) to stop.
cd /d "%~dp0"
title Kochi Ground Watch server
where python >nul 2>nul
if errorlevel 1 (
  echo Python was not found. Install Python 3 from python.org and tick "Add python.exe to PATH".
  pause
  exit /b 1
)
python server.py
pause
