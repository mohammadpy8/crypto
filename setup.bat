@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" goto install
py -3.12 -V >nul 2>&1
if not errorlevel 1 (
  py -3.12 -m venv .venv
  goto install
)
python -c "import sys; assert sys.version_info[:2]==(3,12)" >nul 2>&1
if errorlevel 1 (
  echo Install Python 3.12 x64 and enable Add Python to PATH.
  goto fail
)
python -m venv .venv
:install
if not exist ".venv\Scripts\python.exe" goto fail
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto fail
.venv\Scripts\python.exe -m pip check
if errorlevel 1 goto fail
echo Setup complete. Start run.bat
exit /b 0
:fail
echo Setup failed. Check Python 3.12, internet access and the error above.
pause
exit /b 1
