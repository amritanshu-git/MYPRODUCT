@echo off
REM Launches the FastAPI app; keep PORT aligned with the root .env PORT value.
setlocal
cd /d "%~dp0"
call "%~dp0.venv\Scripts\activate.bat"
uvicorn app.main:app --host 0.0.0.0 --port 5000 --reload
endlocal
