@echo off
echo ========================================
echo Day 7 - Food & Grocery Ordering Agent
echo ========================================
echo.
echo Starting all services...
echo.
echo Terminal 1: LiveKit Server
echo Terminal 2: Backend Agent
echo Terminal 3: Frontend
echo.
echo Press Ctrl+C in each terminal to stop
echo ========================================
echo.

start "LiveKit Server" cmd /k "cd livekit && livekit-server.exe --dev"
timeout /t 3 /nobreak >nul

start "Backend Agent" cmd /k "cd backend && uv run python src/agent.py dev"
timeout /t 3 /nobreak >nul

start "Frontend" cmd /k "cd frontend && pnpm dev"

echo.
echo All services started!
echo.
echo Frontend: http://localhost:3000
echo.
echo Check orders in: backend\orders\
echo.
