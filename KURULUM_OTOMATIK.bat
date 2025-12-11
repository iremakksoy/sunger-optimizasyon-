@echo off
chcp 65001 >nul
echo ========================================
echo   GOOGLE LOGIN KURULUMU - OTOMATİK
echo ========================================
echo.

echo [1/5] Backend .env dosyası kontrol ediliyor...
if not exist "backend\.env" (
    echo    → Backend .env dosyası oluşturuluyor...
    copy /Y backend\.env.example backend\.env >nul 2>&1
    if exist "backend\.env" (
        echo    ✓ Backend .env dosyası oluşturuldu
    ) else (
        echo    ⚠ Backend .env dosyası oluşturulamadı - Manuel olarak oluşturun
    )
) else (
    echo    ✓ Backend .env dosyası zaten var
)

echo.
echo [2/5] Frontend .env dosyası kontrol ediliyor...
if not exist "frontend\.env" (
    echo    → Frontend .env dosyası oluşturuluyor...
    copy /Y frontend\.env.example frontend\.env >nul 2>&1
    if exist "frontend\.env" (
        echo    ✓ Frontend .env dosyası oluşturuldu
    ) else (
        echo    ⚠ Frontend .env dosyası oluşturulamadı - Manuel olarak oluşturun
    )
) else (
    echo    ✓ Frontend .env dosyası zaten var
)

echo.
echo [3/5] Backend paketleri yükleniyor...
cd backend
pip install -r requirements.txt --quiet
if %ERRORLEVEL% EQU 0 (
    echo    ✓ Backend paketleri yüklendi
) else (
    echo    ⚠ Backend paketleri yüklenirken hata oluştu
)
cd ..

echo.
echo [4/5] Frontend paketleri yükleniyor...
cd frontend
call npm install --silent
if %ERRORLEVEL% EQU 0 (
    echo    ✓ Frontend paketleri yüklendi
) else (
    echo    ⚠ Frontend paketleri yüklenirken hata oluştu
)
cd ..

echo.
echo [5/5] Veritabanı migration bilgisi...
echo    ⚠ VERİTABANI MİGRATION'I MANUEL YAPMANIZ GEREKİYOR:
echo.
echo    Seçenek 1: pgAdmin ile
echo    1. pgAdmin'i açın
echo    2. sponge_optimization veritabanına sağ tıklayın
echo    3. Query Tool seçin
echo    4. database_migration_add_users.sql dosyasını açıp içeriğini yapıştırın
echo    5. F5 ile çalıştırın
echo.
echo    Seçenek 2: Komut satırı ile
echo    psql -U postgres -d sponge_optimization -f database_migration_add_users.sql
echo.

echo ========================================
echo   OTOMATİK KURULUM TAMAMLANDI!
echo ========================================
echo.
echo ⚠ ÖNEMLİ: Şu adımları MANUEL yapmanız gerekiyor:
echo.
echo 1. Backend .env dosyasını açın ve Google Client ID/Secret ekleyin
echo    (Google Cloud Console'dan alacaksınız)
echo.
echo 2. Frontend .env dosyasını açın ve Google Client ID ekleyin
echo.
echo 3. Veritabanı migration'ı yapın (yukarıda açıklanmıştır)
echo.
echo 4. Google Cloud Console'da OAuth credentials oluşturun
echo    (Detaylar: KURULUM_ADIM_ADIM.md dosyasında)
echo.
echo 📄 DETAYLI REHBER: KURULUM_ADIM_ADIM.md dosyasını okuyun
echo.
pause

