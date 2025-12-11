@echo off
chcp 65001 >nul
cls
echo.
echo ╔═══════════════════════════════════════════════════════════╗
echo ║   ACİL ÇÖZÜM - BACKEND BAŞLATMA                         ║
echo ╚═══════════════════════════════════════════════════════════╝
echo.
echo [1/3] Backend bağımlılıkları yükleniyor...
cd backend
pip install fastapi uvicorn[standard] python-multipart psycopg2-binary --quiet
echo ✓ Bağımlılıklar yüklendi
echo.
echo [2/3] Backend başlatılıyor...
echo.
echo ⚠️  BACKEND PENCERESİ AÇILACAK - KAPATMAYIN!
echo.
start "🔄 Backend API" cmd /k "cd backend && python main.py"
timeout /t 5
echo.
echo [3/3] Backend kontrol ediliyor...
echo.
echo ╔═══════════════════════════════════════════════════════════╗
echo ║   BACKEND BAŞLATILDI                                     ║
echo ╚═══════════════════════════════════════════════════════════╝
echo.
echo Backend penceresinde hata var mı kontrol edin.
echo.
echo Eğer hata varsa:
echo 1. Hata mesajını okuyun
echo 2. COZUM.txt dosyasına bakın
echo 3. PostgreSQL servisinin çalıştığından emin olun
echo.
echo Backend çalışıyorsa şu adresleri açın:
echo   → http://localhost:8000/docs
echo   → http://localhost:8000/health
echo.
pause

