@echo off
setlocal
cd /d "%~dp0"
set "PY="
if exist "..\..\python_embeded\python.exe" set "PY=..\..\python_embeded\python.exe"
if exist "..\..\..\python_embeded\python.exe" set "PY=..\..\..\python_embeded\python.exe"
if "%PY%"=="" set "PY=python"
echo [Zonos2 TTS] Installing native backend...
"%PY%" install.py --backend native
pause
