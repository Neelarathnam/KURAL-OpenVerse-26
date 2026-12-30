@echo off
echo Starting KURAL OpenVerse '26 edition...
echo Backend: http://127.0.0.1:8000
echo Frontend: http://127.0.0.1:5173
echo Demo: http://127.0.0.1:5173/demo
start "KURAL-Backend" cmd /k "cd /d D:\KURAL-OpenVerse-26\backend && set PYTHONPATH=D:\KURAL-OpenVerse-26\backend && D:\KURAL-OpenVerse-26\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000"
timeout /t 3 /nobreak >nul
start "KURAL-Frontend" cmd /k "cd /d D:\KURAL-OpenVerse-26\kural && npm run dev -- --host 127.0.0.1 --port 5173"
echo Launched. Wait for RoBERTa to finish loading before running demos.
