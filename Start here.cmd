@echo off
title Loaded Hotel
cd /d "%~dp0" || exit /b 1
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "start\begin.ps1"
if errorlevel 1 pause
