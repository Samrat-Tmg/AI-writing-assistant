@echo off
rem Start the AI Writing Assistant on Windows.
rem   run.bat                      open the menu
rem   run.bat doctor [--offline]   check the setup
rem Creates a private virtual environment (.venv) on first run and installs requirements.
setlocal
cd /d "%~dp0"
chcp 65001 >nul 2>nul
set PYTHONUTF8=1

set "PY="
where py >nul 2>nul
if not errorlevel 1 set "PY=py -3"
if not defined PY (
    where python >nul 2>nul
    if not errorlevel 1 set "PY=python"
)
if not defined PY goto nopython
%PY% -c "import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)" >nul 2>nul
if errorlevel 1 goto nopython

where ollama >nul 2>nul
if errorlevel 1 echo Note: Ollama was not found. Install it from https://ollama.com ^(or: winget install Ollama.Ollama^), then run: ollama pull mistral

if exist ".venv\Scripts\python.exe" goto havevenv
echo Creating virtual environment in .venv ...
%PY% -m venv .venv
if errorlevel 1 goto novenv

:havevenv
".venv\Scripts\python.exe" -m pip install -q --disable-pip-version-check -r requirements.txt
if errorlevel 1 echo Warning: could not install requirements ^(offline?^). Continuing with what is already installed.

if /i "%~1"=="doctor" goto doctor
".venv\Scripts\python.exe" launch.py %*
goto done

:doctor
shift
".venv\Scripts\python.exe" doctor.py %1 %2 %3
goto done

:nopython
echo Python 3.9 or newer was not found.
echo Install it from https://www.python.org/downloads/ (tick "Add python.exe to PATH") and run this again.
set "EXITCODE=1"
goto failed

:novenv
echo Could not create a virtual environment.
set "EXITCODE=1"
goto failed

:failed
if not defined CI pause
exit /b %EXITCODE%

:done
set "EXITCODE=%ERRORLEVEL%"
exit /b %EXITCODE%
