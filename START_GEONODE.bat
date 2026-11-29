@echo off
rem Double-click to reopen the Kochi GeoNode: starts Docker and GeoNode, then opens the main map.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0start_geonode.ps1"
pause
