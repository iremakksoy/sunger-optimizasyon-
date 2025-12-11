@echo off
chcp 65001 >nul
cls
echo.
echo ╔═══════════════════════════════════════════════════════════╗
echo ║   SÜNGER KESİM OPTİMİZASYONU - PROJE BAŞLATILIYOR       ║
echo ╚═══════════════════════════════════════════════════════════╝
echo.

echo [1/4] Backend bağımlılıkları kontrol ediliyor...
cd backend
python -c "import fastapi" 2>nul
if errorlevel 1 (
    echo ⚠ Backend bağımlılıkları eksik, yükleniyor...
    pip install -r requirements.txt --quiet
)
cd ..
echo ✓ Backend hazır
echo.

echo [2/4] Backend bağlantı testi yapılıyor...
cd backend
python test_baglanti.py
if errorlevel 1 (
    echo.
    echo ✗ Backend testi başarısız!
    echo.
    echo Lütfen SORUN_GIDERME.md dosyasını kontrol edin.
    echo.
    pause
    exit /b 1
)
cd ..
echo.

echo [3/4] Backend başlatılıyor...
start "🔄 Backend API - http://localhost:8000" cmd /k "cd backend && echo Backend baslatiliyor... && python main.py"
timeout /t 4 /nobreak >nul
echo ✓ Backend başlatıldı (http://localhost:8000)
echo.

echo [4/4] Frontend başlatılıyor...
cd frontend
if not exist node_modules (
    echo ⚠ Frontend bağımlılıkları eksik, yükleniyor...
    call npm install
)
cd ..
start "⚛️  Frontend React - http://localhost:3000" cmd /k "cd frontend && echo Frontend baslatiliyor... && npm run dev"
timeout /t 3 /nobreak >nul
echo ✓ Frontend başlatıldı (http://localhost:3000)
echo.

echo ╔═══════════════════════════════════════════════════════════╗
echo ║                    ✅ BAŞARILI!                           ║
echo ╚═══════════════════════════════════════════════════════════╝
echo.
echo 🌐 Frontend (Web Uygulaması):
echo    → http://localhost:3000
echo.
echo 🔧 Backend API:
echo    → http://localhost:8000
echo.
echo 📚 API Dokümantasyonu:
echo    → http://localhost:8000/docs
echo.
echo ⚠️  NOT: İki pencere açıldı. KAPATMAYIN!
echo.
echo Tarayıcınızda http://localhost:3000 adresini açın.
echo.
echo Backend çalışmıyorsa SORUN_GIDERME.md dosyasına bakın.
echo.
pause

