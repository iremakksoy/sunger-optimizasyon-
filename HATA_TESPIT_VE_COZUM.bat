@echo off
chcp 65001 >nul
echo ========================================
echo   GİRİŞ HATASI TESPİT VE ÇÖZÜM
echo ========================================
echo.

echo [1/4] Backend çalışıyor mu kontrol ediliyor...
echo    → Backend penceresini kontrol edin
echo    → Hata mesajları var mı bakın
echo.
pause

echo.
echo [2/4] Users tablosu kontrol ediliyor...
echo    ⚠️  ŞİMDİ YAPILACAK:
echo.
echo    pgAdmin'de şu SQL'i çalıştırın:
echo    SELECT * FROM users LIMIT 1;
echo.
echo    Eğer hata alırsanız, users tablosu yok demektir!
echo.
pause

echo.
echo [3/4] Backend .env dosyası kontrol ediliyor...
cd backend
if exist ".env" (
    echo    ✓ Backend .env dosyası var
    echo.
    echo    Google OAuth ayarları:
    findstr "GOOGLE" .env
) else (
    echo    ✗ Backend .env dosyası yok!
)
cd ..
echo.
pause

echo.
echo [4/4] Frontend .env dosyası kontrol ediliyor...
cd frontend
if exist ".env" (
    echo    ✓ Frontend .env dosyası var
    echo.
    echo    Google OAuth ayarları:
    findstr "GOOGLE" .env
) else (
    echo    ✗ Frontend .env dosyası yok!
)
cd ..
echo.
echo ========================================
echo   ÇÖZÜM ÖNERİLERİ
echo ========================================
echo.
echo 1. Users tablosunu oluşturun:
echo    → database_migration_add_users.sql dosyasını pgAdmin'de çalıştırın
echo.
echo 2. Backend'i yeniden başlatın
echo.
echo 3. Frontend'i yeniden başlatın
echo.
pause

