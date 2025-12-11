@echo off
echo ========================================
echo TUM PROJE BASLATILIYOR...
echo ========================================
echo.
echo Backend ve Frontend ayri pencerelerde baslatilacak...
echo.
start "Backend API" cmd /k "cd backend && python main.py"
timeout /t 3
start "Frontend React" cmd /k "cd frontend && npm run dev"
echo.
echo Her iki servis de baslatildi!
echo Backend: http://localhost:8000
echo Frontend: http://localhost:3000
echo.
pause

