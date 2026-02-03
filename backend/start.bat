@echo off
REM AI Interview Backend Startup Script

cd /d "%~dp0"

echo ========================================
echo AI Interview Backend
echo ========================================
echo.

REM Check if venv exists
if not exist "venv\Scripts\activate.bat" (
    echo [ERROR] Virtual environment not found!
    echo Please run: python -m venv venv
    echo Then run: venv\Scripts\activate.bat
    echo Then run: pip install -r requirements.txt
    pause
    exit /b 1
)

REM Activate venv
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Check if packages are installed
python -c "import fastapi" 2>nul
if errorlevel 1 (
    echo.
    echo [WARNING] Dependencies not installed!
    echo Installing requirements...
    pip install -r requirements.txt
)

echo.
echo Starting development server...
echo Server will be available at: http://127.0.0.1:8000
echo API Documentation: http://127.0.0.1:8000/docs
echo.
echo Press CTRL+C to stop the server
echo ========================================
echo.

python -m uvicorn app.main:app --reload --port 8000

pause
