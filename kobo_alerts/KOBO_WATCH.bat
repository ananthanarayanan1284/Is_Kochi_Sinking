@echo off
title Kochi Kobo alerts - close this window to stop
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0kobo_watch.ps1" %*
