@echo off
setlocal EnableExtensions
chcp 65001 >nul
cd /d "%~dp0"

if not exist "app\main.py" (
  echo ERROR: Project folder is not correct.
  echo Open the folder that contains start.bat, app, and requirements.txt.
  pause
  exit /b 1
)

set "PY="
if exist ".venv\Scripts\python.exe" set "PY=%CD%\.venv\Scripts\python.exe"

if not defined PY (
  where py >nul 2>nul
  if not errorlevel 1 (
    py -3 -c "import sys" >nul 2>nul
    if not errorlevel 1 (
      py -3 -m venv .venv
      if errorlevel 1 goto :python_error
      set "PY=%CD%\.venv\Scripts\python.exe"
    )
  )
)

if not defined PY (
  where python >nul 2>nul
  if not errorlevel 1 (
    python -c "import sys" >nul 2>nul
    if not errorlevel 1 (
      python -m venv .venv
      if errorlevel 1 goto :python_error
      set "PY=%CD%\.venv\Scripts\python.exe"
    )
  )
)

if not defined PY goto :no_python

echo.
echo [1/2] Installing required packages...
"%PY%" -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 goto :install_error

echo.
echo [2/2] Starting Taskly...
echo.
echo Open this address in your browser: http://127.0.0.1:8000/
echo API documentation: http://127.0.0.1:8000/docs
echo To stop the server press CTRL+C.
echo.
"%PY%" -m uvicorn app.main:app --host 127.0.0.1 --port 8000
if errorlevel 1 goto :run_error
goto :end

:no_python
echo ERROR: Python 3.11 or newer was not found.
echo Install Python from https://www.python.org/downloads/ and enable Add Python to PATH.
pause
exit /b 1

:python_error
echo ERROR: Could not create the virtual environment.
echo Check your Python installation and permissions.
pause
exit /b 1

:install_error
echo ERROR: Package installation failed.
echo Check your internet connection and try again.
pause
exit /b 1

:run_error
echo ERROR: The server stopped with an error. Read the message above.
pause
exit /b 1

:end
pause
