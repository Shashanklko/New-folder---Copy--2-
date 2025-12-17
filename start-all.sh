#!/bin/bash

echo "========================================"
echo "Starting AvoidEsse Application"
echo "========================================"
echo ""

echo "[1/3] Starting ML Service..."
cd python
python3 ml_service.py &
ML_PID=$!
cd ..
sleep 3

echo "[2/3] Starting Spring Boot Backend..."
cd Avoidesse-backend
./mvnw spring-boot:run &
SPRING_PID=$!
cd ..
sleep 10

echo "[3/3] Starting React Frontend..."
cd AvoidEsse
npm run dev &
FRONTEND_PID=$!
cd ..

echo ""
echo "========================================"
echo "All services started!"
echo "========================================"
echo ""
echo "Frontend: http://localhost:5173"
echo "Backend:  http://localhost:3000"
echo "ML Service: http://localhost:5000"
echo ""
echo "Press Ctrl+C to stop all services..."

# Trap Ctrl+C and kill all processes
trap "echo 'Stopping all services...'; kill $ML_PID $SPRING_PID $FRONTEND_PID 2>/dev/null; exit" INT

# Wait for user interrupt
wait

