@echo off
REM One-command startup for the Smart City Air Quality system (Windows).
REM Opens two terminals: backend (:8000, embedded MQTT broker + API + frontend)
REM and the virtual ESP32 simulator.

setlocal
set ROOT=%~dp0

echo Starting backend on http://localhost:8000 ...
start "AQ-Backend" cmd /k "cd /d %ROOT% && py -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000"

timeout /t 6 /nobreak >nul

echo Starting virtual ESP32 simulation (5 nodes)...
start "AQ-Simulator" cmd /k "cd /d %ROOT% && py -m simulation.runner"

echo.
echo Dashboard: http://localhost:8000
echo API docs:  http://localhost:8000/docs
endlocal
