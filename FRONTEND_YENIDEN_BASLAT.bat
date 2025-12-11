@echo off
chcp 65001 >nul
echo ========================================
echo   FRONTEND YENİDEN BAŞLATILIYOR
echo ========================================
echo.
echo ⚠️  ÖNEMLİ: .env dosyasını değiştirdikten sonra
echo    frontend'i mutlaka yeniden başlatmalısınız!
echo.
echo [1/2] Frontend durduruluyor...
echo    → Lütfen frontend penceresini kapatın (Ctrl+C)
echo.
pause
echo.
echo [2/2] Frontend başlatılıyor...
cd frontend
start "⚛️ FRONTEND" cmd /k "title FRONTEND && echo ═══════════════════════════════════════════ && echo   FRONTEND BASLATILIYOR... && echo ═══════════════════════════════════════════ && echo. && npm run dev"
cd ..
echo.
echo ✅ Frontend başlatıldı!
echo.
echo 🌐 Tarayıcıda http://localhost:3000 adresini açın
echo.
pause

