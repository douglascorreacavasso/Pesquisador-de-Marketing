@echo off
cd /d "%~dp0"
py -3 -m app.central_v22
if errorlevel 1 pause
