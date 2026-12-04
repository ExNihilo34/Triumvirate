@echo off
setlocal EnableDelayedExpansion
REM Continues a Triumvirate build that stopped and asked you (an escalation or interruption).
REM Double-click: it lists your runs and asks for the run id and an optional note.
REM Or type:  resume_run.bat <run id> [--note "your guidance"] [--cap 10]
REM A simulated (demo) run must be resumed as a simulation:
REM           python -m triumvirate --mock resume <run id>
REM If the run stopped on its budget, add --cap with a higher amount in USD.
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (echo Please run setup_triumvirate.bat first. & pause & exit /b 1)
call .venv\Scripts\activate.bat
if "%~1"=="" (
  python -m triumvirate status
  set "RUNID="
  set "NOTE="
  set /p "RUNID=Run id to continue: "
  if "!RUNID!"=="" (echo No run id given. & pause & exit /b 1)
  set /p "NOTE=Optional note for the AI (press Enter to skip): "
  if "!NOTE!"=="" (
    python -m triumvirate resume "!RUNID!"
  ) else (
    python -m triumvirate resume "!RUNID!" --note "!NOTE!"
  )
) else (
  python -m triumvirate resume %*
)
pause
