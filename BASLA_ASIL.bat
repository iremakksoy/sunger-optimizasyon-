@echo off
chcp 65001 >nul
cls
echo.
echo ========================================
echo   PROJE BASLATILIYOR...
echo ========================================
echo.

REM Proje klasörünü bul
cd /d "%~dp0"

echo Mevcut konum: %CD%
echo.

REM Backend klasörünü kontrol et
if not exist "backend\main.py" (
    echo [HATA] backend\main.py bulunamadi!
    echo Lütfen bu dosyayı proje ana klasöründe çalıştırın.
    pause
    exit /b 1
)

echo [OK] Backend klasörü bulundu
echo.

REM Backend'i başlat
echo Backend baslatiliyor...
start "BACKEND" cmd /k "cd /d %CD%\backend && python main.py"

echo Backend baslatildi! 3 saniye bekleniyor...
timeout /t 3 /nobreak >nul

REM Frontend'i başlat
echo Frontend baslatiliyor...
start "FRONTEND" cmd /k "cd /d %CD%\frontend && if not exist node_modules npm install && npm run dev"

echo.
echo ========================================
echo   TAMAMLANDI!
echo ========================================
echo.
echo Backend: http://localhost:8000
echo Frontend: http://localhost:3000
echo.
echo İki pencere açıldı - KAPATMAYIN!
echo.
pause

