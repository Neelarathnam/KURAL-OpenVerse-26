@echo off
echo Starting KURAL Backend...
start "KURAL Backend" cmd /k "cd /d %~dp0backend && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"

echo Starting KURAL Frontend...
start "KURAL Frontend" cmd /k "cd /d %~dp0kural && npm run dev"

echo Both servers are starting. Backend: http://localhost:8000 | Frontend: http://localhost:5173
