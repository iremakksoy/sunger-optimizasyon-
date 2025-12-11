@echo off
chcp 65001 >nul
cls
echo.
echo ╔═══════════════════════════════════════════════════════════╗
echo ║           PROJE BASLATILIYOR...                          ║
echo ╚═══════════════════════════════════════════════════════════╝
echo.

cd /d "%~dp0"
echo Konum: %CD%
echo.

REM Backend'i kontrol et
if not exist "backend\main.py" (
    echo [HATA] backend\main.py bulunamadi!
    pause
    exit /b 1
)

REM Frontend'i kontrol et
if not exist "frontend\package.json" (
    echo [HATA] frontend\package.json bulunamadi!
    pause
    exit /b 1
)

echo [1/2] Backend baslatiliyor...
start "🔄 BACKEND" cmd /k "cd /d %~dp0backend && title BACKEND API && echo ═══════════════════════════════════════════ && echo   BACKEND BASLATILIYOR... && echo ═══════════════════════════════════════════ && echo. && python main.py"

timeout /t 4 /nobreak >nul

echo [2/2] Frontend baslatiliyor...
start "⚛️ FRONTEND" cmd /k "cd /d %~dp0frontend && title FRONTEND && echo ═══════════════════════════════════════════ && echo   FRONTEND BASLATILIYOR... && echo ═══════════════════════════════════════════ && echo. && npm run dev"

timeout /t 3 /nobreak >nul

echo.
echo ╔═══════════════════════════════════════════════════════════╗
echo ║                    ✅ PROJE BAŞLATILDI!                  ║
echo ╚═══════════════════════════════════════════════════════════╝
echo.
echo 🌐 Frontend:  http://localhost:3000
echo 🔧 Backend:   http://localhost:8000
echo 📚 API Docs:  http://localhost:8000/docs
echo.
echo ⚠️  İki pencere açıldı - KAPATMAYIN!
echo.
echo Tarayıcınızda http://localhost:3000 adresini açın!
echo.
pause
