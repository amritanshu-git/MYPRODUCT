@echo off
setlocal EnableExtensions
set "ROOT=%~dp0"
set "API=%ROOT%api"

if not exist "%API%\.venv\Scripts\python.exe" (
  echo [insert-users] Virtual env not found. Run run-dev.bat once to create api\.venv and install deps.
  exit /b 1
)

pushd "%API%"
"%API%\.venv\Scripts\pip.exe" install -q -r "%API%\requirements.txt"
"%API%\.venv\Scripts\python.exe" "%API%\scripts\seed_users.py"
set "ERR=%ERRORLEVEL%"
popd
exit /b %ERR%
