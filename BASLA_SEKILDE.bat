@echo off
chcp 65001 >nul
cls
echo.
echo ╔═══════════════════════════════════════════════════════════╗
echo ║   SÜNGER OPTİMİZASYON - ADIM ADIM BAŞLATMA              ║
echo ╚═══════════════════════════════════════════════════════════╝
echo.

REM Mevcut dizini kontrol et
if not exist "backend" (
    echo ✗ HATA: backend klasörü bulunamadı!
    echo.
    echo Lütfen bu dosyayı proje ana klasöründe çalıştırın.
    echo.
    pause
    exit /b 1
)

echo [ADIM 1/5] Python kontrol ediliyor...
python --version >nul 2>&1
if errorlevel 1 (
    echo ✗ Python bulunamadı! Lütfen Python'u kurun.
    pause
    exit /b 1
)
echo ✓ Python bulundu
echo.

echo [ADIM 2/5] Backend bağımlılıkları kontrol ediliyor...
cd backend
python -c "import fastapi" >nul 2>&1
if errorlevel 1 (
    echo ⚠ FastAPI yüklü değil, yükleniyor...
    python -m pip install fastapi uvicorn python-multipart --quiet
)
python -c "import psycopg2" >nul 2>&1
if errorlevel 1 (
    echo ⚠ psycopg2 yüklü değil, yükleniyor...
    python -m pip install psycopg2-binary --quiet
)
cd ..
echo ✓ Bağımlılıklar hazır
echo.

echo [ADIM 3/5] PostgreSQL servisi kontrol ediliyor...
sc query postgresql-x64-14 | find "RUNNING" >nul
if errorlevel 1 (
    echo ⚠ UYARI: PostgreSQL servisi çalışmıyor gibi görünüyor.
    echo    Devam ediyoruz, ama veritabanı bağlantısı başarısız olabilir.
)
echo ✓ Servis kontrolü tamamlandı
echo.

echo [ADIM 4/5] Backend başlatılıyor...
echo.
echo ⚠️  ÖNEMLİ: Açılacak pencereleri KAPATMAYIN!
echo.
cd backend
start "🔄 BACKEND API - Port 8000" cmd /k "title BACKEND && echo ═══════════════════════════════════════════ && echo   BACKEND BASLATILIYOR... && echo ═══════════════════════════════════════════ && echo. && python main.py"
timeout /t 4 /nobreak >nul
cd ..
echo ✓ Backend başlatıldı
echo.

echo [ADIM 5/5] Frontend başlatılıyor...
cd frontend
if not exist node_modules (
    echo ⚠ Node modülleri yüklü değil, yükleniyor (bu biraz sürebilir)...
    call npm install
)
start "⚛️  FRONTEND REACT - Port 3000" cmd /k "title FRONTEND && echo ═══════════════════════════════════════════ && echo   FRONTEND BASLATILIYOR... && echo ═══════════════════════════════════════════ && echo. && npm run dev"
timeout /t 3 /nobreak >nul
cd ..
echo ✓ Frontend başlatıldı
echo.

echo.
echo ╔═══════════════════════════════════════════════════════════╗
echo ║                    ✅ BAŞLATMA TAMAMLANDI!               ║
echo ╚═══════════════════════════════════════════════════════════╝
echo.
echo 📋 KONTROL LİSTESİ:
echo.
echo □ Backend penceresinde "Application startup complete" yazıyor mu?
echo □ Frontend penceresinde "Local: http://localhost:3000" yazıyor mu?
echo.
echo 🌐 ŞİMDİ ŞUNLARI YAPIN:
echo.
echo 1. Backend penceresini kontrol edin:
echo    → Hata var mı bakın
echo    → Varsa, hatayı not edin
echo.
echo 2. Tarayıcıda test edin:
echo    → http://localhost:8000/docs (Backend API)
echo    → http://localhost:3000 (Frontend)
echo.
echo 3. Eğer hata varsa:
echo    → Backend penceresindeki hata mesajını okuyun
echo    → Sorun giderme için SORUN_GIDERME.md dosyasına bakın
echo.
echo ════════════════════════════════════════════════════════════
echo.
pause

