@echo off
setlocal
set ROOT=%~dp0
set VENV_PY=%ROOT%.venv\Scripts\python.exe

if not exist "%VENV_PY%" (
  echo ERROR: Missing virtualenv Python at "%VENV_PY%"
  echo Please create/install dependencies first.
  pause
  exit /b 1
)

echo Starting Backend...
start "Backend" /D "%ROOT%backend" "%VENV_PY%" -m uvicorn main:app --host 127.0.0.1 --port 8000

echo Starting Frontend...
start "Frontend" /D "%ROOT%frontend" cmd /c npm run dev -- --host 127.0.0.1 --port 5173

echo ========================================================
echo Processes started in new windows.
echo Backend API (Root): http://127.0.0.1:8000
echo Backend API (Docs): http://127.0.0.1:8000/docs
echo Frontend UI:        http://127.0.0.1:5173
echo ========================================================
pause
