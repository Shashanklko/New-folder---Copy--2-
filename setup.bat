@echo off
echo ========================================
echo AvoidEsse Project Setup
echo ========================================
echo.

echo [1/4] Checking prerequisites...
where java >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Java not found! Please install Java 21+
    pause
    exit /b 1
)
where node >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Node.js not found! Please install Node.js 18+
    pause
    exit /b 1
)
where python >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python not found! Please install Python 3.9+
    pause
    exit /b 1
)
where mysql >nul 2>&1
if %errorlevel% neq 0 (
    echo WARNING: MySQL not found in PATH. Make sure MySQL is installed and running.
)
echo ✓ Prerequisites check complete
echo.

echo [2/4] Installing Frontend dependencies...
cd AvoidEsse
if not exist node_modules (
    call npm install
    if %errorlevel% neq 0 (
        echo ERROR: Failed to install npm dependencies
        pause
        exit /b 1
    )
) else (
    echo ✓ Frontend dependencies already installed
)
cd ..
echo.

echo [3/4] Setting up Python ML Service...
cd python
if not exist venv (
    echo Creating Python virtual environment...
    python -m venv venv
    if %errorlevel% neq 0 (
        echo ERROR: Failed to create virtual environment
        pause
        exit /b 1
    )
)

echo Activating virtual environment and installing dependencies...
call venv\Scripts\activate.bat
python -m pip install --upgrade pip --quiet
pip install -r requirements.txt --quiet
if %errorlevel% neq 0 (
    echo ERROR: Failed to install Python dependencies
    pause
    exit /b 1
)
deactivate
cd ..
echo ✓ Python ML Service setup complete
echo.

echo [4/4] Checking Spring Boot backend...
cd Avoidesse-backend
if not exist target (
    echo Building Spring Boot project (this may take a few minutes)...
    call mvnw.cmd clean install -DskipTests
    if %errorlevel% neq 0 (
        echo ERROR: Failed to build Spring Boot project
        pause
        exit /b 1
    )
) else (
    echo ✓ Spring Boot project already built
)
cd ..
echo.

echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Create MySQL database: CREATE DATABASE avoidesse;
echo 2. Update database password in:
echo    - Avoidesse-backend\src\main\resources\application.properties
echo    - python\.env (copy from .env.example)
echo 3. Train ML model: cd python ^&^& venv\Scripts\activate ^&^& python train.py
echo 4. Run start-all.bat to start all services
echo.
pause

