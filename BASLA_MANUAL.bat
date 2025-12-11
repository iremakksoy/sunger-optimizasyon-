@echo off
chcp 65001 >nul
cls
echo.
echo ========================================
echo   PROJE MANUEL BASLATILIYOR...
echo ========================================
echo.

cd /d "%~dp0"
echo Mevcut konum: %CD%
echo.

echo [1/2] Backend baslatiliyor...
echo Backend penceresi acilacak...
timeout /t 2 /nobreak >nul

cd backend
start "BACKEND" cmd /k "title BACKEND && python main.py"
cd ..

timeout /t 5 /nobreak >nul

echo.
echo [2/2] Frontend baslatiliyor...
echo Frontend penceresi acilacak...
timeout /t 2 /nobreak >nul

cd frontend
start "FRONTEND" cmd /k "title FRONTEND && npm run dev"
cd ..

echo.
echo ========================================
echo   TAMAMLANDI!
echo ========================================
echo.
echo Backend:  http://localhost:8000
echo Frontend: http://localhost:3000
echo.
echo Acilan pencereleri kontrol edin!
echo Eger hata varsa, pencerede gorunecektir.
echo.
pause

