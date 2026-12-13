@echo off
setlocal
cd /d "%~dp0.." || exit /b 1
set "KEY=C:\QNXWorkspace\moirai_vm_key"
if not exist "%KEY%" (echo Dedicated SSH key missing. & exit /b 1)
where py >nul 2>&1
if not errorlevel 1 (
    py -3 tools\serve.py --qnx-key "%KEY%"
    exit /b
)
python tools\serve.py --qnx-key "%KEY%"
exit /b %errorlevel%
