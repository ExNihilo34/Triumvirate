@echo off
REM ============================================================
REM  Triumvirate - one-time setup (safe to run again)
REM ============================================================
cd /d "%~dp0"
where python >nul 2>nul || (echo Python was not found. Install Python 3.11 or newer from https://www.python.org/downloads/ and tick "Add python.exe to PATH" on the first screen. & pause & exit /b 1)
python -c "import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)" || (echo Triumvirate needs Python 3.11 or newer. Please install a newer Python. & pause & exit /b 1)
if not exist .venv\Scripts\python.exe (
  echo Creating a private Python environment in .venv ...
  python -m venv .venv || (echo Could not create the environment. & pause & exit /b 1)
)
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip >nul
echo Installing Triumvirate's packages ...
python -m pip install -r requirements.txt || (echo Package installation failed - check your internet connection. & pause & exit /b 1)
if exist .env.parked if not exist .env ren .env.parked .env
echo.
echo Running Triumvirate's own tests - offline, no cost. This takes one to three minutes ...
if exist .env ren .env .env.parked
python -m pytest tests -p no:cacheprovider
if errorlevel 1 (
  if exist .env.parked ren .env.parked .env
  echo.
  echo *** TRIUMVIRATE'S OWN TESTS FAILED ON THIS PC. ***
  echo Do not start a paid build yet. Show this window to your AI assistant.
  set TESTS_OK=0
) else (
  if exist .env.parked ren .env.parked .env
  echo.
  echo All of Triumvirate's own tests passed on this PC.
  set TESTS_OK=1
)
if not exist .env (copy .env.example .env >nul & echo Created .env - open it in Notepad and paste your three API keys.)
echo.
python -m triumvirate doctor
echo.
if "%TESTS_OK%"=="1" (echo Setup finished. Next: put your keys in .env, then double-click check_setup.bat.) else (echo Setup finished WITH TEST FAILURES - see above.)
pause
