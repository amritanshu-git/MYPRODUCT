@echo off
REM Launches Vite; port should match VITE_DEV_PORT in ui/.env.
setlocal
cd /d "%~dp0"
npm run dev -- --port 5173
endlocal
