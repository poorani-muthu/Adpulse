@echo off
cd /d "%~dp0"
set "PYTHONUTF8=1"
set "PY=python"
py -3 -V >nul 2>&1 && set "PY=py -3"
py -3.11 -V >nul 2>&1 && set "PY=py -3.11"
%PY% analytics\run.py || goto fail
start "" "%CD%\docs\index.html"
pause
exit /b 0
:fail
echo Close Power BI and Excel, extract the complete ZIP and check Python 3.11 or later.
pause
exit /b 1
