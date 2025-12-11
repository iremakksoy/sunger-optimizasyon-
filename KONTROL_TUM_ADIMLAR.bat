@echo off
chcp 65001 >nul
echo ========================================
echo   TÜM ADIMLAR KONTROLÜ
echo ========================================
echo.

set HATA_VAR=0

echo [1/6] Backend .env dosyası kontrol ediliyor...
if exist "backend\.env" (
    echo    ✓ Backend .env dosyası var
) else (
    echo    ✗ Backend .env dosyası YOK!
    set HATA_VAR=1
)
echo.

echo [2/6] Frontend .env dosyası kontrol ediliyor...
if exist "frontend\.env" (
    echo    ✓ Frontend .env dosyası var
) else (
    echo    ✗ Frontend .env dosyası YOK!
    set HATA_VAR=1
)
echo.

echo [3/6] Backend paketleri kontrol ediliyor...
cd backend
python -c "import fastapi; import psycopg2; import google.auth; import jwt; print('    ✓ Temel paketler yüklü')" 2>nul || (
    echo    ✗ Bazı paketler eksik!
    set HATA_VAR=1
)
cd ..
echo.

echo [4/6] Frontend node_modules kontrol ediliyor...
if exist "frontend\node_modules" (
    echo    ✓ Frontend paketleri yüklü
) else (
    echo    ✗ Frontend paketleri yüklenmemiş!
    set HATA_VAR=1
)
echo.

echo [5/6] Veritabanı users tablosu kontrol ediliyor...
echo    ⚠ Bu kontrolü pgAdmin'de yapmalısınız
echo    SQL: SELECT * FROM users LIMIT 1;
echo.

echo [6/6] Google Cloud Console ayarları kontrol ediliyor...
echo    ⚠ Bu kontrolü manuel yapmalısınız:
echo    - Backend .env dosyasında GOOGLE_CLIENT_ID var mı?
echo    - Frontend .env dosyasında VITE_GOOGLE_CLIENT_ID var mı?
echo    - Google Cloud Console'da OAuth credentials oluşturuldu mu?
echo.

echo ========================================
if %HATA_VAR%==0 (
    echo   ✅ ÇOĞU KONTROL BAŞARILI!
) else (
    echo   ⚠ BAZI SORUNLAR VAR
)
echo ========================================
echo.
echo Detaylı kontrol için:
echo - Backend .env içeriğini kontrol edin
echo - Frontend .env içeriğini kontrol edin
echo - pgAdmin'de users tablosunu kontrol edin
echo.
pause

