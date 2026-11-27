@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 goto use_python
py -3 launch.py %1
goto finished
:use_python
where python >nul 2>nul
if errorlevel 1 goto missing
python launch.py %1
goto finished
:missing
echo Nine Realms requires Python 3.10 or later on your PATH.
pause
exit /b 1
:finished
if errorlevel 1 pause
