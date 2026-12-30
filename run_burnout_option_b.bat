@echo off
cd /d "%~dp0"
where py >nul 2>nul
if not errorlevel 1 (
    py -3 "%~dp0training\burnout_option_b_local.py"
) else (
    where python >nul 2>nul
    if not errorlevel 1 (
        python "%~dp0training\burnout_option_b_local.py"
    ) else (
        echo.
        echo Python was not found on this machine.
        echo Install Python 3.10+ and try again.
        echo If Python is installed but not on PATH, open a terminal and run:
        echo   py -3 "%~dp0training\burnout_option_b_local.py"
        echo.
        pause
        exit /b 1
    )
)
if errorlevel 1 (
    echo.
    echo Burnout trainer failed. Check the Python error above.
    pause
    exit /b %errorlevel%
)
pause
