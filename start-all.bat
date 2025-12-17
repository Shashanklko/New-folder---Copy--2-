@echo off
echo ========================================
echo Starting AvoidEsse Application
echo ========================================
echo.

echo [1/3] Starting ML Service...
start "ML Service" cmd /k "cd python && venv\Scripts\activate && python ml_service.py"
timeout /t 3 /nobreak >nul

echo [2/3] Starting Spring Boot Backend...
start "Spring Boot Backend" cmd /k "cd Avoidesse-backend && mvnw.cmd spring-boot:run"
timeout /t 10 /nobreak >nul

echo [3/3] Starting React Frontend...
start "React Frontend" cmd /k "cd AvoidEsse && npm run dev"
timeout /t 3 /nobreak >nul

echo.
echo ========================================
echo All services started!
echo ========================================
echo.
echo Frontend: http://localhost:5173
echo Backend:  http://localhost:3000
echo ML Service: http://localhost:5000
echo.
echo Press any key to exit...
pause >nul

