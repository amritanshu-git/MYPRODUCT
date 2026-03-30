@echo off
setlocal EnableExtensions
set "ROOT=%~dp0"
set "API_PORT=5000"
set "UI_PORT=5173"

echo [MYPRODUCT] Stopping listeners on ports %API_PORT% and %UI_PORT% ...
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "$ports = @(%API_PORT%, %UI_PORT%); foreach ($p in $ports) { Get-NetTCPConnection -LocalPort $p -ErrorAction SilentlyContinue ^| ForEach-Object { Stop-Process -Id $_.OwningProcess -Force -ErrorAction SilentlyContinue } }"

if not exist "%ROOT%api\.venv\Scripts\python.exe" (
  echo [MYPRODUCT] Creating Python virtual environment in api\.venv ...
  py -3 -m venv "%ROOT%api\.venv"
  if errorlevel 1 (
    python -m venv "%ROOT%api\.venv"
  )
  "%ROOT%api\.venv\Scripts\python.exe" -m pip install --upgrade pip
  "%ROOT%api\.venv\Scripts\pip.exe" install -r "%ROOT%api\requirements.txt"
)

if not exist "%ROOT%ui\node_modules" (
  echo [MYPRODUCT] Installing UI dependencies ...
  pushd "%ROOT%ui"
  call npm install
  popd
)

echo [MYPRODUCT] Starting API and UI in new windows ...
start "MYPRODUCT API" cmd /k "%ROOT%api\run_api.cmd"
start "MYPRODUCT UI" cmd /k "%ROOT%ui\run_ui.cmd"
echo [MYPRODUCT] API: http://127.0.0.1:%API_PORT%/docs   UI: http://127.0.0.1:%UI_PORT%/
endlocal
